# 🔧 Troubleshooting

> Common errors and their solutions. If your problem isn't here, please [open an issue](https://github.com/Mibslee/emoji-alpha-matting/issues/new?template=bug_report.md).

## 📑 Table of Contents

- [Installation Issues](#-installation-issues)
- [Model Download Issues](#-model-download-issues)
- [Runtime Errors](#-runtime-errors)
- [Quality Issues](#-quality-issues)
- [Performance Issues](#-performance-issues)
- [GPU-Specific Issues](#-gpu-specific-issues)
- [Platform-Specific Issues](#-platform-specific-issues)

---

## 📦 Installation Issues

### ❌ `ERROR: Could not find a version that satisfies the requirement emoji-alpha-matting`

**Cause:** Your Python version is too old.

**Solution:** emoji-alpha-matting requires Python 3.11+.

```bash
python --version
# Should be 3.11.x or higher
```

If your system Python is too old, install a newer one:

```bash
# macOS (via Homebrew)
brew install python@3.12

# Ubuntu
sudo apt install python3.12 python3.12-venv

# Windows
# Download from https://www.python.org/downloads/
```

---

### ❌ `ModuleNotFoundError: No module named 'emoji_alpha_matting'`

**Cause:** The package is installed in a different Python environment than the one you're using.

**Solution:** Make sure your virtual environment is activated:

```bash
# Check which Python you're using
which python
which pip

# If using venv:
source .venv/bin/activate
python -m pip install "emoji-alpha-matting[full]"
```

Or use `python -m pip` instead of `pip` directly to ensure installation matches your interpreter:

```bash
python -m pip install "emoji-alpha-matting[full]"
```

---

### ❌ `ERROR: Failed building wheel for ...` (e.g., for `tokenizers`, `torch`)

**Cause:** Missing build tools or incompatible system libraries.

**Solution:**

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install build-essential python3-dev

# macOS
xcode-select --install

# Windows
# Install Visual Studio Build Tools from:
# https://visualstudio.microsoft.com/visual-cpp-build-tools/
```

---

### ❌ `[SSL: CERTIFICATE_VERIFY_FAILED]` on macOS

**Cause:** macOS Python doesn't have proper SSL certificates installed.

**Solution:**

```bash
# For Homebrew Python
brew install ca-certificates
# Or:
/Applications/Python\ 3.12/Install\ Certificates.command
```

---

## 📥 Model Download Issues

### ❌ BiRefNet download hangs or times out

**Cause:** HuggingFace may be rate-limiting or blocked in your region.

**Solutions:**

1. **Wait and retry** — HuggingFace rate limits reset after ~1 hour.

2. **Use a mirror** (China users):
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   emoji-matting pack.png output/ --tool birefnet
   ```

3. **Manual download**:
   ```bash
   # Download the model manually
   git lfs install
   git clone https://huggingface.co/ZhengPeng7/BiRefNet
   # Set the environment variable to use the local copy
   export BIREFNET_MODEL_PATH=/path/to/BiRefNet
   ```

4. **Use rembg instead** (smaller, no HuggingFace dependency):
   ```bash
   emoji-matting pack.png output/ --tool rembg
   ```

---

### ❌ `huggingface_hub.errors.LocalEntryNotFoundError`

**Cause:** The BiRefNet model is corrupted or partially downloaded.

**Solution:**

```bash
# Clear the HuggingFace cache
rm -rf ~/.cache/huggingface/
# macOS
rm -rf ~/Library/Caches/huggingface/

# Re-run — model will be re-downloaded
emoji-matting pack.png output/ --tool birefnet
```

---

## 🚨 Runtime Errors

### ❌ `FileNotFoundError: [Errno 2] No such file or directory: 'pack.png'`

**Cause:** Wrong path to source image.

**Solution:** Use absolute paths or check your working directory:

```bash
# Check current directory
pwd

# Use absolute path
emoji-matting /Users/you/stickers/pack.png /Users/you/stickers/output/

# Or relative path from current directory
ls pack.png  # verify file exists
emoji-matting ./pack.png ./output/
```

---

### ❌ `ValueError: Found N input samples... but the model expects...`

**Cause:** Image has an unusual format (e.g., grayscale, RGBA with alpha, CMYK).

**Solution:** Convert the image to RGB PNG first:

```python
from PIL import Image

img = Image.open("input.png")
if img.mode != "RGB":
    img = img.convert("RGB")
    img.save("input_rgb.png")
```

Or via CLI:

```bash
# macOS
sips -s format png input.tiff --out input_rgb.png

# ImageMagick
convert input.tiff -colorspace RGB input_rgb.png
```

---

### ❌ `RuntimeError: CUDA out of memory`

**Cause:** Your GPU doesn't have enough VRAM for the model + image.

**Solutions:**

1. **Use CPU instead:**
   ```bash
   emoji-matting pack.png output/ --tool birefnet --device cpu
   ```

2. **Resize the source image first:**
   ```python
   from PIL import Image
   img = Image.open("huge_pack.png")
   img.thumbnail((1024, 1024), Image.LANCZOS)
   img.save("smaller_pack.png")
   ```

3. **Use a smaller backend:**
   ```bash
   # rembg uses ~168MB vs BiRefNet's 754MB
   emoji-matting pack.png output/ --tool rembg
   ```

---

### ❌ `OSError: [Errno 28] No space left on device`

**Cause:** Insufficient disk space for model + outputs.

**Solution:** Free up space or specify a different output directory on a larger disk:

```bash
# Check disk space
df -h

# Output to a different disk
emoji-matting pack.png /Volumes/External/output/ --tool birefnet
```

---

## 🎨 Quality Issues

### ❌ Output emojis have checkerboard patterns still visible (background not fully removed)

**Cause:** The checkerboard pattern is too subtle for the model to distinguish from foreground highlights.

**Solutions:**

1. **Try a stronger backend:**
   ```bash
   emoji-matting pack.png output/ --tool birefnet-hr  # highest quality
   ```

2. **Increase padding to avoid edge artifacts:**
   ```bash
   emoji-matting pack.png output/ --padding 16
   ```

3. **Disable strict binarization if your foreground has semi-transparent edges:**
   ```bash
   emoji-matting pack.png output/ --no-strict-binarize
   ```

---

### ❌ Output emojis are too small / too much padding

**Cause:** `padding` is too large for your source image.

**Solution:** Reduce padding:

```bash
# Default is 8, try smaller
emoji-matting pack.png output/ --padding 4
# Or zero padding
emoji-matting pack.png output/ --padding 0
```

---

### ❌ Some emojis are missing from the output

**Cause:** The emoji is too small (< `min_emoji_area` pixels) or merges with another emoji.

**Solutions:**

1. **Lower the min area threshold:**
   ```bash
   emoji-matting pack.png output/ --min-area 1000
   ```

2. **Use 8-connectivity (default is 4):**
   ```python
   from emoji_alpha_matting import EmojiMatting, MattingConfig
   matting = EmojiMatting(MattingConfig(connectivity=2))  # 8-邻接
   ```

3. **Check that your source grid is actually a clean grid** — emojis touching the edge of the source image may be missed.

---

### ❌ Edges look fuzzy / soft (not crisp)

**Cause:** Strict binarization is disabled, or you're using a low-quality backend.

**Solution:**

```bash
# Make sure strict binarization is on
emoji-matting pack.png output/ --strict-binarize --tool birefnet
```

---

## ⚡ Performance Issues

### ❌ BiRefNet is very slow (>30s per image)

**Cause:** Running on CPU, or using a very large image.

**Solutions:**

1. **Check if GPU is available:**
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **Enable GPU acceleration** — see [GPU Acceleration Guide](GETTING_STARTED.md#-gpu-acceleration).

3. **Use a smaller model:**
   ```bash
   # rembg is ~3x faster than BiRefNet on CPU
   emoji-matting pack.png output/ --tool rembg
   ```

4. **Resize the source:**
   ```python
   from PIL import Image
   img = Image.open("huge.png")
   # BiRefNet works best at 1024-2048
   if max(img.size) > 2048:
       img.thumbnail((2048, 2048), Image.LANCZOS)
       img.save("resized.png")
   ```

---

### ❌ Memory usage is very high (>4 GB)

**Cause:** Processing a large image on CPU.

**Solution:**

```python
# Process in chunks (v1.2+ feature, currently in dev)
# For now, use smaller source images
```

---

## 🖥️ GPU-Specific Issues

### ❌ `torch.cuda.is_available()` returns `False`

**Cause:** PyTorch was installed without CUDA support.

**Solution:**

```bash
# Check current PyTorch CUDA status
python -c "import torch; print(torch.version.cuda)"

# Reinstall PyTorch with CUDA
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

---

### ❌ `NVIDIA driver version is insufficient`

**Solution:**

```bash
# Check driver version
nvidia-smi

# Update NVIDIA drivers: https://www.nvidia.com/drivers
```

---

### ❌ Apple Silicon: `NotImplementedError: ... for MPS backend`

**Cause:** Your macOS or PyTorch version doesn't fully support MPS for the operation.

**Solution:**

```python
# Fall back to CPU
matting = EmojiMatting(tool="birefnet", device="cpu")
```

---

### ❌ `CUDA error: device-side assert triggered`

**Cause:** Mismatched image size / dtype with model expectations.

**Solution:**

```bash
# Verify your image is a normal PNG/JPG
file input.png
# Should say: PNG image data, 1024 x 1024, 8-bit/color RGB

# Try a known-good test image
python -c "
from PIL import Image
img = Image.new('RGB', (512, 512), 'white')
img.save('test.png')
"
emoji-matting test.png out/ --tool birefnet
```

---

## 💻 Platform-Specific Issues

### macOS: `Library not loaded: libc++.1.dylib`

**Cause:** PyTorch binary not compatible with your macOS version.

**Solution:**

```bash
# macOS 12+
brew install python@3.12

# Reinstall with the correct binary
pip uninstall torch torchvision
pip install torch torchvision
```

---

### Windows: `OSError: [WinError 126] The specified module could not be found`

**Cause:** Missing Visual C++ Redistributable.

**Solution:** Install [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) and restart.

---

### Ubuntu: `ImportError: libGL.so.1: cannot open shared object file`

**Cause:** OpenCV is a dependency of some backends and requires libGL.

**Solution:**

```bash
sudo apt install libgl1-mesa-glx libglib2.0-0
```

---

### WSL2: Very slow file I/O

**Cause:** WSL2's virtualized filesystem is slow when accessing /mnt/c.

**Solution:** Keep your source/output on the WSL2 native filesystem:

```bash
# Don't use /mnt/c/
emoji-matting ~/sticker-pack/pack.png ~/sticker-pack/output/  # ✅ Fast
emoji-matting /mnt/c/Users/.../pack.png /mnt/c/.../output/   # ❌ Slow
```

---

## 🆘 Still Stuck?

If none of the above solves your problem:

1. **Search existing issues:** https://github.com/Mibslee/emoji-alpha-matting/issues
2. **Open a new issue:** https://github.com/Mibslee/emoji-alpha-matting/issues/new/choose
3. **Join Discussions:** https://github.com/Mibslee/emoji-alpha-matting/discussions
4. **Email (for private issues):** shanestudio_ai@163.com

When asking for help, please include:
- The full command you ran
- The full error output / traceback
- Your Python version (`python --version`)
- Your OS version
- A minimal example image (if you can share)

---

**Happy matting! 🎨**
