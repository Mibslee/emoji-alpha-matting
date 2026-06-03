"""High-level EmojiMatting API."""

from __future__ import annotations
import os
import time
from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np
from PIL import Image

from .backends import get_alpha
from .core import (
    DEFAULT_LABELS,
    extract_cat,
    find_cats,
    make_banner,
    smart_fill_holes,
    validate_image,
)


@dataclass
class MattingConfig:
    """抠图配置。"""
    tool: str = 'birefnet'  # 'birefnet' | 'rembg'
    target_size: int = 240
    padding: int = 8
    min_hole_size: int = 20
    banner_color: Tuple[int, int, int] = (255, 140, 0)  # #FF8C00 橙
    banner_n_cats: int = 3
    banner_target_h: int = 360
    labels: list[str] = None

    def __post_init__(self):
        if self.labels is None:
            self.labels = DEFAULT_LABELS


class EmojiMatting:
    """表情包 AI 抠图主类。"""

    def __init__(self, **kwargs):
        self.config = MattingConfig(**kwargs)

    def process(
        self,
        source: str | os.PathLike,
        output_dir: str | os.PathLike,
        banner: bool = True,
        banner_color=None,
    ) -> dict:
        """处理一张源图，输出 12 个透明 PNG + banner。

        Args:
            source: 源图路径 (PNG/JPG)
            output_dir: 输出目录（自动创建）
            banner: 是否生成 banner

        Returns:
            {
                'emojis': [{'path': str, 'name': str, 'index': int, 'valid': bool}],
                'banner': str | None,
            }
        """
        source = os.path.expanduser(str(source))
        output_dir = os.path.expanduser(str(output_dir))
        if not os.path.isfile(source):
            raise FileNotFoundError(
                f"源图不存在: {source}\n"
                f"  - 绝对/相对路径都行, 文件后缀 .png/.jpg/.jpeg/.webp 都支持\n"
                f"  - 例: emoji-matting 肥暹.png out/"
            )
        os.makedirs(output_dir, exist_ok=True)

        # 1. 加载源图
        img = Image.open(source).convert('RGB')
        arr = np.array(img)
        H, W = arr.shape[:2]
        print(f"[emoji-matting] 源图: {source} ({W}×{H})")

        # 2. AI 抠图
        print(f"[emoji-matting] 抠图工具: {self.config.tool}")
        # 给用户反馈: BiRefNet 首次跑要加载模型(754MB), 后续每次 ~10s
        if self.config.tool == 'birefnet':
            print(f"[emoji-matting] ⏳ 加载 BiRefNet 模型 + 推理 (首次 ~30s 含下载, 后续 ~10s)...")
        else:
            print(f"[emoji-matting] ⏳ rembg 推理 (首次 ~5s 含下载, 后续 ~3s)...")
        t0 = time.time()
        alpha = get_alpha(img, tool=self.config.tool)
        t_ai = time.time() - t0
        foreground = alpha > 128
        print(f"[emoji-matting] ✅ AI 抠图完成 ({t_ai:.1f}s) — 前景像素: {foreground.sum()}/{foreground.size} "
              f"({foreground.sum()/foreground.size*100:.1f}%)")

        # 3. 找 cat 连通域
        cats = find_cats(foreground, top_k=12)
        if len(cats) < 12:
            print(f"[emoji-matting] ⚠️ 只找到 {len(cats)} 个 cat (期望 12)")

        # 4. 提取 12 个 cat
        results = []
        for i, cat_bbox in enumerate(cats, 1):
            final_mask = smart_fill_holes(arr, cat_bbox, foreground)
            out_arr, ok = extract_cat(
                arr, cat_bbox, final_mask,
                target_size=self.config.target_size,
                padding=self.config.padding,
            )
            if not ok:
                results.append({
                    'path': None, 'index': i,
                    'name': self.config.labels[i - 1] if i <= len(self.config.labels) else f'cat{i:02d}',
                    'valid': False,
                })
                continue

            name = self.config.labels[i - 1] if i <= len(self.config.labels) else f'cat{i:02d}'
            out_path = os.path.join(output_dir, f'emoji_{i:02d}_{name}.png')
            Image.fromarray(out_arr, 'RGBA').save(out_path)
            valid = validate_image(out_arr)
            results.append({
                'path': out_path,
                'name': name,
                'index': i,
                'valid': valid,
            })
            print(f"[emoji-matting]   {i:2d} {name}: {os.path.getsize(out_path)} B "
                  f"{'✅' if valid else '❌'}")

        # 5. Banner
        banner_path = None
        if banner and self.config.banner_color is not None:
            # 优先用 process() 的 override，否则用 config
            bc = banner_color if banner_color is not None else self.config.banner_color
            # 兼容 hex 字符串
            if isinstance(bc, str) and bc.startswith('#'):
                bc = tuple(int(bc[i:i+2], 16) for i in (1, 3, 5))
            banner_img = make_banner(
                arr, cats, foreground,
                banner_color=bc,
                target_h=self.config.banner_target_h,
                n_cats=self.config.banner_n_cats,
                target_size_for_extract=self.config.target_size,
                padding=self.config.padding,
            )
            banner_path = os.path.join(output_dir, 'banner.jpg')
            banner_img.save(banner_path, 'JPEG', quality=92)
            print(f"[emoji-matting] banner: {os.path.getsize(banner_path)} B")

        n_valid = sum(r['valid'] for r in results)
        print(f"[emoji-matting] ✅ 完成 {len(results)} cat, 合格 {n_valid}")

        return {
            'emojis': results,
            'banner': banner_path,
        }
