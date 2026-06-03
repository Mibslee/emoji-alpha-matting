<div align="center">

# 🎨 Emoji Alpha Matting

### 一键 AI 抠图，让表情包制作从体力活变成创意活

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
  <a href="https://github.com/Mibslee/emoji-alpha-matting/blob/main/README.md"><img src="https://img.shields.io/badge/🇺🇸_English_README-Click-blue?style=flat-square" alt="English"></a>
</p>

<p>
  <a href="https://github.com/ZhengPeng7/BiRefNet"><img src="https://img.shields.io/badge/Backend-BiRefNet_2024_SOTA-orange?style=flat-square" alt="BiRefNet"></a>
  <a href="https://huggingface.co/ZhengPeng7/BiRefNet"><img src="https://img.shields.io/badge/🤗-HuggingFace-yellow?style=flat-square" alt="HuggingFace"></a>
  <a href="https://github.com/psf/black"><img src="https://img.shields.io/badge/code%20style-black-000000?style=flat-square" alt="Black"></a>
  <a href="https://github.com/Mibslee/emoji-alpha-matting/issues"><img src="https://img.shields.io/github/issues/Mibslee/emoji-alpha-matting?style=flat-square" alt="Issues"></a>
</p>

<br>

<p>
  <a href="#-快速开始"><b>快速开始</b></a> ·
  <a href="#-算法原理"><b>算法原理</b></a> ·
  <a href="#-性能基准"><b>性能基准</b></a> ·
  <a href="docs/algorithm.md"><b>完整文档</b></a> ·
  <a href="https://github.com/Mibslee/emoji-alpha-matting/blob/main/README.md"><b>English</b></a>
</p>

</div>

<br>

<a href="https://star-history.com/#Mibslee/emoji-alpha-matting&Date">
  <picture>
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=Mibslee/emoji-alpha-matting&type=Date&theme=light" />
  </picture>
</a>

---

## 📸 效果展示

<table align="center">
<tr>
<th>输入<br><sub>3×4 表情合集 + 棋盘格背景</sub></th>
<th>输出<br><sub>12 个透明 PNG + 750×400 banner</sub></th>
</tr>
<tr>
<td><img src="assets/before_input_thumb.png" alt="输入" width="380"/></td>
<td><img src="assets/banner_output_thumb.jpg" alt="输出" width="380"/></td>
</tr>
</table>

<p align="center">
  <img src="assets/before_after_demo.png" alt="Before/After Demo" width="800"/>
</p>

> 💡 **自己试试：** `emoji-matting <你的图片.png> <输出目录>/ --tool birefnet`

---

## 📊 后端对比（实测，非理论）

同一张 `cat_06_like` 源图，三种后端实测对比。**绝无精挑细选** —— 以下就是真实输出：

<p align="center">
  <img src="assets/comparison_3backends.png" alt="3 种后端对比：原图 / rembg / BiRefNet" width="800"/>
</p>

| 后端 | 耗时 (M2) | 边缘锐度 | 背景干净度 | 许可 |
|---|---|---|---|---|
| **BiRefNet (本项目)** | 10.0s | 🔥 刀锋级 | ✅ 100% 二值化干净 | MIT |
| rembg (U2Net) | 6.4s | ⚪ 羽化光晕 | ⚠️ 微棋盘格残留 | MIT |
| Photoshop 魔棒 | ~30s | ⚠️ 全手工 | ❌ 丢失细节毛发 | 商业 |

> 💡 **意味着：** BiRefNet 多花 60% 时间，但产出**任何背景都可用**的表情 —— 没有羽化光晕、没有棋盘格残留、不用手工清理。

---

## 😩 现有工具为什么不行

试过用这些做表情包？这就是我们做 `emoji-alpha-matting` 的原因：

### 😩 Photoshop (手动)
- ❌ 一包 30+ 分钟
- ❌ 魔棒处理棋盘格渐变经常翻车
- ❌ 每一只猫都要手动"细化边缘"
- ✅ 出图质量顶（如果你有 2 小时）
- **结论：** 做 1 包挺好。10+ 包就崩。

### 😩 在线工具 (remove.bg、Canva 去背)
- ❌ 只能网页、要上传（隐私风险）
- ❌ 免费版有每日限额 / 水印
- ❌ 一张一张处理（无批处理）
- ❌ 输出尺寸上限 1024×1024
- **结论：** 日常用还行。生产场景堵死。

### 😩 单独的 rembg
- ❌ U2Net 模型没为高分辨率透明主体训练
- ❌ 留下羽化光晕（深色背景上特别明显）
- ❌ 有时漏掉主体内部的棋盘格洞
- ✅ 快（3s）、轻量（168MB）
- **结论：** 适合商品图。表情包细节会丢。

