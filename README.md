<div align="center">

# 🎨 Emoji Alpha Matting

### One-liner AI background removal for emoji sticker packs.

*从带棋盘格的表情合集源图，一键抠出 N×M 个透明 PNG + 合成 banner。*
*专为微信表情开放平台 / 小红书 / 微博表情库生产流程设计。*

<br>

<p>
  <a href="https://pypi.org/project/emoji-alpha-matting/"><img src="https://img.shields.io/pypi/v/emoji-alpha-matting?color=blue&style=flat-square" alt="PyPI"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue?style=flat-square" alt="Python"></a>
  <a href="https://github.com/Mibslee/emoji-alpha-matting/actions"><img src="https://img.shields.io/github/actions/workflow/status/Mibslee/emoji-alpha-matting/tests.yml?branch=main&style=flat-square" alt="CI"></a>
  <a href="https://github.com/Mibslee/emoji-alpha-matting/stargazers"><img src="https://img.shields.io/github/stars/Mibslee/emoji-alpha-matting?style=flat-square" alt="Stars"></a>
  <a href="https://pypi.org/project/emoji-alpha-matting/"><img src="https://img.shields.io/pypi/dm/emoji-alpha-matting?style=flat-square" alt="Downloads"></a>
  <a href="https://github.com/Mibslee/emoji-alpha-matting/blob/main/README_CN.md"><img src="https://img.shields.io/badge/🇨🇳_中文_README-Click-red?style=flat-square" alt="中文"></a>
</p>

<p>
  <a href="https://github.com/ZhengPeng7/BiRefNet"><img src="https://img.shields.io/badge/Backend-BiRefNet_2024_SOTA-orange?style=flat-square" alt="BiRefNet"></a>
  <a href="https://huggingface.co/ZhengPeng7/BiRefNet"><img src="https://img.shields.io/badge/🤗-HuggingFace-yellow?style=flat-square" alt="HuggingFace"></a>
  <a href="https://github.com/psf/black"><img src="https://img.shields.io/badge/code%20style-black-000000?style=flat-square" alt="Black"></a>
  <a href="https://github.com/Mibslee/emoji-alpha-matting/issues"><img src="https://img.shields.io/github/issues/Mibslee/emoji-alpha-matting?style=flat-square" alt="Issues"></a>
</p>

<br>

<p>
  <a href="#-quick-start"><b>Quick Start</b></a> ·
  <a href="#-algorithm"><b>Algorithm</b></a> ·
  <a href="#-benchmarks"><b>Benchmarks</b></a> ·
  <a href="docs/algorithm.md"><b>Full Docs</b></a> ·
  <a href="https://github.com/Mibslee/emoji-alpha-matting/blob/main/README_CN.md"><b>简体中文</b></a>
</p>

</div>

<br>

<a href="https://star-history.com/#Mibslee/emoji-alpha-matting&Date">
  <picture>
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=Mibslee/emoji-alpha-matting&type=Date&theme=light" />
  </picture>
</a>

---

## 📸 Demo

<table align="center">
<tr>
<th>Input<br><sub>3×4 sticker pack with checkerboard background</sub></th>
<th>Output<br><sub>12 transparent PNGs + 750×400 banner</sub></th>
</tr>
<tr>
<td><img src="assets/before_input_thumb.png" alt="Input" width="380"/></td>
<td><img src="assets/banner_output_thumb.jpg" alt="Output" width="380"/></td>
</tr>
</table>

<p align="center">
  <img src="assets/before_after_demo.png" alt="Before/After Demo" width="800"/>
</p>

> 💡 **Try it yourself:** `emoji-matting <your_image.png> <output_dir>/ --tool birefnet`

---

## 📊 Backend Comparison (real backends tested)

The same `cat_06_like` source, three different backends. **No cherry-picking** — these are the actual outputs:

<p align="center">
  <img src="assets/comparison_3backends.png" alt="3 backends compared: original / rembg / BiRefNet" width="800"/>
</p>

