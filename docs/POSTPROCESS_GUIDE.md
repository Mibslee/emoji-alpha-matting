# 🎨 Postprocessing Guide

> Make your stickers **production-ready** with outline, shadow, smoothing, and other finishing touches.

> 💡 Postprocessing runs **after** `emoji-matting` generates raw transparent PNGs. All functions in this guide are pure-Pillow — no extra dependencies.

---

## 📑 Table of Contents

- [Quick start](#-quick-start)
- [White outline (WeChat style)](#-white-outline-wechat-style)
- [Drop shadow](#-drop-shadow)
- [Outline + shadow (the WeChat look)](#-outline--shadow-the-wechat-look)
- [Quantize alpha (1-bit/2-bit clean)](#-quantize-alpha-1-bit2-bit-clean)
- [Smooth edges (anti-strict-binarize)](#-smooth-edges-anti-strict-binarize)
- [Batch postprocess (scripted)](#-batch-postprocess-scripted)
- [When to use what](#-when-to-use-what)

---

## 🚀 Quick start

```python
from PIL import Image
from emoji_alpha_matting import (
    add_white_outline,
    add_drop_shadow,
    quantize_alpha,
    smooth_edges,
)

cat = Image.open("emoji_01_play.png").convert("RGBA")

# Most common: 4px white outline + 2px soft shadow
outlined = add_white_outline(cat, outline_width=4)
final = add_drop_shadow(outlined, offset=(0, 2), blur=3, color=(0, 0, 0, 100))
final.save("emoji_01_play_final.png")
```

> 💡 Functions work on **any** RGBA image, not just emoji-matting output. You can use them on PNGs from Photoshop, GIMP, or any other source.

---

## ✨ White outline (WeChat style)

WeChat's official sticker spec has a 3-4px white outline around the subject. This is what makes stickers "pop" on any background.

```python
from emoji_alpha_matting import add_white_outline

outlined = add_white_outline(cat, outline_width=4)
outlined.save("emoji_with_outline.png")
```

**Parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input image |
| `outline_width` | `int` | `4` | Outline thickness in pixels (typical: 2-6) |

**Visualization:**

| Width | Look |
|---|---|
| 2 | Subtle, light apps (WeChat mini) |
| 4 | **Recommended for WeChat Sticker Open Platform** |
| 6 | Bold, large-format stickers (LINE, KakaoTalk) |
| 8 | Very bold, poster-like |

---

## 🌑 Drop shadow

Add depth by simulating a light source. Common in modern sticker apps (Telegram, Discord).

```python
from emoji_alpha_matting import add_drop_shadow

shadowed = add_drop_shadow(
    cat,
    offset=(0, 2),       # shadow 2px down
    blur=3,              # soft Gaussian blur
    color=(0, 0, 0, 100)  # black, 100/255 alpha
)
shadowed.save("emoji_with_shadow.png")
```

**Parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input image |
| `offset` | `tuple` | `(0, 2)` | `(dx, dy)` shadow displacement. `(0, 0)` = centered, `(2, 2)` = down-right |
| `blur` | `int` | `3` | Gaussian blur radius. `0` = sharp, `5+` = very soft |
| `color` | `tuple` | `(0, 0, 0, 100)` | Shadow RGBA color. Last value is alpha (0-255) |

**Common recipes:**

| Use case | offset | blur | color |
|---|---|---|---|
| iOS-style (subtle) | `(0, 1)` | `2` | `(0, 0, 0, 60)` |
| Material Design (medium) | `(0, 2)` | `3` | `(0, 0, 0, 100)` |
| Bold (Telegram sticker) | `(0, 3)` | `4` | `(0, 0, 0, 140)` |
| Tilted (cartoon) | `(2, 2)` | `3` | `(0, 0, 0, 120)` |

---

## 💎 Outline + shadow (the WeChat look)

WeChat's official sticker style is **outline + shadow together**. Apply in this order:

```python
from emoji_alpha_matting import add_white_outline, add_drop_shadow

# Step 1: Outline first (extends the shape)
outlined = add_white_outline(cat, outline_width=4)

# Step 2: Shadow on the outlined version
final = add_drop_shadow(outlined, offset=(0, 2), blur=3, color=(0, 0, 0, 100))

final.save("emoji_wechat_ready.png")
```

> ⚠️ **Order matters:** outline first, then shadow. If you reverse it, the shadow will only apply to the original shape, not the outline.

---

## 🔢 Quantize alpha (1-bit/2-bit clean)

Strict binarize (`NEAREST + threshold=128`) is the default. If you want even cleaner edges for pixel-art style:

```python
from emoji_alpha_matting import quantize_alpha

# 1-bit alpha (binary mask)
binary = quantize_alpha(cat, levels=2)

# 2-bit alpha (4 levels: 0, 85, 170, 255)
smooth2bit = quantize_alpha(cat, levels=4)
```

**Parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input image |
| `levels` | `int` | `2` | Number of alpha levels. `2` = binary, `256` = no-op |

**When to use:**
- `levels=2`: Web stickers, pixel art, retro look
- `levels=4`: Cleaner edges on dark backgrounds (less halo)
- `levels=8`: Best for high-DPI displays (rare)

---

## 🌊 Smooth edges (anti-strict-binarize)

If the strict binarize was **too aggressive** and lost soft details (e.g. hair, fur, smoke), smooth them back:

```python
from emoji_alpha_matting import smooth_edges

smooth = smooth_edges(cat, radius=1.0)
```

**Parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input image |
| `radius` | `float` | `1.0` | Smoothing radius (typical: 0.5-2.0) |

> ⚠️ Smooth edges may reintroduce halos on dark backgrounds. Test on your target surface.

---

## 🔁 Batch postprocess (scripted)

Process 12 stickers at once:

```python
from pathlib import Path
from PIL import Image
from emoji_alpha_matting import (
    EmojiMatting,
    add_white_outline,
    add_drop_shadow,
)

# Step 1: Generate raw stickers
matting = EmojiMatting(tool="birefnet")
result = matting.process(
    source="source.png",
    output_dir="out/raw/",
    banner_color="#FF8C00",
)

# Step 2: Postprocess each
for emoji_meta in result["emojis"]:
    if not emoji_meta.get("valid"):
        continue
    cat = Image.open(emoji_meta["path"]).convert("RGBA")
    cat = add_white_outline(cat, outline_width=4)
    cat = add_drop_shadow(cat, offset=(0, 2), blur=3)
    # Save to "out/final/" instead of overwriting raw
    raw_path = Path(emoji_meta["path"])
    final_path = raw_path.parent.parent / "final" / raw_path.name
    final_path.parent.mkdir(exist_ok=True)
    cat.save(final_path)
print(f"✅ 12 stickers postprocessed to out/final/")
```

---

## 🤔 When to use what

| You want to fix... | Use this |
|---|---|
| Edges look "fuzzy" on dark backgrounds | `add_white_outline(width=4)` |
| Sticker blends into background | `add_drop_shadow(offset=(0,2), blur=3)` |
| WeChat submission rejected for "no outline" | `add_white_outline(width=4)` + `add_drop_shadow(offset=(0,2), blur=3)` |
| Edges too "crunchy" (lost hair detail) | `smooth_edges(radius=1.0)` — but watch for halos |
| Pixel-art retro look | `quantize_alpha(levels=2)` |
| Subject has "bite marks" (white holes) | `add_white_outline(width=2)` + reduce post-processing in BiRefNet config |
| Need different styles for different platforms | Run postprocess in a loop with different params per platform |

**Rule of thumb:** Start with **`add_white_outline(width=4) + add_drop_shadow(offset=(0,2), blur=3)`** — this works for 80% of cases.

---

## 🧪 Test it locally

```python
# Generate one test sticker with all postprocessing styles
from PIL import Image
from emoji_alpha_matting import (
    add_white_outline, add_drop_shadow,
    quantize_alpha, smooth_edges,
)

cat = Image.open("emoji_01_play.png").convert("RGBA")

styles = {
    "outline_4": add_white_outline(cat, outline_width=4),
    "shadow_2": add_drop_shadow(cat, offset=(0, 2), blur=3),
    "outline_4_shadow_2": add_drop_shadow(
        add_white_outline(cat, outline_width=4),
        offset=(0, 2), blur=3
    ),
    "binary": quantize_alpha(cat, levels=2),
}
for name, img in styles.items():
    img.save(f"test_{name}.png")
print("Open test_*.png to compare styles")
```

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