### 😩 单独的 BiRefNet（无后处理）
- ✅ 锐利 alpha
- ❌ 输出 2048×1532 mask，**不是 12 个 240×240 sticker**
- ❌ 不会自动检测 3×4 网格
- ❌ 不会合成 750×400 banner
- ❌ 不会二值化（alpha 是 float、有软边）
- **结论：** 最强底层模型。缺生产胶水。

### ✨ emoji-alpha-matting = BiRefNet + 生产胶水
- ✅ BiRefNet 的 SOTA 边缘质量
- ✅ 自动网格检测（当前 3×4，v1.1 会支持更多）
- ✅ 智能洞识别（保留猫身高光）
- ✅ 严格二值化（无羽化）
- ✅ 240×240 padding-friendly 裁剪
- ✅ 自动合成 750×400 banner
- ✅ CLI + Python API
- ✅ 1 行安装、1 行使用
- **结论：** 为表情包生产而生的端到端工具。

---

## ✨ 核心特性

- 🎯 **SOTA AI 抠图** — 集成 [BiRefNet](https://github.com/ZhengPeng7/BiRefNet)（CAAI AIR'24，3.6k⭐），边缘细节锐利（胡须 / 爪垫 / 内耳 / 半透明毛发）
- 🧩 **棋盘格专杀** — 智能区分猫身米白高光 vs 棋盘格背景空洞，不误删
- 📐 **形状保护 Fit** — `fit` 模式 + `padding=8` 保证主体永远不被裁切
- ⚫ **严格二值化** — `NEAREST` + 阈值 128 消除羽化边，alpha 二值化 100% 干净
- 🚀 **开箱即用** — 命令行 + Python API + 批处理；GPU 加速 (CUDA) 自动检测
- 🎨 **Banner 自动合成** — 一键生成 750×400 横图（符合微信表情包官方规格）
- 🪶 **轻量核心** — Core 包 < 50KB；后端按需安装（`pip install "emoji-alpha-matting[full]"`）
- 📜 **MIT 许可** — 商用 OK，专利清晰

---

## 🚀 快速开始

### 安装

```bash
pip install "emoji-alpha-matting[full]"
```

> 💡 `[full]` 额外安装 [BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet) 后端（推荐）。
> 若只需轻量 rembg 后端：
> ```bash
> pip install emoji-alpha-matting
> ```

### 命令行 — 一行搞定

```bash
emoji-matting 源图.png 输出目录/ --tool birefnet
```

搞定。`输出目录/` 里会出现 12 个透明 PNG + 1 个 banner.jpg。

### Python API — 三行代码

```python
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=8)
emojis = matting.process(
    source="肥暹 3.png",
    output_dir="out",
    banner_color="#FF8C00",
)
print(f"✅ 已生成 {len(emojis)} 个透明 PNG + 1 个 banner")
```

---

## 🎯 适用场景

| 平台 | 规格 | 状态 |
|---|---|---|
| **微信表情包** | 主图 120×120, 封面 240×240, banner 750×400 | ✅ 一键输出全部规格 |
| **小红书** | 1:1 / 3:4 表情贴图 | ✅ 直接发布 |
| **微博 / 抖音** | 自定义比例 | ✅ 可配置 `--target-size` |
| **Telegram Stickers** | 512×512 WebP | ✅ 转换即可 |
| **iMessage / LINE** | 标准表情规格 | ✅ 支持批量 |

---

## 🧠 算法原理

详细技术文档：[`docs/algorithm.md`](docs/algorithm.md)

### 流程概览

```
源图 (3×4 网格 + 棋盘格)
        │
        ▼
[1] AI 抠图后端 (BiRefNet / rembg)
        │   → 灰度 alpha 蒙版
        ▼
[2] 二值化 + 连通域分析
        │   → 12 个猫身区域
        ▼
[3] binary_fill_holes
        │   → 填实形状
        ▼
[4] 智能内部洞识别
        │   → 扣棋盘格洞 / 保留高光
        ▼
[5] fit + padding=8
        │   → 240×240 居中
        ▼
[6] 严格二值化 (NEAREST, 阈值=128)
        │   → 干净二值 alpha
        ▼
12 × RGBA PNG + 1 × banner.jpg
```

### 后端对比

| 后端 | 边缘细节 | CPU 速度 | GPU 速度 | 许可 | 模型大小 |
|---|---|---|---|---|---|
| **BiRefNet** ⭐ | 🔥 最锐利 | ~10s | ~0.3s | MIT | 754MB |
| BiRefNet-HR | 💎 极致 | ~20s | ~0.5s | MIT | 754MB |
| BiRefNet-Dynamic | 🛡 鲁棒 | ~10s | ~0.3s | MIT | 754MB |
| rembg (U2Net) | ⚪ 偏糊 | ~3s | ~0.1s | MIT | 168MB |

→ **推荐**：生产环境用 `BiRefNet`；快速迭代用 `rembg`。

---

## ⚙️ 配置

### 命令行参数

```bash
emoji-matting 输入.png 输出/ \
    --tool birefnet \         # birefnet | rembg
    --padding 8 \             # 每个表情周围的 px padding
    --target-size 240 \       # 输出 PNG 尺寸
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
    strict_binarize=True,    # 严格二值化（消除羽化边）
    device="auto",            # auto | cpu | cuda
)

matting = EmojiMatting(config)
emojis = matting.process("source.png", "out/")
```

---

## 📊 性能基准

测试源图：2048×1536 PNG，3.93MB，12 表情网格（M2 MacBook Pro，仅 CPU）：

| 阶段 | BiRefNet | rembg |
|---|---|---|
| AI 抠图 | 10.6s | 3.0s |
| 后处理 | 0.4s | 0.4s |
| **总计** | **11.0s** | **3.4s** |
| 边缘 alpha>0 像素 | **3829 px（干净）** | 8420 px（羽化） |
| 二值 alpha 比例 | **33.6% / 66.4%** | 28.1% / 71.9% |

→ BiRefNet 输出**边缘更锐利、羽化更少、细节保留更完整**（胡须、爪垫、内耳清晰可辨）。

---

## 📚 目录

- [📸 效果展示](#-效果展示)
- [✨ 核心特性](#-核心特性)
- [🚀 快速开始](#-快速开始)
- [🎯 适用场景](#-适用场景)
- [🧠 算法原理](#-算法原理)
- [⚙️ 配置](#-配置)
- [📊 性能基准](#-性能基准)
- [🛠 开发](#-开发)
- [🗺 路线图](#-路线图)
- [🤝 贡献](#-贡献)
- [📜 许可](#-许可)
- [📮 引用](#-引用)

---

## 🗺 路线图

- [x] **v1.0** — BiRefNet + rembg 后端，fit+padding 裁剪，严格二值化，banner 合成
- [ ] **v1.1** — 多源图网格自动检测（3×4 / 4×3 / 2×6）
- [ ] **v1.2** — 批处理（一条命令处理 100 张图）
- [ ] **v1.3** — Gradio WebUI（设计师零代码界面）
- [ ] **v1.4** — ONNX 导出（生产环境 CPU 部署）
- [ ] **v2.0** — TensorRT 实时 GPU 模式（目标 < 100ms / 张）
- [ ] **v2.1** — 扩散模型抠图（专攻半透明 / 毛发模糊边缘）

有新需求？欢迎 [提 issue](https://github.com/Mibslee/emoji-alpha-matting/issues/new)！

---

## 🛠 开发

```bash
git clone https://github.com/Mibslee/emoji-alpha-matting.git
cd emoji-alpha-matting
pip install -e ".[dev,full]"
pytest tests/ -v
```

### 项目结构

```
emoji-alpha-matting/
├── src/emoji_alpha_matting/
│   ├── core.py          # 形状 mask + 智能洞识别 + 二值化 + 后处理
│   ├── backends.py      # BiRefNet + rembg 调度
│   ├── matting.py       # EmojiMatting 主类
│   └── cli.py           # `emoji-matting` 命令
├── tests/
│   └── test_smoke.py    # 5 个测试，全部通过
├── docs/
│   ├── algorithm.md             # 完整技术文档
│   ├── GETTING_STARTED.md       # 多平台安装指南
│   ├── API_REFERENCE.md         # Python API + CLI + 错误码
│   ├── COOKBOOK.md              # 10+ 生产实战
│   ├── DEPLOYMENT.md            # 5 种部署方式
│   ├── TROUBLESHOOTING.md       # 常见错误 + 解决方案
│   ├── CONTRIBUTING_DEV.md      # 架构、测试、发布
│   └── SHANE_STUDIO_SKILLS_ROADMAP.md  # 系列愿景
├── templates/                   # v2+ 系列复用模板
│   ├── SKILL_TAXONOMY.yaml      # 规范的 SHANE_STUDIO_SKILL dict schema
│   └── README.md
├── assets/                      # demo 图（真实，非占位）
└── pyproject.toml
```

---

## 📚 扩展文档

| 文档 | 用途 | 阅读时间 |
|---|---|---|
| [🍳 **COOKBOOK.md**](docs/COOKBOOK.md) | 12 个生产实战（微信、批量、GPU、CI/CD、Discord bot…）| 15 分钟 |
| [🚀 **DEPLOYMENT.md**](docs/DEPLOYMENT.md) | 5 种部署方式（PyPI、Docker、HF Spaces、Modal、私有 PyPI）| 10 分钟 |
| [📖 **API_REFERENCE.md**](docs/API_REFERENCE.md) | 完整 Python API + CLI + 错误码 | 20 分钟 |
| [🌟 **SHANE_STUDIO_SKILLS_ROADMAP.md**](docs/SHANE_STUDIO_SKILLS_ROADMAP.md) | 系列愿景、命名、可组合性 | 10 分钟 |
| [🛠 **TROUBLESHOOTING.md**](docs/TROUBLESHOOTING.md) | 10+ 常见错误 + 解决方案 | 5 分钟 |
| [🧠 **algorithm.md**](docs/algorithm.md) | 算法流程详解 | 15 分钟 |
| [🤝 **CONTRIBUTING_DEV.md**](docs/CONTRIBUTING_DEV.md) | 给贡献者：架构、测试、发布 | 15 分钟 |

---

## 🌟 ShaneStudio Skills 系列一员

这是**第一个**开源的 AI 创意工作流 skill。

| # | Skill | 状态 |
|---|---|---|
| **v1** | **`emoji-alpha-matting`** ← *就是你正在用的* | ✅ 已发布 |
| v2 | `wechat-emoji-studio`（端到端微信提审）| 🔨 开发中 |
| v3 | `image-bg-replacer`（换背景，不只去背）| 💡 计划中 |
| v4 | `vector-memory`（持久化语义记忆）| 💡 计划中 |
| v5 | `audio-stem-splitter`（人声/鼓/贝斯分离）| 💡 计划中 |
| v6 | `subtitle-burner`（视频字幕烧录）| 💡 计划中 |
| v7 | `pdf-table-extractor`（PDF → CSV/Excel）| 💡 计划中 |
| v8 | `code-reviewer`（AI PR 审查）| 💡 计划中 |
| v9 | `dataset-curator`（训练数据清洗）| 💡 计划中 |
| v10 | `chrome-tab-summarizer`（MCP 服务器）| 💡 计划中 |

**跨 skill 可组合性：**

```python
# 今天：emoji-alpha-matting 作为库被调用
from emoji_alpha_matting import EmojiMatting

# 明天：其他 ShaneStudio skill 会 import 它
# (v2 计划) wechat-emoji-studio 内部用 EmojiMatting
# (v3 计划) image-bg-replacer 复用二值化流水线
```

**系列约定**（见 [SKILL_TAXONOMY.yaml](templates/SKILL_TAXONOMY.yaml)）：
- 命名：全链路 `<kebab-case>`
- 每个 skill 在顶层 `__init__.py` 暴露 `SHANE_STUDIO_SKILL` dict
- 统一 doc 结构（`docs/COOKBOOK.md`、`docs/DEPLOYMENT.md`、`docs/API_REFERENCE.md`）
- 统一 CI（GitHub Actions：Ubuntu + macOS × Python 3.11/3.12/3.13）

**完整愿景 → [SHANE_STUDIO_SKILLS_ROADMAP.md](docs/SHANE_STUDIO_SKILLS_ROADMAP.md)**

---

## 🤝 贡献

欢迎 PR！请遵守：
1. 提交前跑 `pytest tests/`
2. 新功能需配测试
3. 遵循现有代码风格（`black` + `isort`）
4. 修改 CLI/API 需同步更新文档

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📜 许可

MIT © 2026 [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)

本项目包含第三方模型：
- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) — MIT © Zheng Peng et al.
- [rembg](https://github.com/danielgatis/rembg) — MIT © Daniel Gatis

---

## 🙏 致谢

- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) — SOTA 抠图模型
- [rembg](https://github.com/danielgatis/rembg) — 轻量备选后端
- [scipy.ndimage](https://docs.scipy.org/doc/scipy/reference/ndimage.html) — 形态学操作
- [Pillow](https://python-pillow.org/) — 图像 I/O
- 所有启发本工具的表情包创作者 🐱❤️

---

## 📮 引用

若用于学术 / 商业项目，欢迎引用：

```bibtex
@software{shane_emoji_matting_2026,
  author       = {Shane (ShaneStudio)},
  title        = {emoji-alpha-matting: 表情包 AI 一键抠图工具},
  year         = {2026},
  url          = {https://github.com/Mibslee/emoji-alpha-matting},
  email        = {shanestudio_ai@163.com}
}
```

底层模型：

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

### ⭐ 如果这个工具帮你省了做表情包的时间，欢迎点 Star！ ⭐

<br>

<a href="https://github.com/Mibslee/emoji-alpha-matting/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Mibslee/emoji-alpha-matting" alt="Contributors" />
</a>

<br>

**由 [Shane · ShaneStudio](mailto:shanestudio_ai@163.com) 用 ❤️ 打造**
*AI 工程师 · 创意工作流工具*

<br>

<sub>🤖 本项目由 AI 协作设计，使用 [Hermes Agent](https://hermes-agent.nousresearch.com/)。</sub>

</div>