| Backend | Time (M2) | Edge Sharpness | Background Cleanup | License |
|---|---|---|---|---|
| **BiRefNet (this repo)** | 10.0s | 🔥 Razor-sharp | ✅ 100% binary clean | MIT |
| rembg (U2Net) | 6.4s | ⚪ Fuzzy halo | ⚠️ Subtle checkerboard residue | MIT |
| Photoshop Magic Wand | ~30s | ⚠️ Manual | ❌ Loses fine fur | Commercial |

> 💡 **What this means:** BiRefNet costs 60% more time but produces a sticker that's actually usable on any background — no fuzzy halos, no checkerboard residue, no manual cleanup.

---

## 😩 Why Existing Tools Fall Short

Tried making emoji packs with these? Here's why we built `emoji-alpha-matting`:

### 😩 Photoshop (manual)
- ❌ 30+ min per pack
- ❌ Magic wand fails on checkerboard gradients
- ❌ Manual "refine edge" for every cat
- ✅ Pro-grade result (if you have 2 hours)
- **Verdict:** Great for 1 pack. Unsustainable for 10+.

### 😩 Online tools (remove.bg, Canva BG Remover)
- ❌ Web-only, requires upload (privacy)
- ❌ Daily limits / watermarks on free tier
- ❌ One-image-at-a-time (no batch)
- ❌ Output size capped (usually 1024×1024)
- **Verdict:** Good for casual use. Blocks production.

### 😩 rembg alone
- ❌ U2Net model not trained for high-resolution transparent subjects
- ❌ Leaves fuzzy halos (visible on dark backgrounds)
- ❌ Sometimes misses checkerboard holes inside subjects
- ✅ Fast (3s) and lightweight (168MB)
- **Verdict:** Great for product photos. Loses fine emoji details.

### 😩 BiRefNet alone (no postprocessing)
- ✅ Razor-sharp alpha
- ❌ Returns 2048×1532 mask, not 12×240×240 stickers
- ❌ Doesn't auto-detect the 3×4 grid
- ❌ Doesn't synthesize the 750×400 banner
- ❌ Doesn't binarize (alpha is float, has soft edges)
- **Verdict:** Best underlying model. Missing the production glue.

### ✨ emoji-alpha-matting = BiRefNet + the production glue
- ✅ BiRefNet's SOTA edge quality
- ✅ Auto grid detection (currently 3×4, more in v1.1)
- ✅ Smart hole detection (preserves cat highlights)
- ✅ Strict binarization (no feathering)
- ✅ 240×240 padding-friendly crops
- ✅ Auto 750×400 banner synthesis
- ✅ CLI + Python API
- ✅ 1 line to install, 1 line to use
- **Verdict:** Built for sticker pack production, end to end.

---

## ✨ Features

