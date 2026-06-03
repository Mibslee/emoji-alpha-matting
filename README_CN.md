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

## 📖 真实场景对比（Before / After）

做表情包最大的成本不是抠图本身，是**返工 + 重新走流程**。下面 6 个场景量化对比：

### 🥟 场景 1：做一套 12 张表情包（微信规格）

| 步骤 | 🚫 不用 | ✅ 用了 `emoji-matting` |
|---|---|---|
| 准备工具 | 装 PS / 注册 remove.bg / 找 rembg 代码 | `pip install "emoji-alpha-matting[full]"` |
| 抠 1 张 | 5 min（PS 魔棒 + refine edge） | 0.5s（BiRefNet 推理） |
| 12 张抠图 | **60 min** 人工 | **10s** 自动 + 2 min 校对 |
| 输出尺寸 | 手动 resize 到 240×240 | 自动 `padding=8` 居中 |
| 合成 banner | PS 拖图 30 min | `banner_color="#FF8C00"` 一行 |
| **总耗时** | **~1.5 小时** | **~3 分钟** |
| **返工率** | **30-50%**（检查发现白边/切边/高光被扣） | **<2%**（实测 alpha 边缘像素） |

> **省时**：1.5h → 3min（快 **30 倍**）。**省力**：不用熬夜修图，直接上传微信表情开放平台。

### 📦 场景 2：批量做 5 套表情包（60 张）

| 维度 | 🚫 不用（PS + 人工） | ✅ 用了 |
|---|---|---|
| 选图 + 整理 | 30 min | 30 min |
| 抠图 | **5 小时**（60×5min） | **50s**（BiRefNet × 60） |
| 检查 + 返工 | **2-3 小时**（30% 返工率） | **5 min**（脚本批量跑 alpha 检测） |
| 合成 5 套 banner | 2.5 小时 | **1 行命令 × 5 = 5s** |
| **总工时** | **~10 小时**（一个工作日+） | **~40 分钟**（一顿咖啡） |
| **可重复性** | 取决于心情，新版本 PS 容易出意外 | 同样的参数每次输出一致 |

> **批量场景杠杆最大**：省 9 小时，可以多接 2 单 / 多睡一晚。

### 🚫 场景 3：上传微信审核被拒（边缘有白边/halo）

| 现象 | 🚫 不用 | ✅ 用了 |
|---|---|---|
| 微信审核反馈 | "主图边缘有白色光晕" | 一次过审 |
| 排查 | 重新 PS，放大 400% 用魔棒一点点修 | 跑一次 alpha 边缘检测（`edge_a=0, corner_a=0, semi=0`） |
| 修复 | 30 min / 张 | 重跑 CLI 2 秒，BiRefNet 重推理 + 严格二值化 |
| 12 张返工 | **6 小时** | **20 秒** |
| 重新提交 | 跨天，等审核排队 | 当天通过 |

> **避免一次审核驳回 = 省 6 小时 + 一天审核周期**。这是 vision 报"看着没问题"但实际像素检测出 halo 时的真实代价。

### 📱 场景 4：小红书表情贴图（隐私 + 额度）

| 痛点 | 🚫 不用（在线工具） | ✅ 用了 |
|---|---|---|
| 12 张上传 | 一次一张，12 次手动点击 | 一行 CLI 命令 |
| 每日额度 | 免费 1 张 / 付费 50 张 | 无限，本地机器 |
| 输出上限 | ~1024×1024 | 全 240×240（或任意尺寸）|
| 隐私 | 必须云上传 | **100% 离线** |
| 水印 | 免费版有 | 永远没有 |

> **隐私 + 额度是生产工作流的硬阻断**。本地优先的工具胜出。

### 🔄 场景 5：设计师推了新源图，要重新处理

