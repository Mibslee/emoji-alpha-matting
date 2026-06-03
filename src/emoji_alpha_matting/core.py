"""Core matting algorithms."""

import os
import numpy as np
from PIL import Image
from scipy import ndimage

# 11 种棋盘格灰白色（覆盖纯色 + 边缘抗锯齿）
BG_CANDIDATES = np.array([
    [235, 235, 235], [254, 254, 254], [254, 253, 254], [253, 253, 253], [252, 252, 252],
    [233, 234, 233], [237, 237, 237], [238, 238, 238], [251, 251, 251], [250, 250, 250], [249, 249, 249],
])

# 12 个 cat 的标签（按位置排序：3 行 4 列）
DEFAULT_LABELS = [
    'play', 'charge', 'jump', 'fight', 'wow', 'like',
    'rest', 'good', 'comfy', 'hehe', 'sleepy', 'hug',
]


def is_hole_bg_color(rgbs, bg_candidates=BG_CANDIDATES, threshold=25):
    """判断 rgbs 中棋盘格色像素占比。"""
    if len(rgbs) == 0:
        return 0
    d_to_bg = np.zeros((len(rgbs), len(bg_candidates)), dtype=np.int32)
    for i, c in enumerate(bg_candidates):
        d_to_bg[:, i] = np.abs(rgbs.astype(np.int32) - c).sum(axis=1)
    return (d_to_bg.min(axis=1) < threshold).sum() / len(rgbs)


