# ❓ FAQ — Frequently Asked Questions

> Quick answers to the most common questions. If your question isn't here, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for detailed error solutions, or [open an issue](https://github.com/Mibslee/emoji-alpha-matting/issues).

---

## 📑 Categories

- [General](#-general)
- [Performance & Speed](#-performance--speed)
- [Output Quality](#-output-quality)
- [Platform-specific (WeChat/Xiaohongshu/etc.)](#-platform-specific)
- [Deployment](#-deployment)
- [Customization](#-customization)

---

## 🌐 General

### Q: Is `emoji-alpha-matting` free? Can I use it commercially?

**A: Yes to both.** It's MIT-licensed, and includes BiRefNet (also MIT) and rembg (also MIT). You can:
- ✅ Use commercially
- ✅ Modify the source
- ✅ Distribute
- ✅ Sublicense
- ✅ Use in proprietary software

You cannot:
- ❌ Hold the author liable (standard MIT disclaimer)

See [LICENSE](../LICENSE) for full terms.

### Q: How is this different from `rembg`?

**A:** `rembg` is a **library** that returns a raw alpha mask. `emoji-alpha-matting` is a **complete pipeline** that:
- Auto-detects 3×4 sticker grids
- Returns 12 individually-cropped PNGs (240×240 each, padding-aware)
- Synthesizes the 750×400 WeChat banner
- Binarizes alpha (no feathering)
- Has strict mode for production quality

You can use `rembg` as a backend (`tool="rembg"`) if you want a lighter install.

### Q: Does it work on Windows / Linux / macOS?

**A: Yes to all three.** Tested on:
- macOS 12+ (M1/M2/M3 native)
- Ubuntu 20.04+ (x86_64, ARM64)
- Windows 10/11 (x86_64)

See [GETTING_STARTED.md](GETTING_STARTED.md) for platform-specific install.

### Q: Can I process videos / GIFs?

**A: Not directly** (planned for v2.0). For now:
- Extract frames with ffmpeg
- Process each frame
- Recombine with ffmpeg

```bash
# Extract frames
ffmpeg -i input.gif frame_%04d.png

# Process each
for f in frame_*.png; do
    emoji-matting "$f" "out_${f%.png}/"
done

# Recombine
ffmpeg -i out_frame_%04d/emoji_01_play.png -r 30 output.gif
```

---

## ⚡ Performance & Speed

### Q: How long does one sticker pack take?

**A:** Depends on backend and hardware:

| Backend | M2 CPU | M2 Pro | NVIDIA T4 | NVIDIA A100 |
|---|---|---|---|---|
| BiRefNet | ~18s | ~12s | ~0.3s | ~0.1s |
| rembg | ~3s | ~2s | ~0.1s | ~0.05s |

First BiRefNet run: +30-60s for model download (754MB).

### Q: Can I use it on a low-end laptop?

**A: Yes, with caveats:**
- Use `tool="rembg"` (3s vs 18s)
- Resize source first: `cat 4k.png | convert - -resize 1024x768 source.png` (or use Pillow)
- Close Chrome / Slack to free RAM
- Expect 30-60s per pack on Intel i5

### Q: How can I batch-process 1000 packs?

**A: 3 options:**

1. **Parallel CPU** (simplest):
   ```python
   from concurrent.futures import ProcessPoolExecutor
   from emoji_alpha_matting import EmojiMatting
   def process(src): return EmojiMatting(tool='rembg').process(src, f'out/{src.stem}/')
   with ProcessPoolExecutor(max_workers=8) as ex:
       list(ex.map(process, Path('sources/').glob('*.png')))
   ```

2. **GPU (much faster):** Use a Modal/Replicate endpoint — see [DEPLOYMENT.md](DEPLOYMENT.md)

3. **Serverless:** [DEPLOYMENT.md §4](DEPLOYMENT.md#-4-modal-serverless-gpu) — pay per second

---

## 🎨 Output Quality

### Q: My output has white halos around the cat. How do I fix?

**A: 3 options, easiest to most aggressive:**

1. Use a different backend:
   ```bash
   emoji-matting pack.png out/ --tool birefnet  # most anti-halo
   ```

2. Add a white outline (turns halo into outline):
   ```python
   from emoji_alpha_matting import add_white_outline
   cat = add_white_outline(cat, outline_width=2)
   ```

3. Use 2-bit alpha quantize:
   ```python
   from emoji_alpha_matting import quantize_alpha
   cat = quantize_alpha(cat, levels=2)
   ```

### Q: My cat is missing parts (white holes inside the body)

**A: This is the "checkerboard hole" problem.** The checkerboard background bleeds through where the cat is white.

**Fix:** Use BiRefNet (better at distinguishing subject from BG) and add an outline:
```bash
emoji-matting pack.png out/ --tool birefnet --padding 12
```
```python
cat = add_white_outline(cat, outline_width=2)
```

### Q: The output looks "cartoon-y" / over-saturated. Can I get natural colors?

**A:** emoji-alpha-matting preserves original RGB. If it looks off:
- Check the source PNG color space (sRGB vs Display P3)
- Try `cat = Image.open('pack.png').convert('RGB')` before processing

### Q: My cat is cropped too tight / too much padding

**A: Adjust `padding`:**
```bash
emoji-matting pack.png out/ --padding 2   # tight crop
emoji-matting pack.png out/ --padding 16  # generous padding
```
Typical WeChat: `padding=8`. Typical Xiaohongshu: `padding=12`.

### Q: Some stickers have visible "borders" or "feathering" on dark backgrounds

**A:** This is the "halo" issue. Use the strict-binarize-by-default setting (it's the default) AND add a white outline:
```python
cat = add_white_outline(cat, outline_width=4)  # makes halo into outline
```

---

## 📱 Platform-specific

### Q: WeChat rejected my submission for "image too large" or "wrong dimensions"

**A: WeChat official specs:**
- 表情主图 (main): 240×240 PNG, < 100KB
- 表情封面 (cover): 240×240 PNG, < 50KB
- 横幅 (banner): 750×400 JPG, < 80KB
- Chat icon: 50×50 PNG
- App store icon: 16×16 PNG

**Fix:** Use:
```bash
emoji-matting pack.png out/ --target-size 240 --padding 8
```

### Q: Xiaohongshu wants 1:1 stickers but I have 3:4

**A: Resize with Pillow first:**
```python
from PIL import Image
src = Image.open("pack.png")
# Crop to 1:1 ratio (center crop)
w, h = src.size
size = min(w, h)
src_1_1 = src.crop(((w-size)//2, (h-size)//2, (w+size)//2, (h+size)//2))
src_1_1.save("pack_1_1.png")
emoji-matting pack_1_1.png out/
```

### Q: Telegram wants 512×512 WebP

**A: Convert after generation:**
```bash
emoji-matting pack.png out/
# Then convert to WebP at 512×512
for f in out/emoji_*.png; do
    cwebp -q 90 -resize 512 512 "$f" -o "${f%.png}.webp"
done
```

### Q: I need different sizes for different platforms

**A: Generate multiple times with different `--target-size`:**
```bash
for size in 240 300 512; do
    emoji-matting pack.png "out_${size}/" --target-size $size
done
```

---

## 🚀 Deployment

### Q: How do I deploy this as a web API?

**A: 3 quick options:**

1. **FastAPI** (10 lines) — see [COOKBOOK §12](COOKBOOK.md#-discord--slack-bot-that-auto-processes-uploads)
2. **Gradio** (zero-code) — see [DEPLOYMENT §3](DEPLOYMENT.md#-3-hugging-face-spaces-zero-install-web-demo)
3. **Modal** (serverless GPU) — see [DEPLOYMENT §4](DEPLOYMENT.md#-4-modal-serverless-gpu)

### Q: How much does it cost on Modal.com?

**A:** T4 GPU is $0.000164/sec. A typical 2048×1536 matting takes ~0.5s on T4 = **$0.00008 per image**. For 10,000 images/month = **$0.80/month**.

### Q: Can I run it on Apple Silicon (M1/M2/M3)?

**A: Yes**, automatically. Use `device="auto"`:
```python
matting = EmojiMatting(tool="birefnet", device="auto")
```
M2 Pro benchmarks: ~3s on MPS (vs ~10s on Intel i7). See [GETTING_STARTED §3.2](GETTING_STARTED.md#-apple-silicon-m1m2m3).

---

## 🛠 Customization

### Q: I want a different color banner

**A: Three ways:**
```bash
# CLI
emoji-matting pack.png out/ --banner-color "#FFB6C1"   # pink

# Python - hex
matting.process(source, output_dir, banner_color="#FFB6C1")

# Python - RGB tuple
matting.process(source, output_dir, banner_color=(255, 182, 193))
```

### Q: I want no banner at all

**A:**
```bash
# CLI
emoji-matting pack.png out/ --banner-color none

# Python
matting.process(source, output_dir, banner=False)
```

### Q: I want a different number of stickers (not 12)

**A: Currently fixed at 12** (3×4 grid). For custom grids:
- v1.1 (Q3 2026) will add `--grid-rows 2 --grid-cols 6` flag
- For now, crop your source to 3×4 first

### Q: I want to use this in a different language (e.g. for a WeChat mini-program)

**A: Three options:**

1. **CLI subprocess** — most reliable
   ```python
   import subprocess
   subprocess.run(["emoji-matting", "input.png", "output/"])
   ```

2. **Python import** — fastest (avoids subprocess overhead)
   ```python
   from emoji_alpha_matting import EmojiMatting
   ```

3. **HTTP API** — best for cross-language
   - Deploy via Modal (see [DEPLOYMENT §4](DEPLOYMENT.md))
   - Or use the HuggingFace Spaces demo

### Q: Can I add my own AI model as a backend?

**A: Yes, but requires code changes.** See [CONTRIBUTING_DEV.md](CONTRIBUTING_DEV.md) for the backend interface.

Roughly:
1. Implement `get_alpha_<your_model>(image)` in `src/emoji_alpha_matting/backends.py`
2. Add a case in `get_alpha()` dispatcher
3. Add CLI option
4. Submit a PR

### Q: How do I get sticker art that's "ready to go"?

**A:** Source recommendations:
- **Original art:** Commission an artist, give them the [3×4 template](docs/algorithm.md#step-1-source-image)
- **Sticker packs:** Many free packs on Emoji play / Telegram Stickers
- **Your own:** Use Procreate / Photoshop, export 2048×1536 PNG

The source should be:
- 3 rows × 4 columns
- Checkerboard background (or any solid light gray ~#F0F0F0)
- Each subject centered in its cell with ~20% margin

---

## 💬 Still have questions?

- 🐛 [Open an issue](https://github.com/Mibslee/emoji-alpha-matting/issues)
- 💬 [Start a discussion](https://github.com/Mibslee/emoji-alpha-matting/discussions)
- 📧 Email: [shanestudio_ai@163.com](mailto:shanestudio_ai@163.com)

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
