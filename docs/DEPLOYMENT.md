# 🚀 Deployment Guide

> Five battle-tested ways to deploy `emoji-alpha-matting` to production.

> 💡 Just want to use it locally? See [GETTING_STARTED.md](GETTING_STARTED.md). Looking for code recipes? See [COOKBOOK.md](COOKBOOK.md).

---

## 📑 Table of Contents

1. [PyPI (Public release)](#-1-pypi-public-release)
2. [Docker (Self-hosted / CI)](#-2-docker-self-hosted--ci)
3. [Hugging Face Spaces (Zero-install web demo)](#-3-hugging-face-spaces-zero-install-web-demo)
4. [Modal (Serverless GPU)](#-4-modal-serverless-gpu)
5. [Private PyPI server (Enterprise)](#-5-private-pypi-server-enterprise)
6. [Production checklist](#-production-checklist)

---

## 📦 1. PyPI (Public release)

**Best for:** Open-source distribution, public APIs, npm-style `pip install`.

### One-time setup

1. Create accounts:
   - PyPI: https://pypi.org/account/register/
   - TestPyPI: https://test.pypi.org/account/register/

2. Get API tokens (recommended: project-scoped)
   - PyPI: https://pypi.org/manage/account/token/
   - Scope: "Project: emoji-alpha-matting" (after first upload)

3. Add to GitHub repo secrets:
   - `PYPI_API_TOKEN` — Production token
   - `TEST_PYPI_API_TOKEN` — Test environment

### Automated release via GitHub Actions

`.github/workflows/release.yml`:

```yaml
name: Publish to PyPI

on:
  push:
    tags:
      - 'v*.*.*'  # e.g. v1.0.0, v1.2.3

jobs:
  publish:
    runs-on: ubuntu-latest
    permissions:
      id-token: write  # for trusted publishing (OIDC)
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Build distributions
        run: |
          python -m pip install build
          python -m build
      - name: Publish to TestPyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          repository-url: https://test.pypi.org/legacy/
          password: ${{ secrets.TEST_PYPI_API_TOKEN }}
      - name: Publish to PyPI
        if: startsWith(github.ref, 'refs/tags/v')
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          password: ${{ secrets.PYPI_API_TOKEN }}
```

### Manual release

```bash
# 1. Bump version in pyproject.toml
# 2. Commit + tag
git add pyproject.toml
git commit -m "chore: bump to 1.0.1"
git tag v1.0.1
git push --tags

# 3. Build + upload
python -m pip install --upgrade build twine
python -m build
twine upload dist/*
# Username: __token__
# Password: <your PyPI token>
```

### Install (end user)

```bash
# From PyPI
pip install "emoji-alpha-matting[full]"

# From TestPyPI (beta versions)
pip install --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    "emoji-alpha-matting==1.0.1rc1"
```

---

## 🐳 2. Docker (Self-hosted / CI)

**Best for:** Reproducible builds, GPU servers, on-premise deployment.

### Basic image (~1.5 GB)

`Dockerfile`:

```dockerfile
FROM python:3.12-slim

# Install system deps (libgl for OpenCV, libgomp for BiRefNet)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install package
RUN pip install --no-cache-dir "emoji-alpha-matting[full]"

# Set up non-root user
RUN useradd -m -u 1000 matting
USER matting
WORKDIR /home/matting

ENTRYPOINT ["emoji-matting"]
CMD ["--help"]
```

Build + run:

```bash
# Build
docker build -t emoji-matting:1.0.0 .

# Run on a single image
docker run --rm -v $(pwd)/data:/data emoji-matting:1.0.0 \
    /data/pack.png /data/out/ --tool birefnet

# Run as a server (FastAPI wrapper — see Cookbook #12)
docker run --rm -p 8000:8000 emoji-matting:1.0.0
```

### GPU image (NVIDIA)

`Dockerfile.gpu`:

```dockerfile
FROM nvidia/cuda:12.3.1-runtime-ubuntu22.04

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3.12 python3-pip \
        libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "emoji-alpha-matting[full]"

ENTRYPOINT ["emoji-matting"]
```

Build + run with GPU:

```bash
docker build -f Dockerfile.gpu -t emoji-matting:gpu .

# Requires nvidia-container-toolkit
docker run --rm --gpus all -v $(pwd)/data:/data emoji-matting:gpu \
    /data/pack.png /data/out/ --device cuda
```

### Multi-arch build (linux/amd64 + linux/arm64)

```bash
docker buildx create --use
docker buildx build \
    --platform linux/amd64,linux/arm64 \
    -t Mibslee/emoji-alpha-matting:1.0.0 \
    --push .
```

### Push to Docker Hub / GitHub Container Registry

```bash
# Login
docker login

# Tag
docker tag emoji-matting:1.0.0 Mibslee/emoji-alpha-matting:1.0.0

# Push
docker push Mibslee/emoji-alpha-matting:1.0.0
```

---

## 🤗 3. Hugging Face Spaces (Zero-install web demo)

**Best for:** Sharing a clickable demo, collecting feedback, SEO.

**Time to deploy: ~5 minutes.**

### Step-by-step

1. **Create a Space:**
   - Go to https://huggingface.co/new-space
   - Name: `emoji-alpha-matting-demo`
   - SDK: **Gradio**
   - Visibility: **Public** (or Private)
   - Hardware: **CPU basic** is enough for v1 (BiRefNet is fast on CPU)

2. **Add `app.py`:**

```python
import gradio as gr
from emoji_alpha_matting import EmojiMatting
import os, shutil, time

matting = EmojiMatting(tool="birefnet")

def process(image, tool_choice, banner_color, padding):
    out_dir = f"/tmp/output_{int(time.time())}"
    os.makedirs(out_dir, exist_ok=True)
    emojis = matting.process(
        image, out_dir,
        banner_color=banner_color if banner_color != "none" else None,
    )
    return [e["path"] for e in emojis] + [f"{out_dir}/banner.jpg"]

demo = gr.Interface(
    fn=process,
    inputs=[
        gr.Image(type="filepath", label="3×4 sticker pack source (PNG with checkerboard BG)"),
        gr.Radio(["birefnet", "rembg"], value="birefnet", label="Backend"),
        gr.Radio(["#FF8C00", "#FFB6C1", "#FFFFFF", "none"], value="#FF8C00", label="Banner color"),
        gr.Slider(0, 24, value=8, step=1, label="Padding (px)"),
    ],
    outputs=gr.Gallery(label="Generated stickers + banner (banner last)", columns=4),
    title="🐱 emoji-alpha-matting",
    description=(
        "Upload a 3×4 grid image with checkerboard background. "
        "Get 12 transparent PNGs + 1 banner.jpg, ready for WeChat Sticker Open Platform."
    ),
    examples=[["examples/cat_pack.png", "birefnet", "#FF8C00", 8]],
)

demo.queue().launch(server_name="0.0.0.0", server_port=7860)
```

3. **Add `requirements.txt`:**

```
emoji-alpha-matting[full]
```

4. **Add an example image** at `examples/cat_pack.png` (commit a small <500KB example).

5. **Readme header** in `README.md` (top of file):

```markdown
---
title: emoji-alpha-matting
emoji: 🎨
colorFrom: blue
colorTo: red
sdk: gradio
sdk_version: 4.19.0
app_file: app.py
pinned: false
license: mit
---
```

6. **Wait ~3 minutes** for Space to build. Visit `https://huggingface.co/spaces/Mibslee/emoji-alpha-matting-demo`.

### Embed in your README

```markdown
[![Live Demo](https://img.shields.io/badge/🤗-Open%20in%20Spaces-blue)](https://huggingface.co/spaces/Mibslee/emoji-alpha-matting-demo)
```

---

## ☁️ 4. Modal (Serverless GPU)

**Best for:** Bursty workloads (e.g. 100 stickers at 3am), pay-per-second GPU.

Modal is **the best modern option for variable-load production**.

### Setup

```bash
pip install modal
modal setup  # auth
```

### `modal_app.py`

```python
import modal
from pathlib import Path

stub = modal.Stub("emoji-alpha-matting")

image = (
    modal.Image.debian_slim()
    .pip_install("emoji-alpha-matting[full]", "fastapi[standard]")
    .run_commands("mkdir -p /data")
)

@stub.function(
    image=image,
    gpu="T4",                    # $0.000164/sec on Modal
    timeout=300,
    memory=2048,
)
@modal.web_endpoint(method="POST", docs=True)
def process(
    file: bytes = modal.File(),
    tool: str = "birefnet",
    banner_color: str = "#FF8C00",
):
    from emoji_alpha_matting import EmojiMatting
    from io import BytesIO
    from PIL import Image
    import tempfile, zipfile, os

    matting = EmojiMatting(tool=tool)
    with tempfile.TemporaryDirectory() as tmp:
        input_path = f"{tmp}/input.png"
        Path(input_path).write_bytes(file)
        out_dir = f"{tmp}/out"
        emojis = matting.process(
            input_path, out_dir,
            banner_color=banner_color if banner_color != "none" else None,
        )
        # Zip everything
        zip_path = f"{tmp}/stickers.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            for e in emojis:
                zf.write(e["path"], e["name"])
            if os.path.exists(f"{out_dir}/banner.jpg"):
                zf.write(f"{out_dir}/banner.jpg", "banner.jpg")
        return Path(zip_path).read_bytes()
```

### Deploy

```bash
modal deploy modal_app.py
# → https://Mibslee--emoji-alpha-matting-process.modal.run
```

### Use

```bash
curl -X POST \
    -F "file=@pack.png" \
    -F "tool=birefnet" \
    -F "banner_color=#FF8C00" \
    https://Mibslee--emoji-alpha-matting-process.modal.run \
    -o stickers.zip
```

**Cost:** T4 GPU is **$0.000164/second**. A typical 2048×1536 matting takes ~0.5s on T4 = **$0.00008 per image**. For 10,000 images/month = **$0.80/month**.

---

## 🏢 5. Private PyPI server (Enterprise)

**Best for:** Closed-source forks, internal teams, paid customers.

### Option A: AWS CodeArtifact

```bash
# 1. Create domain + repository
aws codeartifact create-domain --domain emoji-matting
aws codeartifact create-repository --domain emoji-matting --repository pypi

# 2. Get pip endpoint + auth token
ENDPOINT=$(aws codeartifact get-repository-endpoint \
    --domain emoji-matting --repository pypi --format pypi \
    --query repositoryEndpoint --output text)
TOKEN=$(aws codeartifact get-authorization-token \
    --domain emoji-matting --query authorizationToken --output text)

# 3. Upload
pip install twine
twine upload \
    --repository-url "$ENDPOINT" \
    --username aws \
    --password "$TOKEN" \
    dist/*

# 4. Configure pip for clients
# ~/.pip/pip.conf:
[global]
index-url = https://emoji-matting-<account>.d.codeartifact.us-east-1.amazonaws.com/pypi/simple/
```

### Option B: GitHub Packages

`pyproject.toml` already configured for this if you add:

```toml
[project]
name = "emoji-alpha-matting"
# ... existing config ...
```

Workflow:

```yaml
# .github/workflows/release-internal.yml
- name: Build
  run: python -m build
- name: Publish to GitHub Packages
  uses: pypa/gh-action-pypi-publish@release/v1
  with:
    packages_dir: dist/
    repository_url: https://pypi.pkg.github.com/Mibslee
    username: __token__
    password: ${{ secrets.GITHUB_TOKEN }}
```

### Option C: Self-hosted devpi

```bash
docker run -d -p 3141:3141 \
    -v /var/lib/devpi:/data \
    --name devpi \
    ghcr.io/simphonyio/devpi:latest

# Upload
devpi use https://localhost:3141/root/pypi
devpi login root --password=
devpi upload --from-dir dist/
```

---

## ✅ Production checklist

Before deploying to production, verify:

### Code
- [ ] `pytest tests/ -v` passes (5/5)
- [ ] `python -m build` produces valid `sdist` + `wheel`
- [ ] `twine check dist/*` reports no errors
- [ ] No `print()` statements left in production code
- [ ] All public APIs have docstrings

### Security
- [ ] No secrets in code (use env vars or secret manager)
- [ ] `pip-audit` clean (no known CVEs in deps)
- [ ] Dependencies pinned (`pip freeze > requirements.txt`)
- [ ] Model SHA256 hashes verified (BiRefNet: see `docs/SECURITY.md`)

### Performance
- [ ] Benchmark on target hardware (see [README.md](../README.md#-benchmarks))
- [ ] Memory profile: < 2GB for 2048×1536 source
- [ ] Cold start time: < 30s (model download + load)

### Observability
- [ ] Structured logging (`logging.getLogger(__name__)`)
- [ ] Metrics: process time, success rate, error types
- [ ] Health check endpoint (`GET /health`)
- [ ] Graceful shutdown on SIGTERM

### Documentation
- [ ] README.md has install + 1-line usage
- [ ] CHANGELOG.md updated
- [ ] docs/DEPLOYMENT.md (this file) reviewed
- [ ] docs/API_REFERENCE.md up-to-date

### User experience
- [ ] Progress indicator for long operations
- [ ] Clear error messages (not stack traces)
- [ ] Example images / demo links
- [ ] FAQ for common issues

---

## 🆘 Need help?

- 🐛 [Open an issue](https://github.com/Mibslee/emoji-alpha-matting/issues)
- 💬 [Start a discussion](https://github.com/Mibslee/emoji-alpha-matting/discussions)
- 📧 Email: [shanestudio_ai@163.com](mailto:shanestudio_ai@163.com)

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