def find_cats(foreground_mask, top_k=12, connectivity=2):
    """找最大的 top_k 个连通域，按位置（行优先）排序。

    Args:
        foreground_mask: bool 数组
        top_k: 取前 k 大
        connectivity: 1=4-邻接, 2=8-邻接
    """
    structure = np.ones((3, 3)) if connectivity == 2 else None
    labeled, n = ndimage.label(foreground_mask, structure=structure)
    n = int(n)
    if n == 0:
        return []
    sizes = ndimage.sum(foreground_mask, labeled, range(1, n + 1))
    top = np.argsort(-sizes)[:top_k] + 1

    cats = []
    for idx in top:
        ys, xs = np.where(labeled == idx)
        cats.append({
            'x1': int(xs.min()), 'y1': int(ys.min()),
            'x2': int(xs.max()), 'y2': int(ys.max()),
        })
    # 按 y 行优先，x 列次之
    cats.sort(key=lambda c: (c['y1'] // 100, c['x1']))
    return cats


def smart_fill_holes(arr, cat_bbox, foreground_mask, hole_min_size=20):
    """对 cat bbox 内的 mask 做 fill + 内部洞智能识别。

    Args:
        arr: 原图 (H, W, 3) RGB
        cat_bbox: dict {x1, y1, x2, y2}
        foreground_mask: 整图 alpha mask (H, W)
        hole_min_size: 小于这个面积的洞保留（避免误删抗锯齿）

    Returns:
        final_mask: cat 主体 mask (bbox 内大小)
    """
    x1, y1, x2, y2 = cat_bbox['x1'], cat_bbox['y1'], cat_bbox['x2'], cat_bbox['y2']
    cat_pixels = foreground_mask[y1:y2 + 1, x1:x2 + 1]

    # 形状填充
    filled = ndimage.binary_fill_holes(cat_pixels)

    # 内部洞智能识别
    holes = filled & ~cat_pixels
    hole_labels = ndimage.label(holes)[0]
    n_holes = int(hole_labels.max())

    final_mask = filled.copy()
    if n_holes > 0:
        for hi in range(1, n_holes + 1):
            hole_mask = (hole_labels == hi)
            size = hole_mask.sum()
            if size < hole_min_size:
                continue  # 小洞保留（抗锯齿/小高光）
            ys, xs = np.where(hole_mask)
            rgbs = arr[y1 + ys, x1 + xs]
            if is_hole_bg_color(rgbs) > 0.5:
                # 棋盘格色为主 → 真内部洞 → 扣掉
                final_mask[hole_mask] = 0
            # 否则 = 米白高光 → 保留

    return final_mask


def extract_cat(
    arr,
    cat_bbox,
    final_mask,
    target_size=240,
    padding=8,
    min_hole_size=20,
):
    """从 cat bbox 提取 240×240 透明 PNG（fit + padding 模式）。

    Args:
        arr: 原图 (H, W, 3) RGB
        cat_bbox: dict
        final_mask: bool 数组（已 smart fill holes）
        target_size: 输出正方形边长
        padding: 距离画布边缘的最小像素数

    Returns:
        (out_arr, success) - (target_size, target_size, 4) RGBA
    """
    x1, y1, x2, y2 = cat_bbox['x1'], cat_bbox['y1'], cat_bbox['x2'], cat_bbox['y2']
    crop = arr[y1:y2 + 1, x1:x2 + 1].copy()
    mask = final_mask  # 已经是 bbox 内大小

    sub_ys, sub_xs = np.where(mask)
    if len(sub_ys) == 0:
        return None, False

    sub_x1, sub_y1 = int(sub_xs.min()), int(sub_ys.min())
    sub_x2, sub_y2 = int(sub_xs.max()), int(sub_ys.max())
    sub_w, sub_h = sub_x2 - sub_x1 + 1, sub_y2 - sub_y1 + 1

    # fit 模式: 长边 = target_size - 2*padding
    max_dim = target_size - 2 * padding
    scale = max_dim / max(sub_w, sub_h)
    new_w, new_h = int(sub_w * scale), int(sub_h * scale)

    crop_sub = crop[sub_y1:sub_y2 + 1, sub_x1:sub_x2 + 1]
    mask_sub = (mask[sub_y1:sub_y2 + 1, sub_x1:sub_x2 + 1]).astype(np.uint8) * 255

    # 关键: mask 用 NEAREST 保持二值化, RGB 用 LANCZOS
    crop_pil = Image.fromarray(crop_sub).resize((new_w, new_h), Image.LANCZOS)
    mask_pil = Image.fromarray(mask_sub).resize((new_w, new_h), Image.NEAREST)

    # 居中放 target_size × target_size
    px = (target_size - new_w) // 2
    py = (target_size - new_h) // 2

    out_arr = np.zeros((target_size, target_size, 4), dtype=np.uint8)
    out_arr[py:py + new_h, px:px + new_w, :3] = np.array(crop_pil)
    # 严格二值化 alpha
    out_arr[py:py + new_h, px:px + new_w, 3] = (
        (np.array(mask_pil) > 128).astype(np.uint8) * 255
    )

    return out_arr, True


def validate_image(out_arr):
    """验证图片质量（alpha 边缘干净 + 无半透明）。"""
    if out_arr is None or out_arr.shape[2] != 4:
        return False
    a = out_arr[:, :, 3]
    edge_a = int((a[0, :] > 0).sum() + (a[-1, :] > 0).sum()
                 + (a[:, 0] > 0).sum() + (a[:, -1] > 0).sum())
    corner_a = int((a[0, 0] > 0) + (a[0, -1] > 0)
                    + (a[-1, 0] > 0) + (a[-1, -1] > 0))
    semi = int(((a > 0) & (a < 255)).sum())
    return edge_a == 0 and corner_a == 0 and semi == 0


def make_banner(
    arr,
    cats,
    foreground_mask,
    banner_color=(255, 140, 0),
    target_h=360,
    n_cats=3,
    target_size_for_extract=240,
    padding=8,
):
    """合成 750×400 横幅。

    Args:
        arr: 原图 (H, W, 3) RGB
        cats: list of cat_bbox
        foreground_mask: 整图 alpha mask
        banner_color: RGB tuple
        target_h: banner 里 cat 高度 fill 到多少像素

    Returns:
        PIL Image (750, 400) RGB
    """
    banner = Image.new('RGB', (750, 400), banner_color)
    selected = cats[:n_cats]

    for i, cat_bbox in enumerate(selected):
        # 算 mask
        final_mask = smart_fill_holes(arr, cat_bbox, foreground_mask)
        # 提取 (用更小的 padding 让 cat 撑满 banner)
        out_arr, ok = extract_cat(
            arr, cat_bbox, final_mask,
            target_size=target_size_for_extract,
            padding=padding,
        )
        if not ok:
            continue

        # 找 cat 主体 bbox in out_arr
        a = out_arr[:, :, 3]
        sub_ys, sub_xs = np.where(a > 0)
        if len(sub_ys) == 0:
            continue
        sub_x1, sub_y1 = int(sub_xs.min()), int(sub_ys.min())
        sub_x2, sub_y2 = int(sub_xs.max()), int(sub_ys.max())
        sub_w = sub_x2 - sub_x1 + 1
        sub_h = sub_y2 - sub_y1 + 1

        # resize: 高 fill target_h
        scale = target_h / sub_h
        new_w, new_h = int(sub_w * scale), target_h
        if new_w > 250:  # 槽位宽
            new_w = 250
            scale = 250 / sub_w
            new_h = int(sub_h * scale)

        rgba = out_arr[sub_y1:sub_y2 + 1, sub_x1:sub_x2 + 1]
        rgba_pil = Image.fromarray(rgba, 'RGBA').resize((new_w, new_h), Image.LANCZOS)

        px = i * 250 + (250 - new_w) // 2
        py = (400 - new_h) // 2
        banner.paste(rgba_pil, (px, py), rgba_pil)

    return banner


# ─────────────────────────────────────────────────────────────────────
# Post-processing (v1.1, basic implementations — full versions in v1.1+)
# ─────────────────────────────────────────────────────────────────────

def add_white_outline(img: Image.Image, outline_width: int = 4) -> Image.Image:
    """Add a white outline around opaque pixels of an RGBA image.

    Args:
        img: Input RGBA PIL Image.
        outline_width: Outline thickness in pixels.

    Returns:
        New RGBA PIL Image with white outline.
    """
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    alpha = np.array(img)[:, :, 3]
    # Dilate the alpha mask
    structure = np.ones((3, 3), dtype=bool)
    dilated = ndimage.binary_dilation(alpha > 0, structure=structure, iterations=outline_width)
    outline_mask = dilated & (alpha == 0)
    # Build result: where outline, make white opaque; keep original elsewhere
    arr = np.array(img).copy()
    arr[outline_mask] = [255, 255, 255, 255]
    return Image.fromarray(arr, "RGBA")


def add_drop_shadow(
    img: Image.Image,
    offset: tuple = (0, 2),
    blur: int = 3,
    color: tuple = (0, 0, 0, 100),
) -> Image.Image:
    """Add a soft drop shadow under the opaque pixels of an RGBA image.

    Args:
        img: Input RGBA PIL Image.
        offset: (dx, dy) shadow displacement.
        blur: Gaussian blur radius.
        color: Shadow RGBA color.

    Returns:
        New RGBA PIL Image with shadow on a transparent canvas.
    """
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    arr = np.array(img)
    alpha = arr[:, :, 3]
    # Create shadow mask
    shadow = np.zeros_like(arr)
    shadow[alpha > 0] = color
    # Offset
    dx, dy = offset
    canvas = np.zeros_like(arr)
    h, w = alpha.shape
    # Compute source/dest slices with bounds check
    src_y1, src_y2 = max(0, -dy), min(h, h - dy)
    dst_y1, dst_y2 = max(0, dy), min(h, h + dy)
    src_x1, src_x2 = max(0, -dx), min(w, w - dx)
    dst_x1, dst_x2 = max(0, dx), min(w, w + dx)
    canvas[dst_y1:dst_y2, dst_x1:dst_x2] = shadow[src_y1:src_y2, src_x1:src_x2]
    # Blur the shadow via PIL
    shadow_img = Image.fromarray(canvas, "RGBA").filter(
        __import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(blur)
    )
    # Composite: shadow first, then original on top
    result = Image.alpha_composite(shadow_img, img)
    return result
