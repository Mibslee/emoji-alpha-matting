"""Quick smoke test for the core pipeline (no model download needed)."""

import numpy as np
from PIL import Image
from scipy import ndimage

from emoji_alpha_matting.core import (
    DEFAULT_LABELS,
    extract_cat,
    find_cats,
    is_hole_bg_color,
    make_banner,
    smart_fill_holes,
    validate_image,
)
from emoji_alpha_matting.matting import EmojiMatting, MattingConfig


def test_find_cats_simple():
    """Test connected components with a known shape."""
    # 3x3 grid of 4x4 squares
    mask = np.zeros((12, 12), dtype=bool)
    mask[1:5, 1:5] = True
    mask[1:5, 7:11] = True
    mask[7:11, 1:5] = True
    cats = find_cats(mask, top_k=3)
    assert len(cats) == 3
    print("✅ test_find_cats_simple")


def test_is_hole_bg_color():
    """Test checkerboard color detection."""
    BG = np.array([235, 235, 235])  # 棋盘格灰格
    BG_WHITE = np.array([254, 254, 254])  # 棋盘格白格
    HIGHLIGHT = np.array([220, 200, 180])  # 暹罗猫深米色高光 (跟 BG 距离足够远)
    bg_pixels = np.array([BG, BG_WHITE, BG, BG_WHITE])
    hl_pixels = np.array([HIGHLIGHT, HIGHLIGHT, HIGHLIGHT, HIGHLIGHT])
    # 25% BG, 75% 高光
    mixed = np.array([BG, HIGHLIGHT, HIGHLIGHT, HIGHLIGHT])
    assert is_hole_bg_color(bg_pixels) > 0.5, f"BG should be detected, got {is_hole_bg_color(bg_pixels)}"
    assert is_hole_bg_color(hl_pixels) < 0.5, f"Highlight should not be BG, got {is_hole_bg_color(hl_pixels)}"
    assert is_hole_bg_color(mixed) < 0.5  # 25% BG 不算内部洞
    print("✅ test_is_hole_bg_color")


def test_validate_image():
    """Test validate_image: edge/corner/semi alpha checks."""
    # 完美: 全 0 透明 + 中间一个 4x4 不透明
    arr = np.zeros((20, 20, 4), dtype=np.uint8)
    arr[8:12, 8:12, 3] = 255
    arr[8:12, 8:12, :3] = 100
    assert validate_image(arr)
    print("✅ test_validate_image (clean)")

    # 失败: 边缘有 alpha
    arr2 = arr.copy()
    arr2[0, 0, 3] = 255
    assert not validate_image(arr2)
    print("✅ test_validate_image (edge alpha)")

    # 失败: 半透明
    arr3 = arr.copy()
    arr3[10, 10, 3] = 128
    assert not validate_image(arr3)
    print("✅ test_validate_image (semi)")


def test_extract_cat_synthetic():
    """Test extract_cat with synthetic 1:1 cat on checkerboard."""
    # 100x100 棋盘格
    arr = np.zeros((100, 100, 3), dtype=np.uint8) + 240
    arr[0:50:2, 0:50:2] = 235
    arr[1:50:2, 1:50:2] = 235
    arr[50:100:2, 50:100:2] = 235
    arr[51:100:2, 51:100:2] = 235
    # 50x50 cat in center (深棕色)
    arr[25:75, 25:75] = (100, 50, 30)

    # mask: 整个 50x50
    foreground = np.zeros((100, 100), dtype=bool)
    foreground[25:75, 25:75] = True

    cat_bbox = {'x1': 25, 'y1': 25, 'x2': 74, 'y2': 74}
    final_mask = smart_fill_holes(arr, cat_bbox, foreground)
    out_arr, ok = extract_cat(arr, cat_bbox, final_mask, target_size=240, padding=8)
    assert ok
    assert validate_image(out_arr), "Output failed validation"
    print(f"✅ test_extract_cat_synthetic (cat 50x50 -> 240x240)")


def test_full_pipeline_synthetic():
    """Test full pipeline: 12 cats on checkerboard."""
    import os
    import tempfile
    from unittest.mock import patch

    # 3x4 grid of 80x80 cats on 300x400 background
    H, W = 300, 400
    arr = np.ones((H, W, 3), dtype=np.uint8) * 240
    # 棋盘格
    for y in range(0, H, 20):
        for x in range(0, W, 20):
            if (y // 20 + x // 20) % 2 == 0:
                arr[y:y + 20, x:x + 20] = 235

    # 12 cat
    foreground = np.zeros((H, W), dtype=bool)
    cats = []
    for row in range(3):
        for col in range(4):
            x1 = col * 100 + 10
            y1 = row * 100 + 10
            x2 = x1 + 80
            y2 = y1 + 80
            arr[y1:y2, x1:x2] = (100 + row * 30, 50 + col * 20, 30)
            foreground[y1:y2, x1:x2] = True
            cats.append({'x1': x1, 'y1': y1, 'x2': x2 - 1, 'y2': y2 - 1})

    # Patch get_alpha (用 matting 模块路径, 避开 import 缓存)
    with patch('emoji_alpha_matting.matting.get_alpha', return_value=foreground.astype(np.uint8) * 255):
        matting = EmojiMatting(tool='rembg', padding=8)  # tool 名不重要, 已经被 patch
        with tempfile.TemporaryDirectory() as tmp:
            # 需要先存个 fake source
            fake_src = os.path.join(tmp, 'fake.png')
            Image.fromarray(arr).save(fake_src)
            results = matting.process(fake_src, os.path.join(tmp, 'out'))
            valid = sum(r['valid'] for r in results['emojis'])
            assert valid == 12, f"Expected 12 valid, got {valid}"
            assert results['banner'] is not None
            print(f"✅ test_full_pipeline_synthetic (12 valid, banner ok)")


def test_missing_source_friendly_error():
    """Test that missing source file gives a friendly error, not a traceback."""
    import tempfile
    from unittest.mock import patch
    with patch('emoji_alpha_matting.matting.get_alpha'):
        matting = EmojiMatting(tool='rembg')
        with tempfile.TemporaryDirectory() as tmp:
            try:
                matting.process('/nonexistent/path/does_not_exist.png', tmp)
            except FileNotFoundError as e:
                assert '源图不存在' in str(e)
                assert 'emoji-matting' in str(e)  # example command shown
                print("✅ test_missing_source_friendly_error")
                return
            raise AssertionError("Expected FileNotFoundError for missing source")


if __name__ == '__main__':
    import os
    test_find_cats_simple()
    test_is_hole_bg_color()
    test_validate_image()
    test_extract_cat_synthetic()
    test_full_pipeline_synthetic()
    test_missing_source_friendly_error()
    print("\n🎉 All tests passed!")