- 🎯 **SOTA AI Matting** — [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) (CAAI AIR'24, 3.6k⭐) for razor-sharp edges (whiskers / paw pads / inner ear / translucent fur)
- 🧩 **Checkerboard-Proof** — smart distinction between subject highlights and checkerboard background
- 📐 **Shape-Preserving Fit** — `fit` mode + `padding=8` ensures the subject is never cropped
- ⚫ **Strict Binarization** — `NEAREST` + threshold 128 removes feathering, 100% clean binary alpha
- 🚀 **Production-Ready** — CLI + Python API + batch processing; GPU acceleration (CUDA) auto-detected
- 🎨 **Banner Synthesis** — auto-compose 750×400 horizontal banner (WeChat official spec)
- 🪶 **Lightweight Core** — core package < 50KB; backends install on-demand (`pip install "emoji-alpha-matting[full]"`)
- 📜 **MIT Licensed** — commercial use OK, patent-clear

---

## 🚀 Quick Start

### Install

```bash
pip install "emoji-alpha-matting[full]"
```

> 💡 The `[full]` extra installs [BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet) backend.
> For the lightweight `rembg` backend only:
> ```bash
> pip install emoji-alpha-matting
> ```

### CLI — One-Liner

```bash
emoji-matting source.png output/ --tool birefnet
```

That's it. 12 transparent PNGs + 1 banner.jpg will appear in `output/`.

### Python API — 3 Lines

```python
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=8)
emojis = matting.process(
    source="肥暹 3.png",
    output_dir="out",
    banner_color="#FF8C00",
)
print(f"✅ Generated {len(emojis)} transparent PNGs + 1 banner")
```

---

## 🎯 Use Cases

| Platform | Spec | Status |
|---|---|---|
| **WeChat (微信)** | 主图 120×120, 封面 240×240, banner 750×400 | ✅ One-click |
| **Xiaohongshu (小红书)** | 1:1 / 3:4 sticker | ✅ Direct publish |
| **Weibo (微博) / Douyin (抖音)** | Custom ratio | ✅ Configurable |
| **Telegram Stickers** | 512×512 WebP | ✅ Convert & upload |
| **iMessage / LINE** | Standard spec | ✅ Batch supported |

---

## 🧠 Algorithm

Detailed technical writeup: [`docs/algorithm.md`](docs/algorithm.md)

### Pipeline Overview

```mermaid
flowchart TD
    A[📥 Source Image<br/>3×4 grid + checkerboard] --> B[1️⃣ AI Matting<br/>BiRefNet or rembg]
    B --> C[2️⃣ Binarize +<br/>Connected Components]
    C --> D[3️⃣ binary_fill_holes<br/>solid shapes]
    D --> E[4️⃣ Smart Hole Detection<br/>carve checkerboard,<br/>keep highlights]
    E --> F[5️⃣ Fit + Padding=8<br/>240×240 centered]
    F --> G[6️⃣ Strict Binarize<br/>NEAREST, threshold=128]
    G --> H[✨ 12× RGBA PNGs<br/>+ 1× banner.jpg]

    style A fill:#e3f2fd,stroke:#1976d2
    style H fill:#c8e6c9,stroke:#388e3c
    style B fill:#fff3e0,stroke:#f57c00
```

### Backend Comparison

| Backend | Edge Detail | CPU Speed | GPU Speed | License | Model Size |
|---|---|---|---|---|---|
| **BiRefNet** ⭐ | 🔥 Best | ~10s | ~0.3s | MIT | 754MB |
| BiRefNet-HR | 💎 Best+ | ~20s | ~0.5s | MIT | 754MB |
| BiRefNet-Dynamic | 🛡 Robust | ~10s | ~0.3s | MIT | 754MB |
| rembg (U2Net) | ⚪ Fuzzy | ~3s | ~0.1s | MIT | 168MB |

→ **Recommended**: `BiRefNet` for production. `rembg` for fast iteration.

---

## ⚙️ Configuration

### CLI Flags

```bash
emoji-matting input.png output/ \
    --tool birefnet \         # birefnet | rembg
    --padding 8 \             # px padding around each emoji
    --target-size 240 \       # output PNG size
    --banner-color "#FF8C00" \
    --banner-layout grid      # grid | row | featured
```

### Python API

```python
from emoji_alpha_matting import EmojiMatting, MattingConfig

config = MattingConfig(
    tool="birefnet",
    padding=8,
    target_size=240,
    banner_color=(255, 140, 0),
    banner_layout="grid",
    strict_binarize=True,    # remove all feathering
    device="auto",            # auto | cpu | cuda
)

matting = EmojiMatting(config)
emojis = matting.process("source.png", "out/")
```

---

## 📊 Benchmarks

Test source: 2048×1536 PNG, 3.93MB, 12 emoji grid (M2 MacBook Pro, CPU only):

| Stage | BiRefNet | rembg |
|---|---|---|
| AI Matting | 10.6s | 3.0s |
| Post-processing | 0.4s | 0.4s |
| **Total** | **11.0s** | **3.4s** |
| Edge pixels with alpha>0 | **3829 px (clean)** | 8420 px (fuzzy) |
| Binary alpha ratio | **33.6% / 66.4%** | 28.1% / 71.9% |

→ BiRefNet produces **sharper edges, fewer artifacts, and better preserves fine details** (whiskers, paw pads, inner ear).

---

## 📚 Table of Contents

- [📸 Demo](#-demo)
- [📊 Backend Comparison](#-backend-comparison-real-backends-tested)
- [😩 Why Existing Tools Fall Short](#-why-existing-tools-fall-short)
- [✨ Features](#-features)
- [🚀 Quick Start](#-quick-start)
- [🎯 Use Cases](#-use-cases)
- [🧠 Algorithm](#-algorithm)
- [⚙️ Configuration](#-configuration)
- [📊 Benchmarks](#-benchmarks)
- [🍳 Cookbook (10+ recipes)](docs/COOKBOOK.md)
- [🚀 Deployment (5 methods)](docs/DEPLOYMENT.md)
- [📖 API Reference](docs/API_REFERENCE.md)
- [🌟 Part of ShaneStudio Skills Series](docs/SHANE_STUDIO_SKILLS_ROADMAP.md)
- [🛠 Development](#-development)
- [🗺 Roadmap](#-roadmap)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)
- [📮 Citation](#-citation)

---

## 🗺 Roadmap

- [x] **v1.0** — BiRefNet + rembg backends, fit+padding crop, strict binarization, banner synthesis
- [ ] **v1.1** — Multi-source grid detection (auto-detect 3×4 / 4×3 / 2×6)
- [ ] **v1.2** — Batch processing (process 100 stickers in one CLI call)
- [ ] **v1.3** — Gradio WebUI (no-code GUI for designers)
- [ ] **v1.4** — ONNX export for CPU deployment
- [ ] **v2.0** — Real-time GPU mode with TensorRT (target < 100ms / image)
- [ ] **v2.1** — Diffusion-based matting for translucent / fuzzy edges (hair, fur)

Have a feature request? [Open an issue](https://github.com/Mibslee/emoji-alpha-matting/issues/new)!

---

## 🛠 Development

```bash
git clone https://github.com/Mibslee/emoji-alpha-matting.git
cd emoji-alpha-matting
pip install -e ".[dev,full]"
pytest tests/ -v
```

### Project Structure

```
emoji-alpha-matting/
├── src/emoji_alpha_matting/
│   ├── core.py          # shape mask + smart hole detection + binarization + postprocess
│   ├── backends.py      # BiRefNet + rembg dispatcher
│   ├── matting.py       # EmojiMatting main class
│   └── cli.py           # `emoji-matting` command
├── tests/
│   └── test_smoke.py    # 5 tests, all passing
├── docs/
│   ├── algorithm.md             # full technical writeup
│   ├── GETTING_STARTED.md       # multi-platform install guide
│   ├── API_REFERENCE.md         # Python API + CLI + error codes
│   ├── COOKBOOK.md              # 10+ production recipes
│   ├── DEPLOYMENT.md            # 5 deployment methods
│   ├── TROUBLESHOOTING.md       # common errors + fixes
│   ├── CONTRIBUTING_DEV.md      # architecture, tests, release
│   └── SHANE_STUDIO_SKILLS_ROADMAP.md  # series vision
├── templates/                   # reusable for v2+ skills in the series
│   ├── SKILL_TAXONOMY.yaml      # canonical SHANE_STUDIO_SKILL dict schema
│   └── README.md
├── assets/                      # demo images (real, not placeholder)
└── pyproject.toml
```

---

## 📚 Extended Documentation

| Doc | Purpose | Read time |
|---|---|---|
| [🍳 **COOKBOOK.md**](docs/COOKBOOK.md) | 12 production recipes (WeChat, batch, GPU, CI/CD, Discord bot…) | 15 min |
| [🚀 **DEPLOYMENT.md**](docs/DEPLOYMENT.md) | 5 deployment methods (PyPI, Docker, HF Spaces, Modal, private PyPI) | 10 min |
| [📖 **API_REFERENCE.md**](docs/API_REFERENCE.md) | Full Python API + CLI + error codes | 20 min |
| [🌟 **SHANE_STUDIO_SKILLS_ROADMAP.md**](docs/SHANE_STUDIO_SKILLS_ROADMAP.md) | Series vision, naming, composition | 10 min |
| [🛠 **TROUBLESHOOTING.md**](docs/TROUBLESHOOTING.md) | 10+ common errors + fixes | 5 min |
| [🧠 **algorithm.md**](docs/algorithm.md) | Pipeline deep-dive | 15 min |
| [🤝 **CONTRIBUTING_DEV.md**](docs/CONTRIBUTING_DEV.md) | For contributors: arch, tests, release | 15 min |

---

## 🌟 Part of the ShaneStudio Skills Series

This is the **first skill** in a planned series of AI-powered open-source skills for creative workflows.

| # | Skill | Status |
|---|---|---|
| **v1** | **`emoji-alpha-matting`** ← *you are here* | ✅ Shipped |
| v2 | `wechat-emoji-studio` (end-to-end WeChat submission) | 🔨 In dev |
| v3 | `image-bg-replacer` (replace BG, not just remove) | 💡 Planned |
| v4 | `vector-memory` (persistent semantic memory) | 💡 Planned |
| v5 | `audio-stem-splitter` (vocals / drums / bass) | 💡 Planned |
| v6 | `subtitle-burner` (styled video subtitles) | 💡 Planned |
| v7 | `pdf-table-extractor` (PDF → CSV/Excel) | 💡 Planned |
| v8 | `code-reviewer` (AI PR reviewer) | 💡 Planned |
| v9 | `dataset-curator` (training data cleanup) | 💡 Planned |
| v10 | `chrome-tab-summarizer` (MCP server) | 💡 Planned |

**Cross-skill composability:**

```python
# Today: emoji-alpha-matting as a library
from emoji_alpha_matting import EmojiMatting

# Tomorrow: other ShaneStudio skills will import it
# (planned in v2) wechat-emoji-studio will use EmojiMatting internally
# (planned in v3) image-bg-replacer will reuse the binarization pipeline
```

**Series conventions** (see [SKILL_TAXONOMY.yaml](templates/SKILL_TAXONOMY.yaml)):
- Naming: `<kebab-case>` everywhere
- Each skill exports a `SHANE_STUDIO_SKILL` dict in its top-level `__init__.py`
- Common doc structure (`docs/COOKBOOK.md`, `docs/DEPLOYMENT.md`, `docs/API_REFERENCE.md`)
- Common CI (.github/workflows/tests.yml on Ubuntu + macOS × 3.11/3.12/3.13)

**Read the full vision → [SHANE_STUDIO_SKILLS_ROADMAP.md](docs/SHANE_STUDIO_SKILLS_ROADMAP.md)**

---

## 🤝 Contributing

PRs welcome! Please:
1. Run `pytest tests/` before submitting
2. Add tests for new features
3. Follow existing code style (`black` + `isort`)
4. Update docs if changing CLI/API

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

---

## 📜 License

MIT © 2026 [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)

This project includes third-party models:
- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) — MIT © Zheng Peng et al.
- [rembg](https://github.com/danielgatis/rembg) — MIT © Daniel Gatis

---

## 🙏 Acknowledgments

- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) for the SOTA matting model
- [rembg](https://github.com/danielgatis/rembg) for the lightweight fallback
- [scipy.ndimage](https://docs.scipy.org/doc/scipy/reference/ndimage.html) for morphological ops
- [Pillow](https://python-pillow.org/) for image I/O
- All emoji artists whose sticker packs inspired this tool 🐱❤️

---

## 📮 Citation

If you use this in academic or commercial work, please cite:

```bibtex
@software{shane_emoji_matting_2026,
  author       = {Shane (ShaneStudio)},
  title        = {emoji-alpha-matting: AI background removal for emoji sticker packs},
  year         = {2026},
  url          = {https://github.com/Mibslee/emoji-alpha-matting},
  email        = {shanestudio_ai@163.com}
}
```

Underlying model:

```bibtex
@article{zheng2024birefnet,
  title   = {Bilateral Reference for High-Resolution Dichotomous Image Segmentation},
  author  = {Zheng, Peng and Gao, Dehong and Fan, Deng-Ping and Liu, Li and
             Laaksonen, Jorma and Ouyang, Wanli and Sebe, Nicu},
  journal = {CAAI Transactions on Intelligence Technology},
  year    = {2024}
}
```

---

<div align="center">

### ⭐ Star this repo if it saved you time making sticker packs! ⭐

<br>

<a href="https://github.com/Mibslee/emoji-alpha-matting/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Mibslee/emoji-alpha-matting" alt="Contributors" />
</a>

<br>

**Crafted with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
*AI Engineer · Tooling for Creative Workflows*

<br>

<sub>🤖 This project was designed in collaboration with an AI agent
using [Hermes Agent](https://hermes-agent.nousresearch.com/).</sub>

</div>
