# 🚀 Getting Started with emoji-alpha-matting

> A detailed, step-by-step guide to install, configure, and run `emoji-alpha-matting` on macOS, Linux, and Windows.

This document covers everything beyond the [Quick Start in the README](../README.md) — including multi-platform setup, virtual environment best practices, GPU acceleration, and integration into production pipelines.

---

## 📑 Table of Contents

1. [Prerequisites](#-prerequisites)
2. [Installation](#-installation)
3. [Verify Your Setup](#-verify-your-setup)
4. [Your First Run](#-your-first-run)
5. [Python API Deep Dive](#-python-api-deep-dive)
6. [GPU Acceleration](#-gpu-acceleration)
7. [Common Workflows](#-common-workflows)
8. [Next Steps](#-next-steps)

---

## 📋 Prerequisites

### System Requirements

| Resource | Minimum | Recommended |
|---|---|---|
| **Python** | 3.11 | 3.12 |
| **RAM** | 4 GB | 8 GB+ |
| **Disk (BiRefNet)** | 1 GB free | 2 GB free (model cache) |
| **Disk (rembg)** | 200 MB free | 500 MB free |
| **CPU cores** | 2 | 4+ (for batch processing) |
| **GPU (optional)** | — | NVIDIA with 4GB+ VRAM, or Apple Silicon |

### Supported Operating Systems

| OS | Tested Versions | Notes |
|---|---|---|
| **macOS** | 12+ (Monterey) | Apple Silicon natively supported |
| **Ubuntu** | 20.04, 22.04, 24.04 | Best for GPU + production |
| **Debian** | 11, 12 | Same as Ubuntu |
| **Windows** | 10, 11 | Use WSL2 for best experience |
| **Other Linux** | — | Should work, untested |

### Network Requirements

- Initial install downloads ~200 MB (BiRefNet) or ~20 MB (rembg)
- HuggingFace model cache: `~/.cache/huggingface/` (Linux) or `~/Library/Caches/huggingface/` (macOS)
- **No internet required** after first model download

---

## 🛠 Installation

### Method 1: pip (Recommended for most users)

```bash
# Create a virtual environment (strongly recommended)
python3 -m venv .venv
source .venv/bin/activate    # macOS/Linux
# .venv\Scripts\activate     # Windows PowerShell

# Upgrade pip
pip install --upgrade pip

# Install emoji-alpha-matting with BiRefNet backend (recommended)
pip install "emoji-alpha-matting[full]"

# OR install with only rembg backend (lighter)
pip install emoji-alpha-matting
```

### Method 2: uv (Fastest, 10-100x faster than pip)

```bash
# Install uv first
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create venv + install in one command
uv venv .venv
source .venv/bin/activate
uv pip install "emoji-alpha-matting[full]"
```

### Method 3: From Source (For contributors / latest features)

```bash
git clone https://github.com/Mibslee/emoji-alpha-matting.git
cd emoji-alpha-matting

# Create venv
python3 -m venv .venv
source .venv/bin/activate

# Editable install with dev dependencies
pip install -e ".[dev,full]"

# Run tests
pytest tests/ -v
```

### Method 4: Docker (For CI / production)

```dockerfile
# Dockerfile (example)
FROM python:3.12-slim

RUN pip install --no-cache-dir "emoji-alpha-matting[full]"

WORKDIR /data
ENTRYPOINT ["emoji-matting"]
```

```bash
# Build + run
docker build -t emoji-matting .
docker run --rm -v $(pwd)/out:/data/out -v $(pwd)/sources:/data/sources \
    emoji-matting /data/sources/pack.png /data/out --tool birefnet
```

---

## ✅ Verify Your Setup

After installation, verify everything works:

### Quick smoke test

```bash
emoji-matting --version
# emoji-alpha-matting 1.0.0

emoji-matting --help
# Usage: emoji-matting [OPTIONS] SOURCE OUTPUT_DIR
# ...
```

### Python API test

```bash
python3 -c "
from emoji_alpha_matting import EmojiMatting
print('✅ emoji-alpha-matting is installed and importable')
print(f'   Version: {__import__(\"emoji_alpha_matting\").__version__}')
"
```

### Backend-specific tests

```bash
# Test BiRefNet (downloads ~750MB model on first run, then caches)
python3 -c "
from emoji_alpha_matting import EmojiMatting
matting = EmojiMatting(tool='birefnet')
print(f'✅ BiRefNet backend loaded: {matting.config.tool}')
"

# Test rembg
python3 -c "
from emoji_alpha_matting import EmojiMatting
matting = EmojiMatting(tool='rembg')
print(f'✅ rembg backend loaded: {matting.config.tool}')
"
```

If the first BiRefNet test takes 10+ seconds, that's normal — it's downloading the model.

---

## 🎬 Your First Run

### Option A: Use a sample image

If you don't have a sticker pack image handy, you can generate a test image:

```bash
# Create a 1024x1024 test image with a checkerboard + 4 cats (placeholder)
python3 -c "
from PIL import Image, ImageDraw
img = Image.new('RGB', (1024, 1024), (240, 240, 240))
draw = ImageDraw.Draw(img)
# Checkerboard
for x in range(0, 1024, 64):
    for y in range(0, 1024, 64):
        if (x // 64 + y // 64) % 2 == 0:
            draw.rectangle([x, y, x+64, y+64], fill=(255, 255, 255))
img.save('/tmp/test_sticker_pack.png')
print('Test image saved to /tmp/test_sticker_pack.png')
"
```

### Option B: Use your own image

Save your sticker pack source as `pack.png` and run:

```bash
emoji-matting pack.png output/ --tool birefnet
```

### Expected output

```
output/
├── emoji_01.png        # 240×240 RGBA, transparent background
├── emoji_02.png
├── ...
├── emoji_N.png
└── banner.jpg          # 750×400 banner image
```

Open `output/banner.jpg` to see all your stickers arranged!

---

## 🐍 Python API Deep Dive

### Basic usage

```python
from emoji_alpha_matting import EmojiMatting

# Create a matting instance
matting = EmojiMatting(tool="birefnet", padding=8)

# Process a single image
emojis = matting.process(
    source="path/to/pack.png",
    output_dir="path/to/output/",
    banner_color="#FF8C00",  # orange WeChat-style banner
)

# `emojis` is a list of dicts: [{"name": "emoji_01.png", "path": "...", "size": (240, 240)}]
print(f"Generated {len(emojis)} emojis")
```

### Custom configuration

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig

config = MattingConfig(
    tool="birefnet",                # "birefnet" | "rembg" | "birefnet-hr" | "birefnet-dynamic"
    padding=8,                       # px around each emoji (default: 8)
    target_size=240,                 # output PNG size (default: 240)
    banner_color=(255, 140, 0),      # RGB tuple OR hex string OR None
    banner_layout="grid",            # "grid" | "row" | "featured"
    strict_binarize=True,            # remove feathering (recommended)
    device="auto",                   # "auto" | "cpu" | "cuda" | "mps"
    min_emoji_area=5000,             # min pixel area to keep an emoji
    connectivity=2,                  # 4-connectivity (1) or 8-connectivity (2)
)

matting = EmojiMatting(config)
emojis = matting.process("pack.png", "out/")
```

### Processing multiple images in a loop

```python
from pathlib import Path
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet")
source_dir = Path("./sticker_packs")
output_root = Path("./output")

for pack_path in source_dir.glob("*.png"):
    output_dir = output_root / pack_path.stem
    print(f"Processing {pack_path.name}...")
    emojis = matting.process(
        source=str(pack_path),
        output_dir=str(output_dir),
        banner_color="#FFB6C1",  # pink
    )
    print(f"  → {len(emojis)} emojis + 1 banner")
```

### Working with PIL Images directly

```python
from PIL import Image
from emoji_alpha_matting import EmojiMatting, process_pil

# If you already have a PIL Image
img = Image.open("pack.png")
matting = EmojiMatting(tool="birefnet")
emoji_images, banner = process_pil(matting, img, banner_color="#FF8C00")

# emoji_images is a list of PIL.Image (RGBA)
# banner is a PIL.Image (RGB)
emoji_images[0].save("first_emoji.png")
banner.save("banner.jpg", quality=92)
```

### Custom post-processing

```python
from emoji_alpha_matting import EmojiMatting
from emoji_alpha_matting.core import add_drop_shadow, add_white_outline

matting = EmojiMatting(tool="birefnet")
emojis = matting.process("pack.png", "out/", banner_color=None)

for emoji_meta in emojis:
    img = Image.open(emoji_meta["path"])
    # Add a 4px white outline (popular for stickers!)
    img = add_white_outline(img, outline_width=4)
    # Add a subtle drop shadow
    img = add_drop_shadow(img, offset=(0, 2), blur=3, color=(0, 0, 0, 80))
    img.save(emoji_meta["path"])
```

---

## ⚡ GPU Acceleration

### Apple Silicon (M1/M2/M3/M4)

GPU acceleration is **automatic** — BiRefNet will use the Metal Performance Shaders (MPS) backend.

```python
# Auto-detect (default)
matting = EmojiMatting(tool="birefnet", device="auto")

# Explicitly use MPS
matting = EmojiMatting(tool="birefnet", device="mps")
```

**Expected speedup on M2 Pro:** ~3-4x faster than CPU

### NVIDIA CUDA

```bash
# Install PyTorch with CUDA support FIRST
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Then install emoji-alpha-matting
pip install "emoji-alpha-matting[full]"
```

```python
matting = EmojiMatting(tool="birefnet", device="cuda")
```

**Expected speedup on RTX 3080:** ~30x faster than CPU

### Verifying GPU is being used

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Device count: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"Current device: {torch.cuda.get_device_name(0)}")
```

---

## 🔄 Common Workflows

### Workflow 1: WeChat Sticker Pack Production

```bash
# 1. Drop your source.png (3×4 grid + checkerboard) into ./source/
# 2. Generate the standard WeChat pack
emoji-matting source/pack.png output/wechat/ \
    --tool birefnet \
    --target-size 240 \
    --banner-color "#FF8C00"

# 3. Output:
#    output/wechat/emoji_01.png  (240×240 for cover)
#    output/wechat/emoji_01.png  → resize to 120×120 for main image
#    output/wechat/banner.jpg    (750×400 for banner)
```

### Workflow 2: Multi-Source Batch

```bash
# Process 50 packs in a loop
for pack in sources/*.png; do
    name=$(basename "$pack" .png)
    emoji-matting "$pack" "output/$name/" --tool rembg --padding 6
done
```

Or in Python (faster, parallelizable):

```python
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from emoji_alpha_matting import EmojiMatting

def process_one(pack_path):
    matting = EmojiMatting(tool="rembg")
    return matting.process(str(pack_path), f"output/{pack_path.stem}/")

with ProcessPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process_one, Path("sources").glob("*.png")))
```

### Workflow 3: Custom Banner Design

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig

config = MattingConfig(
    tool="birefnet",
    banner_color="#FFFFFF",           # white background
    banner_layout="featured",         # 1 large + 11 small
    banner_title="My Sticker Pack",   # add text
    banner_subtitle="@shanestudio",
)
matting = EmojiMatting(config)
matting.process("pack.png", "out/")
```

### Workflow 4: CI/CD Integration

```yaml
# .github/workflows/generate-stickers.yml
name: Generate Stickers
on: [push]
jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install "emoji-alpha-matting[full]"
      - run: |
          emoji-matting source/pack.png output/ --tool birefnet
          # Upload as build artifact
      - uses: actions/upload-artifact@v4
        with:
          name: sticker-pack
          path: output/
```

---

## 🎓 Next Steps

- 📖 Read the [Algorithm deep-dive](algorithm.md) to understand the pipeline
- 🐛 Hit an error? Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- 🛠 Want to contribute? Read [CONTRIBUTING_DEV.md](CONTRIBUTING_DEV.md)
- 💬 Have a question? Open a [Discussion](https://github.com/Mibslee/emoji-alpha-matting/discussions)
- ⭐ Found this useful? [Star the repo](https://github.com/Mibslee/emoji-alpha-matting)!

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