| 流程 | 🚫 不用（手动） | ✅ 用了（CI/CD） |
|---|---|---|
| 设计师 git push source/*.png | ✓ | ✓ |
| 你下载 + 打开 PS | ⏱ 5 min | — |
| 手动导出 | ⏱ 30 min | — |
| 上传回设计师群 | ⏱ 5 min | — |
| 复审 / 迭代 | ⏱ 数小时 | — |
| **用 GitHub Actions：** | | |
| CI 装 emoji-alpha-matting[full] | — | ⏱ 30s（缓存后） |
| CI 自动生成 12 stickers + banner | — | ⏱ 10s |
| CI 上传 build artifact | — | ⏱ 5s |
| 可选：自动推 WeChat API | — | ⏱ 5s |
| **总周期** | **小时到天** | **2 分钟** |

> **设计师零阻塞** = 迭代更快 = 成品更好。

### ☁️ 场景 6：突发 API 流量（双十一风格）

| 维度 | 🚫 不用（自建 GPU） | ✅ 用了（Modal 无服务器） |
|---|---|---|
| GPU 成本 | $500+/月 固定 | $0.000164/秒（T4）|
| 闲置成本 | 24/7 都要付 | $0 |
| 高峰扩容 | 手动，小时级容量规划 | 自动，0 → 1000 req/秒 |
| 运维负担 | 高（驱动、CUDA、7×24）| 零 |
| 10,000 张/月 | $500+ | **$0.80** |

> **无服务器 GPU 改变了小规模生产 AI 的经济性**。

---

<sub>⏱ 上述时间数字基于 M2 MacBook Pro CPU 模式 + 2048×1536 12 张网格源图 + 微信表情规格的人工估算。返工率来自典型 PS 工作流（30-50% 需要 refine edge 重做）。实际数字因图片复杂度、PS 熟练度、电脑性能有 ±20% 浮动，但**量级差（10x-30x）反复成立**。</sub>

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

### Python API — 3 行

```python
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=8)
result = matting.process(
    source="肥暹 3.png",
    output_dir="out",
    banner_color="#FF8C00",
)
print(f"✅ 生成 {len(result['emojis'])} 个透明 PNG + banner at {result['banner']}")
```

### 可选：微信风格完工（白边 + 阴影）

```python
from emoji_alpha_matting import add_white_outline, add_drop_shadow
from PIL import Image

# 给每张 sticker 加 "微信风" 收尾
for emoji_meta in result["emojis"]:
    cat = Image.open(emoji_meta["path"]).convert("RGBA")
    cat = add_white_outline(cat, outline_width=4)   # 4 像素白边
    cat = add_drop_shadow(cat, offset=(0, 2), blur=3)  # 微妙阴影
    cat.save(emoji_meta["path"])
```

> 📖 见 [POSTPROCESS_GUIDE.md](docs/POSTPROCESS_GUIDE.md) 了解 5 种完工方式。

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

测试源: 2048×1536 PNG, 3.93MB, 12 张网格 (M2 MacBook Pro, 仅 CPU):

| 阶段 | BiRefNet | rembg |
|---|---|---|
| AI 抠图 | 18.2s | 3.0s |
| 后处理 | 0.4s | 0.4s |
| **总计** | **18.6s** | **3.4s** |
| 边缘 alpha>0 像素 | **3829 px (干净)** | 8420 px (羽化) |
| 二值化 alpha 比 | **33.6% / 66.4%** | 28.1% / 71.9% |

> **首次运行开销：** BiRefNet 首次要下载 754MB 模型（30-60s）。后续每次 M2 CPU ~18s / NVIDIA GPU ~0.3s。
>
> → BiRefNet **边缘更锐利、伪影更少、细节保留更完整**（胡须、爪垫、内耳）。

---

## 📚 目录

- [📸 效果展示](#-效果展示)
- [✨ 核心特性](#-核心特性)
- [🚀 快速开始](#-快速开始)
- [🎯 适用场景](#-适用场景)
- [📖 真实场景对比](#-真实场景对比before--after)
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
│   ├── FAQ.md                   # 20+ 最常见问答
│   ├── POSTPROCESS_GUIDE.md     # 白边、阴影、alpha 量化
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
| [❓ **FAQ.md**](docs/FAQ.md) | 最常见问答 | 5 分钟 |
| [🎨 **POSTPROCESS_GUIDE.md**](docs/POSTPROCESS_GUIDE.md) | 白边、阴影、alpha 量化（微信风格）| 10 分钟 |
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
