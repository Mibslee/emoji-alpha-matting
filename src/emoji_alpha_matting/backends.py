"""Matting backends: rembg + BiRefNet."""

from __future__ import annotations
import os
from typing import TYPE_CHECKING

import numpy as np
from PIL import Image

if TYPE_CHECKING:
    pass


def get_alpha_rembg(img: Image.Image, threshold: int = 50) -> np.ndarray:
    """用 rembg 抠图。返回 (H, W) uint8 alpha。

    速度: ~3 秒 / 张 (CPU 模式, 缓存后)
    边缘: 模糊
    """
    from rembg import remove
    result = remove(img)
    arr = np.array(result)
    if arr.shape[2] == 4:
        return arr[:, :, 3]
    # 兼容 RGB 输出: 全部当 255 (fallback, 罕见)
    return np.full(arr.shape[:2], 255, dtype=np.uint8)


def get_alpha_birefnet(
    img: Image.Image,
    threshold: int = 128,
    model_name: str = 'ZhengPeng7/BiRefNet',
) -> np.ndarray:
    """用 BiRefNet 抠图。返回 (H, W) uint8 alpha (二值化后)。

    速度: ~10 秒 / 张 (CPU 模式, 1024x1024 输入)
    边缘: 最锐利（胡须/爪垫/内耳）

    Args:
        model_name: HuggingFace 模型名, 候选:
            - 'ZhengPeng7/BiRefNet' (默认, 1024x1024)
            - 'ZhengPeng7/BiRefNet-matting' (trimap-free)
            - 'ZhengPeng7/BiRefNet_HR-matting' (2048x2048)
            - 'ZhengPeng7/BiRefNet_dynamic' (256-2304)
    """
    import torch
    import torchvision.transforms as T
    from transformers import AutoModelForImageSegmentation

    cache_dir = os.environ.get('HF_HOME', os.path.expanduser('~/.cache/huggingface'))
    os.makedirs(cache_dir, exist_ok=True)

    model = AutoModelForImageSegmentation.from_pretrained(
        model_name,
        trust_remote_code=True,
        cache_dir=cache_dir,
        torch_dtype=torch.float32,
    )
    # GPU 加速（如果可用）
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = model.to(device).eval()

    W, H = img.size
    # Resize 到 1024x768 (保持比例), 再 transform 到 1024x1024
    img_in = img.resize((1024, 768), Image.LANCZOS)
    transform = T.Compose([
        T.Resize((1024, 1024)),
        T.ToTensor(),
        T.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])
    inp = transform(img_in).unsqueeze(0).to(device).to(torch.float32)

    with torch.no_grad():
        out = model(inp)
    if isinstance(out, (list, tuple)):
        out = out[0]
    pred = torch.sigmoid(out).squeeze().cpu().numpy()

    # Resize 回 1024x768, 再回源图 (W, H)
    pred_img = Image.fromarray((pred * 255).astype(np.uint8), mode='L').resize(
        (1024, 768), Image.LANCZOS
    )
    pred_full = np.array(
        Image.fromarray(np.array(pred_img), mode='L').resize((W, H), Image.LANCZOS)
    )

    # 二值化
    return (pred_full > threshold).astype(np.uint8) * 255


def get_alpha(img: Image.Image, tool: str = 'birefnet', **kwargs) -> np.ndarray:
    """统一的 alpha 抠图入口。

    Args:
        tool: 'birefnet' | 'rembg'
    """
    if tool == 'birefnet':
        return get_alpha_birefnet(img, **kwargs)
    elif tool == 'rembg':
        return get_alpha_rembg(img, **kwargs)
    else:
        raise ValueError(f"Unknown tool: {tool}. Use 'birefnet' or 'rembg'.")
