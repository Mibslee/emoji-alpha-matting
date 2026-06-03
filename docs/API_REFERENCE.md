# 📖 API Reference

> Complete reference for `emoji-alpha-matting`'s Python API and CLI.

> 💡 New to the library? Start with [GETTING_STARTED.md](GETTING_STARTED.md) and [COOKBOOK.md](COOKBOOK.md).

---

## 📑 Table of Contents

- [Python API](#-python-api)
  - [`EmojiMatting`](#emojimatting)
  - [`MattingConfig`](#mattingconfig)
  - [`process()`](#process)
  - [`process_pil()`](#process_pil)
  - [`process_async()`](#process_async-110)
  - [Post-processing](#postprocessing)
  - [Exceptions](#exceptions)
- [CLI Reference](#-cli-reference)
- [Error Codes](#-error-codes)

---

## 🐍 Python API

### `EmojiMatting`

```python
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(
    tool="birefnet",       # see MattingConfig
    **kwargs,               # forwarded to MattingConfig
)
```

Main entry point. **Stateless** — safe to share across threads (each call creates its own model instance if needed).

**Constructor:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `tool` | `str` | `"birefnet"` | Backend: `"birefnet"`, `"birefnet-hr"`, `"birefnet-dynamic"`, `"rembg"` |
| `**kwargs` | — | — | Forwarded to `MattingConfig` (see below) |

**Attributes (after init):**

| Attribute | Type | Description |
|---|---|---|
| `matting.config` | `MattingConfig` | The effective config |
| `matting.backend` | `BaseBackend` | Loaded backend instance |

---

### `MattingConfig`

```python
from emoji_alpha_matting import MattingConfig

config = MattingConfig(
    tool="birefnet",
    padding=8,
    target_size=240,
    banner_color=(255, 140, 0),
    banner_layout="grid",
    strict_binarize=True,
    device="auto",
    min_emoji_area=5000,
    connectivity=2,
    auto_detect_grid=False,
    grid_rows=3,
    grid_cols=4,
)
```

**Full parameter table:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `tool` | `str` | `"birefnet"` | AI backend (see above) |
| `padding` | `int` | `8` | Pixels of padding around each emoji (after fit-resize) |
| `target_size` | `int` | `240` | Output PNG size (square) |
| `banner_color` | `tuple \| str \| None` | `None` | Banner background. `None` = no banner, tuple = RGB, str = hex `"#FF8C00"` |
| `banner_layout` | `str` | `"grid"` | `"grid"`, `"row"`, `"featured"`, or `"custom"` |
| `strict_binarize` | `bool` | `True` | Apply `NEAREST + threshold=128` to remove feathering |
| `device` | `str` | `"auto"` | `"auto"`, `"cpu"`, `"cuda"`, `"mps"` |
| `min_emoji_area` | `int` | `5000` | Drop connected components smaller than this many pixels |
| `connectivity` | `int` | `2` | `1` = 4-connectivity, `2` = 8-connectivity (more permissive) |
| `auto_detect_grid` | `bool` | `False` | Auto-detect grid (v1.1+) |
| `grid_rows` | `int \| None` | `None` | Force row count (else auto) |
| `grid_cols` | `int \| None` | `None` | Force col count (else auto) |
| `keep_intermediate` | `bool` | `False` | Save alpha masks + intermediate PNGs to `out/_intermediate/` |

**Validation:**

```python
config = MattingConfig(tool="birefnet", padding=-1)
# ❌ ValueError: padding must be >= 0, got -1
```

---

### `process()`

```python
result = matting.process(
    source="path/to/pack.png",      # or Path or PIL.Image
    output_dir="path/to/output/",
    banner=True,                    # generate banner.jpg (default True)
    banner_color="#FF8C00",         # override config.banner_color (str hex or RGB tuple)
)
```

**Process a single source image.**

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `str \| Path \| PIL.Image` | required | Input image path or already-loaded PIL Image |
| `output_dir` | `str \| Path` | required | Where to write `emoji_*.png` and `banner.jpg` |
| `banner` | `bool` | `True` | If `False`, skip banner generation |
| `banner_color` | `str \| tuple \| None` | `None` | Override `config.banner_color`. `None` = use config. `"#FF8C00"` or `(255, 140, 0)` |

**Returns:**

```python
{
    "emojis": [
        {"path": "/abs/path/emoji_01_play.png", "name": "play", "index": 1, "valid": True},
        ...
    ],
    "banner": "/abs/path/banner.jpg" | None,   # None if banner=False or banner_color=None
}
```

**Raises:**

- `FileNotFoundError` — `source` doesn't exist
- `ValueError` — `source` is not a valid image
- `MattingError` — see [Exceptions](#exceptions)

**Example:**

```python
import json
from pathlib import Path
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=8)
result = matting.process(
    source="pack.png",
    output_dir="out/",
    banner_color="#FF8C00",   # hex string works too
)
print(f"Generated {len(result['emojis'])} stickers + banner at {result['banner']}")
# Save metadata
Path("out/metadata.json").write_text(
    json.dumps(result, indent=2, default=str)
)
```

---

### `process_pil()`

```python
from PIL import Image
from emoji_alpha_matting import process_pil

img = Image.open("pack.png")
emoji_images, banner = process_pil(
    matting=matting,
    image=img,
    banner_color="#FF8C00",
)
# emoji_images: List[PIL.Image]  (RGBA, 240×240)
# banner: PIL.Image | None      (RGB, 750×400) or None if banner_color=None
```

**Process an already-loaded PIL Image** (no file I/O). Useful for:
- Web APIs (FastAPI / Flask) — image is already in memory
- Jupyter notebooks
- Composing with other image operations

---

### `process_async()` _(1.1.0+)_

```python
import asyncio
from emoji_alpha_matting import process_async

async def batch():
    matting = EmojiMatting(tool="birefnet")
    tasks = [process_async(matting, f"src{i}.png", f"out{i}/") for i in range(10)]
    return await asyncio.gather(*tasks, return_exceptions=True)
```

**Async wrapper** around `process()` for high-throughput services.

> ⚠️ v1.1.0 feature — currently in development.

---

### Postprocessing

```python
from emoji_alpha_matting.postprocess import (
    add_white_outline,
    add_drop_shadow,
    quantize_alpha,
    smooth_edges,
)
```

**`add_white_outline(img, outline_width=4)`**

Add a white outline around opaque pixels. Returns RGBA `PIL.Image`.

```python
img = add_white_outline(img, outline_width=4)
```

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input |
| `outline_width` | `int` | `4` | Pixels of outline |

**`add_drop_shadow(img, offset=(0,2), blur=3, color=(0,0,0,100))`**

Add a soft drop shadow.

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input |
| `offset` | `tuple` | `(0, 2)` | `(dx, dy)` shadow offset |
| `blur` | `int` | `3` | Gaussian blur radius |
| `color` | `tuple` | `(0, 0, 0, 100)` | Shadow RGBA |

**`quantize_alpha(img, levels=2)`**

Reduce alpha channel to discrete levels. Useful for clean 1-bit/2-bit alpha.

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input |
| `levels` | `int` | `2` | Number of alpha levels (2 = binary) |

**`smooth_edges(img, radius=1)`**

Light Gaussian smoothing on alpha edges (counter-strict-binarize).

| Param | Type | Default | Description |
|---|---|---|---|
| `img` | `PIL.Image` (RGBA) | required | Input |
| `radius` | `float` | `1.0` | Smoothing radius |

> ⚠️ `postprocess` module is planned for v1.1.

---

### Exceptions

All exceptions inherit from `emoji_alpha_matting.MattingError`:

```python
from emoji_alpha_matting import (
    MattingError,            # base
    BackendNotAvailableError, # see below
    InvalidImageError,
    ModelDownloadError,
    OutOfMemoryError,
    ProcessingTimeoutError,
)
```

| Exception | Cause | Fix |
|---|---|---|
| `BackendNotAvailableError` | Backend `tool=` not installed | `pip install "emoji-alpha-matting[full]"` |
| `InvalidImageError` | Source is corrupt / wrong format | Convert to RGB PNG first |
| `ModelDownloadError` | HuggingFace download failed | Set `HF_ENDPOINT=https://hf-mirror.com` or use rembg |
| `OutOfMemoryError` | Image too large for available RAM/GPU | Resize source, use `device="cpu"`, or use rembg |
| `ProcessingTimeoutError` | Took longer than `timeout=` seconds | Increase timeout or use rembg |

**Catching:**

```python
from emoji_alpha_matting import EmojiMatting, MattingError

matting = EmojiMatting()
try:
    emojis = matting.process("huge.png", "out/")
except MattingError as e:
    print(f"❌ Matting failed: {e}")
    # Fallback: try with smaller target
    matting.config.target_size = 120
    emojis = matting.process("huge.png", "out/")
```

---

## 🖥️ CLI Reference

```bash
emoji-matting [OPTIONS] SOURCE OUTPUT_DIR
```

### Positional Arguments

| Arg | Description |
|---|---|
| `SOURCE` | Path to source image (3×4 grid + checkerboard background) |
| `OUTPUT_DIR` | Directory to write emoji_*.png and banner.jpg |

### Options

| Flag | Type | Default | Description |
|---|---|---|---|
| `--tool` | choice | `birefnet` | `birefnet`, `birefnet-hr`, `birefnet-dynamic`, `rembg` |
| `--padding` | int | `8` | Padding pixels around each emoji |
| `--target-size` | int | `240` | Output PNG size |
| `--banner-color` | str | `None` | Hex `"#FF8C00"` or `none` |
| `--banner-layout` | choice | `grid` | `grid`, `row`, `featured` |
| `--min-area` | int | `5000` | Min emoji area in pixels |
| `--device` | choice | `auto` | `auto`, `cpu`, `cuda`, `mps` |
| `--overwrite` | flag | `False` | Overwrite existing outputs |
| `--quiet` | flag | `False` | Suppress progress output |
| `--version` | flag | — | Show version and exit |
| `--help` | flag | — | Show help and exit |

### Examples

```bash
# Default (BiRefNet, birefnet backend)
emoji-matting pack.png out/

# Use rembg (faster, lower quality)
emoji-matting pack.png out/ --tool rembg

# Custom banner color (WeChat orange)
emoji-matting pack.png out/ --banner-color "#FF8C00"

# No banner
emoji-matting pack.png out/ --banner-color none

# Smaller padding (tighter crops)
emoji-matting pack.png out/ --padding 2

# Force CPU
emoji-matting pack.png out/ --device cpu

# Get JSON metadata
emoji-matting pack.png out/ --json
# {"emojis": [...], "banner": "...", "stats": {"time_s": 11.0}}
```

---

## 🚨 Error Codes

CLI exit codes:

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Generic error (uncaught exception) |
| `2` | Invalid CLI arguments |
| `3` | Source file not found |
| `4` | Source file invalid / corrupt |
| `5` | Backend not available (missing `[full]` install) |
| `6` | Model download failed |
| `7` | Out of memory |
| `8` | Processing timeout |

**Use in scripts:**

```bash
emoji-matting pack.png out/ || {
    case $? in
        3) echo "Source file not found" ;;
        5) echo "Install full: pip install emoji-alpha-matting[full]" ;;
        6) echo "HuggingFace unreachable; try --tool rembg" ;;
        7) echo "OOM; try --device cpu or --tool rembg" ;;
    esac
}
```

---

## 📚 Related docs

- [GETTING_STARTED.md](GETTING_STARTED.md) — Setup + first run
- [COOKBOOK.md](COOKBOOK.md) — 12+ production recipes
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — Common errors + fixes
- [algorithm.md](algorithm.md) — How the pipeline works under the hood

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
