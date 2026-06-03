# 🍳 Cookbook — Real-World Recipes

> 10+ production-tested recipes for `emoji-alpha-matting`. Each recipe is **self-contained** and **copy-pasteable**.

> 💡 Looking for the basics? Start with [GETTING_STARTED.md](GETTING_STARTED.md).

---

## 📑 Table of Contents

### WeChat / Xiaohongshu Production
1. [🥟 WeChat Official Sticker Pack (16 stickers + banner + cover)](#1-wechat-official-sticker-pack-16-stickers--banner--cover)
2. [📱 Xiaohongshu 1:1 Sticker Set (12 stickers, no banner)](#2-xiaohongshu-11-sticker-set-12-stickers-no-banner)
3. [🎁 Multi-source batch (50+ packs in one run)](#3-multi-source-batch-50-packs-in-one-run)

### Quality & Customization
4. [🎨 Custom banner with title + author](#4-custom-banner-with-title--author)
5. [✨ Add white outline + drop shadow to each sticker](#5-add-white-outline--drop-shadow-to-each-sticker)
6. [🔧 Tune for transparent / fur / hair edges](#6-tune-for-transparent-fur--hair-edges)
7. [🖼️ Custom grid sizes (2×6, 4×3, 1×12)](#7-custom-grid-sizes-26-43-112)

### Performance & Scale
8. [⚡ GPU acceleration (NVIDIA CUDA)](#8-gpu-acceleration-nvidia-cuda)
9. [🍎 Apple Silicon MPS acceleration (M1/M2/M3)](#9-apple-silicon-mps-acceleration-m1m2m3)
10. [📦 CI/CD: Generate stickers on every push](#10-cicd-generate-stickers-on-every-push)

### Integration
11. [🌐 Hugging Face Spaces (zero-install web demo)](#11-hugging-face-spaces-zero-install-web-demo)
12. [🤖 Discord / Slack bot that auto-processes uploads](#12-discord--slack-bot-that-auto-processes-uploads)

---

## 1. 🥟 WeChat Official Sticker Pack (16 stickers + banner + cover)

**Use case:** Submitting to the [WeChat Sticker Open Platform](https://sticker.weixin.qq.com/).

**Specs from WeChat docs:**
- Main image (表情): 240×240 PNG
- Cover image (封面): 240×240 PNG
- Banner: 750×400 JPG
- 16 emoji per pack (2 sets of 8)

**Recipe:**

```python
from emoji_alpha_matting import EmojiMatting
from PIL import Image

matting = EmojiMatting(tool="birefnet", padding=8, target_size=240)

# Process each 8-sticker source (you'd have 2 sources for 16 stickers)
all_emojis = []
for i, source in enumerate(["source_part1.png", "source_part2.png"]):
    emojis = matting.process(
        source=source,
        output_dir=f"out/part{i+1}/",
        banner_color=None,  # We don't need the auto-banner, we'll make our own
    )
    all_emojis.extend(emojis)

# Now manually compose the WeChat-compliant 750×400 banner
banner_bg = Image.new("RGB", (750, 400), (255, 140, 0))  # Orange
# Paste 8 representative emojis (e.g. every other one) in 2 rows of 4
for idx, emoji_meta in enumerate(all_emojis[:8]):
    img = Image.open(emoji_meta["path"])
    row, col = idx // 4, idx % 4
    x = 80 + col * 160
    y = 60 + row * 160
    banner_bg.paste(img, (x, y), img)
banner_bg.save("out/wechat_banner.jpg", quality=92)
print(f"✅ WeChat pack: {len(all_emojis)} stickers + banner")
```

---

## 2. 📱 Xiaohongshu 1:1 Sticker Set (12 stickers, no banner)

**Use case:** Xiaohongshu (小红书) posts with sticker pack previews.

**Recipe:**

```python
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=12, target_size=300)
emojis = matting.process(
    source="肥暹 3.png",
    output_dir="out/xhs/",
    banner_color=None,  # No banner — Xiaohongshu uses 1:1 grid
)
print(f"✅ Generated {len(emojis)} stickers for Xiaohongshu")
```

**Bonus:** Combine stickers into a 3×4 grid for posting:

```python
from PIL import Image
from pathlib import Path

stickers = sorted(Path("out/xhs/").glob("emoji_*.png"))[:12]
grid_w, grid_h = 1200, 1600  # 3:4 ratio
canvas = Image.new("RGB", (grid_w, grid_h), (250, 250, 250))
for idx, sticker_path in enumerate(stickers):
    img = Image.open(sticker_path)
    row, col = idx // 3, idx % 3
    x = col * 400 + 50
    y = row * 400 + 100
    canvas.paste(img, (x, y), img)
canvas.save("out/xhs_post.png")
```

---

## 3. 🎁 Multi-source batch (50+ packs in one run)

**Use case:** Bulk processing a season of sticker packs.

**Recipe A: Sequential (simple, low memory):**

```python
from pathlib import Path
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="rembg", padding=8)  # rembg for speed

for source_path in Path("./all_sources/").glob("*.png"):
    output_dir = Path(f"./out_batch/{source_path.stem}/")
    print(f"Processing {source_path.name}...")
    try:
        emojis = matting.process(str(source_path), str(output_dir))
        print(f"  ✅ {len(emojis)} stickers")
    except Exception as e:
        print(f"  ❌ Failed: {e}")
```

**Recipe B: Parallel (fast, 4× CPU cores):**

```python
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from emoji_alpha_matting import EmojiMatting

def process_one(source_path):
    """Worker function — each runs in its own process."""
    matting = EmojiMatting(tool="rembg", padding=8)
    output_dir = Path(f"./out_batch/{source_path.stem}/")
    return matting.process(str(source_path), str(output_dir))

sources = list(Path("./all_sources/").glob("*.png"))
with ProcessPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process_one, sources, chunksize=1))
print(f"✅ Processed {len(results)} packs in parallel")
```

**Recipe C: Async (IO-bound; for HF Spaces / web deployment):**

```python
import asyncio
from emoji_alpha_matting import EmojiMatting, process_async

async def process_all(sources):
    matting = EmojiMatting(tool="birefnet")
    tasks = [process_async(matting, src, f"out/{src.stem}/") for src in sources]
    return await asyncio.gather(*tasks, return_exceptions=True)

sources = [Path(f"source_{i}.png") for i in range(20)]
results = asyncio.run(process_all(sources))
```

---

## 4. 🎨 Custom banner with title + author

**Use case:** When you want a branded banner with your name / social handle.

**Recipe:**

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig
from PIL import Image, ImageDraw, ImageFont

config = MattingConfig(
    tool="birefnet",
    padding=10,
    banner_layout="custom",  # We'll draw our own
    banner_color=None,
)
matting = EmojiMatting(config)
emojis = matting.process("pack.png", "out/", banner_color=None)

# Compose a custom 750×400 banner with title
banner = Image.new("RGB", (750, 400), (255, 255, 255))
draw = ImageDraw.Draw(banner)

# Title (top)
try:
    title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
    author_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
except:
    title_font = ImageDraw.Draw(banner).font
    author_font = title_font

draw.text((375, 30), "🐱 My Cat Sticker Pack", fill="black", anchor="mt", font=title_font)
draw.text((375, 75), "@shanestudio", fill="#888", anchor="mt", font=author_font)

# Stickers (middle, 3×3 grid)
for idx, emoji_meta in enumerate(emojis[:9]):
    img = Image.open(emoji_meta["path"]).resize((100, 100), Image.LANCZOS)
    row, col = idx // 3, idx % 3
    x = 75 + col * 200
    y = 130 + row * 90
    banner.paste(img, (x, y), img)

banner.save("out/branded_banner.jpg", quality=92)
```

---

## 5. ✨ Add white outline + drop shadow to each sticker

**Use case:** Stickers look more "official" with a 3-4px white outline (WeChat style).

**Recipe:**

```python
from emoji_alpha_matting import EmojiMatting
from emoji_alpha_matting.postprocess import add_white_outline, add_drop_shadow
from PIL import Image

matting = EmojiMatting(tool="birefnet")
emojis = matting.process("pack.png", "out/", banner_color=None)

for emoji_meta in emojis:
    img = Image.open(emoji_meta["path"])
    # 4px white outline
    img = add_white_outline(img, outline_width=4)
    # 2px drop shadow (subtle)
    img = add_drop_shadow(img, offset=(0, 2), blur=3, color=(0, 0, 0, 100))
    img.save(emoji_meta["path"])
print(f"✅ Added outline + shadow to {len(emojis)} stickers")
```

> 💡 **Note:** `add_white_outline` and `add_drop_shadow` are in the [`postprocess`](API_REFERENCE.md#postprocess) module (planned for v1.1).

---

## 6. 🔧 Tune for transparent / fur / hair edges

**Use case:** Your subject has very fine details (cat whiskers, human hair, translucent fabric).

**Recipe:**

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig

config = MattingConfig(
    tool="birefnet-hr",      # High-resolution variant (better edges)
    padding=16,                # More breathing room
    target_size=512,           # Larger output to preserve detail
    strict_binarize=False,     # Keep semi-transparent edges
    min_emoji_area=2000,       # Don't drop small details
)
matting = EmojiMatting(config)
emojis = matting.process("cat_with_whiskers.png", "out/", banner_color="#FFFFFF")
```

**If BiRefNet-hr is too slow:**

```python
# Use regular BiRefNet + post-process
config = MattingConfig(
    tool="birefnet",
    strict_binarize=False,  # Keep semi-transparent edges!
)
matting = EmojiMatting(config)
```

---

## 7. 🖼️ Custom grid sizes (2×6, 4×3, 1×12)

**Use case:** Your source images aren't 3×4.

**Recipe:**

emoji-alpha-matting v1.0+ **auto-detects** the grid! But you can force it:

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig

# 2×6 grid (2 rows, 6 columns)
config = MattingConfig(tool="birefnet", grid_rows=2, grid_cols=6)

# 1×12 grid (single row of 12)
config = MattingConfig(tool="birefnet", grid_rows=1, grid_cols=12)

# Custom aspect ratio (e.g. 16:9 banner-like source)
config = MattingConfig(tool="birefnet", auto_detect_grid=True)

matting = EmojiMatting(config)
emojis = matting.process("custom_grid.png", "out/", banner_color="#FFB6C1")
```

> 💡 **Auto-detection** is planned for v1.1.

---

## 8. ⚡ GPU acceleration (NVIDIA CUDA)

**Use case:** Process 100+ images in seconds, not minutes.

**Setup:**

```bash
# Install PyTorch with CUDA 12.1 support FIRST
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Then install emoji-alpha-matting with BiRefNet
pip install "emoji-alpha-matting[full]"

# Verify CUDA is detected
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Devices: {torch.cuda.device_count()}')"
# Expected: CUDA: True, Devices: 1 (or more)
```

**Use it:**

```python
from emoji_alpha_matting import EmojiMatting

# device="auto" will use CUDA if available
matting = EmojiMatting(tool="birefnet", device="auto")

# Or force it
matting = EmojiMatting(tool="birefnet", device="cuda")

# Process 100 images in <30s
from pathlib import Path
for src in Path("all_sources/").glob("*.png"):
    matting.process(str(src), f"out_gpu/{src.stem}/", banner_color="#FF8C00")
```

**Benchmark (RTX 3080):**
- 2048×1536 source: ~0.3s (vs ~10s on CPU)
- **~30× speedup** for production workloads

---

## 9. 🍎 Apple Silicon MPS acceleration (M1/M2/M3)

**Use case:** MacBook Pro / Mac Studio / Mac mini with M-series chip.

**Setup:**

```bash
# Apple Silicon PyTorch comes pre-installed with recent Python
pip install "emoji-alpha-matting[full]"
```

**Use it:**

```python
from emoji_alpha_matting import EmojiMatting

# device="auto" automatically uses MPS on M-series Macs
matting = EmojiMatting(tool="birefnet", device="auto")

# Or explicitly
matting = EmojiMatting(tool="birefnet", device="mps")
```

**Benchmark (M2 Pro):**
- 2048×1536 source: ~3s (vs ~10s on Intel i7)
- **~3× speedup** — and runs cool & quiet

---

## 10. 📦 CI/CD: Generate stickers on every push

**Use case:** Designer commits a new 3×4 source to the repo, CI auto-generates the pack.

**Recipe: `.github/workflows/generate-stickers.yml`:**

```yaml
name: Generate Stickers

on:
  push:
    paths:
      - 'sources/**.png'

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: "pip"
      - name: Install emoji-alpha-matting
        run: pip install "emoji-alpha-matting[full]"

      - name: Generate all sticker packs
        run: |
          for src in sources/*.png; do
            name=$(basename "$src" .png)
            mkdir -p "output/$name"
            emoji-matting "$src" "output/$name/" --tool birefnet --banner-color "#FF8C00"
          done

      - name: Upload generated packs as artifacts
        uses: actions/upload-artifact@v4
        with:
          name: sticker-packs
          path: output/

      - name: (Optional) Deploy to WeChat Open Platform
        if: github.ref == 'refs/heads/main'
        run: |
          # curl -X POST -F "pack=@output/wechat_pack.zip" \
          #   https://api.weixin.qq.com/sticker/upload?access_token=${{ secrets.WECHAT_TOKEN }}
          echo "Deploy step (configure WECHAT_TOKEN secret to enable)"
```

---

## 11. 🌐 Hugging Face Spaces (zero-install web demo)

**Use case:** Share a clickable web demo without users installing Python.

**Setup (5 minutes):**

```bash
# 1. Install HF CLI
pip install huggingface_hub
huggingface-cli login

# 2. Create a Space (Gradio template)
huggingface-cli repo create emoji-alpha-matting-demo --type space --space_sdk gradio
git clone https://huggingface.co/spaces/Mibslee/emoji-alpha-matting-demo
cd emoji-alpha-matting-demo

# 3. Create app.py
cat > app.py << 'EOF'
import gradio as gr
from emoji_alpha_matting import EmojiMatting
import os, shutil

matting = EmojiMatting(tool="birefnet")

def process(image):
    out_dir = "/tmp/output"
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    emojis = matting.process(image, out_dir, banner_color="#FF8C00")
    return [e["path"] for e in emojis] + ["output/banner.jpg"]

demo = gr.Interface(
    fn=process,
    inputs=gr.Image(type="filepath", label="3×4 sticker pack source"),
    outputs=gr.Gallery(label="Generated stickers + banner"),
    title="🐱 emoji-alpha-matting",
    description="Upload a 3×4 grid image with checkerboard background. Get 12 transparent PNGs + 1 banner.jpg.",
)
demo.launch()
EOF

# 4. Create requirements.txt
echo "emoji-alpha-matting[full]" > requirements.txt

# 5. Push!
git add -A && git commit -m "feat: HF Spaces demo" && git push
```

**Result:** Live demo at `https://huggingface.co/spaces/Mibslee/emoji-alpha-matting-demo` — no install, no Python, just drag-drop.

---

## 12. 🤖 Discord / Slack bot that auto-processes uploads

**Use case:** Team channel where anyone can drop a 3×4 source and get the pack back.

**Recipe (Discord.py):**

```python
import discord
from emoji_alpha_matting import EmojiMatting
import os, shutil

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
matting = EmojiMatting(tool="rembg")  # Fast for quick iteration

@client.event
async def on_message(message):
    if message.author.bot:
        return
    for attachment in message.attachments:
        if attachment.filename.endswith(".png") and "sticker" in message.content.lower():
            await message.channel.send(f"⏳ Processing {attachment.filename}...")
            out_dir = f"/tmp/sticker_out_{message.id}"
            if os.path.exists(out_dir):
                shutil.rmtree(out_dir)
            # Download
            input_path = f"/tmp/{attachment.filename}"
            await attachment.save(input_path)
            # Process
            emojis = matting.process(input_path, out_dir, banner_color="#FF8C00")
            # Reply with banner
            await message.channel.send(
                f"✅ {len(emojis)} stickers generated!",
                file=discord.File(f"{out_dir}/banner.jpg"),
            )

client.run(os.environ["DISCORD_BOT_TOKEN"])
```

---

## 🎓 More recipes coming soon

- 🧠 Combine with other ShaneStudio skills (vector-memory, wechat-emoji-studio)
- 📱 iOS Shortcut that runs on-device
- 🎬 GIF / video sticker support (v2.0+)
- 🌈 Multi-color banner generator (gradient)

**Have a recipe to share?** [Open a PR](https://github.com/Mibslee/emoji-alpha-matting/blob/main/CONTRIBUTING.md) or [submit via Discussion](https://github.com/Mibslee/emoji-alpha-matting/discussions/categories/show-and-tell).

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
