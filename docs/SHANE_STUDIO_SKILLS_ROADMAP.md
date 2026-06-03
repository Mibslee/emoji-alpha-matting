# 🌟 ShaneStudio Skills Series — Roadmap & Planning

> The umbrella vision for `emoji-alpha-matting` and what comes next.

> 🎯 **Why this doc exists:** This is the FIRST skill in a planned **ShaneStudio open-source skill series**. This document captures the long-term vision, naming conventions, shared infrastructure, and how each skill connects.

---

## 🎯 Vision

**ShaneStudio Skills** is a planned series of **specialized, production-grade, AI-powered open-source skills** that solve one specific creative/production problem extremely well — then compose with each other.

**Principles:**

1. **🎯 Single-purpose** — Each skill does ONE thing brilliantly
2. **🧩 Composable** — Skills are designed to plug into each other (e.g. `wechat-emoji-studio` uses `emoji-alpha-matting`)
3. **📦 Self-contained** — `pip install <skill>` and you have a working tool
4. **🎓 Documented like products** — README + Cookbook + Deployment + API Reference for every skill
5. **🤖 AI-co-designed** — Each skill is designed in collaboration with AI (Hermes Agent) — we believe in transparency about this

---

## 🗂️ Series: Naming Convention

Every skill follows `shane-<noun>-<modifier>` for the **GitHub repo name**, and the **PyPI package** uses the kebab-case version.

| Layer | Convention | Example |
|---|---|---|
| **GitHub repo** | `Mibslee/<kebab-case>` | `Mibslee/emoji-alpha-matting` |
| **PyPI package** | `<kebab-case>` | `emoji-alpha-matting` |
| **Python import** | `<snake_case>` | `emoji_alpha_matting` |
| **CLI command** | `<kebab-case>` | `emoji-matting` |
| **Skill (Hermes)** | `shane-<skill-name>` | `shane-emoji-matting` |
| **Display name** | `Shane: <Skill>` | `Shane: Emoji Matting` |

---

## 📋 Series Matrix (planned)

| # | Skill Name | Status | Description | Composes With |
|---|---|---|---|---|
| **v1** | `emoji-alpha-matting` | ✅ **SHIPPED** | AI background removal for sticker packs | (foundation) |
| **v2** | `wechat-emoji-studio` | 🔨 In dev | End-to-end WeChat sticker pack submission (16 stickers + cover + banner + description) | `emoji-alpha-matting` |
| **v3** | `image-bg-replacer` | 💡 Planned | Replace background with custom scene (not just remove) | `emoji-alpha-matting` |
| **v4** | `vector-memory` | 💡 Planned | Persistent semantic memory for AI agents (Shane's brain) | (independent) |
| **v5** | `audio-stem-splitter` | 💡 Planned | Split music into vocals / drums / bass / other (Spleeter + Demucs) | (independent) |
| **v6** | `subtitle-burner` | 💡 Planned | Burn styled subtitles into video (FFmpeg + AI alignment) | (independent) |
| **v7** | `pdf-table-extractor` | 💡 Planned | Extract tables from PDF into CSV/Excel (Camelot + LLM correction) | (independent) |
| **v8** | `code-reviewer` | 💡 Planned | AI PR reviewer that respects team style (fine-tuned on codebase) | (independent) |
| **v9** | `dataset-curator` | 💡 Planned | Curate, dedupe, dedup-quality-filter training datasets for fine-tuning | (independent) |
| **v10** | `chrome-tab-summarizer` | 💡 Planned | MCP server that summarizes Chrome tabs for AI agents | (independent) |

> 📊 **Update this table as we ship** — it's the public face of the series.

---

## 🔗 Cross-skill infrastructure

All skills in the series **share the same infrastructure**:

### Common `pyproject.toml` patterns

```toml
[project]
name = "shane-<skill>"  # or kebab-case
dynamic = ["version"]
description = "..."
readme = "README.md"
license = {text = "MIT"}
authors = [
    {name = "Shane · ShaneStudio", email = "shanestudio_ai@163.com"}
]
requires-python = ">=3.11"

[project.urls]
Homepage = "https://github.com/Mibslee/shane-<skill>"
Issues = "https://github.com/Mibslee/shane-<skill>/issues"

[project.optional-dependencies]
full = [...]   # heaviest deps
dev = [...]    # test/lint/type
gpu = [...]    # CUDA-specific

[project.scripts]
shane-<skill> = "shane_<skill>.cli:main"
```

### Common docs/ structure

```
docs/
├── algorithm.md           # How the algorithm works
├── GETTING_STARTED.md     # Install + first run
├── API_REFERENCE.md       # Python API + CLI
├── COOKBOOK.md            # 10+ production recipes
├── DEPLOYMENT.md          # 5 deployment methods
└── TROUBLESHOOTING.md     # Common errors + fixes
```

### Common .github/ structure

```
.github/
├── CODE_OF_CONDUCT.md
├── FUNDING.yml
├── ISSUE_TEMPLATE/
│   ├── bug_report.md
│   ├── feature_request.md
│   └── question.md
├── PULL_REQUEST_TEMPLATE.md
├── SECURITY.md
└── workflows/
    ├── tests.yml          # pytest on multi-OS, multi-Python
    └── release.yml        # PyPI publish on tag
```

### Common README sections

Every skill README has these sections in order:
1. **Hero** (logo, slogan, badges, star history, TOC)
2. **Demo** (before/after image)
3. **Features** (emoji-bulleted)
4. **Quick Start** (install + 1-line usage)
5. **Use Cases** (table)
6. **Algorithm** (Mermaid + comparison table)
7. **Configuration** (CLI flags + Python API)
8. **Benchmarks** (real numbers)
9. **Table of Contents**
10. **Roadmap** (v1.0 done + v1.1-2.0 planned)
11. **Development** (project structure)
12. **Contributing** (link)
13. **License** (MIT + 3rd party)
14. **Acknowledgments**
15. **Citation** (BibTeX)
16. **Footer** (Contributors SVG + brand line)

---

## 🎯 The series "north star"

In 24 months, a developer / designer should be able to:

```bash
# Install the whole series
pip install shane-emoji-matting shane-image-bg-replacer shane-audio-stem-splitter

# Use them together
from shane_emoji_matting import EmojiMatting
from shane_image_bg_replacer import BgReplacer
from shane_audio_stem_splitter import StemSplitter

# AI agent composes them
agent.do("Make a 30-second TikTok video from my 12 cat stickers, set to bass-boosted music, with a beach background")
# → matting → bg_replacer → stem_splitter → ffmpeg_compose → tiktok_upload
```

**This is the vision.** `emoji-alpha-matting` is the **first brick**.

---

## 🧬 What "composability" looks like in v1

`emoji-alpha-matting` already lays the groundwork for v2+:

### Pluggable backends
- ✅ `tool="birefnet"` / `"rembg"` — easy to add new backends
- 📋 v2+ will use this to compose: `tool="custom-postprocess-pipeline"`

### Standardized config
- ✅ `MattingConfig` dataclass — copy-paste this for `BgReplacerConfig`, `StemSplitterConfig`
- 📋 v2+ will inherit a common `ShaneStudioConfig` base class

### Public API contract
- ✅ `process(source, output_dir) -> List[Dict]` — uniform across skills
- ✅ `process_pil(image) -> List[Image], banner` — uniform
- 📋 v2+ will add `process_stream()` for video

### Shared postprocessing module
- 📋 Planned for v1.1: `emoji_alpha_matting.postprocess` (`add_white_outline`, `add_drop_shadow`)
- 📋 v2+ will move this to a shared `shane-studio-utils` package

---

## 📜 Naming rationale

Why `emoji-alpha-matting` (not `sticker-maker` or `wechat-emoji-tool`)?

| Candidate | Verdict | Why |
|---|---|---|
| `sticker-maker` | ❌ | Too generic. Could be a Photoshop plugin. |
| `wechat-emoji-tool` | ❌ | Platform lock-in. Future skills support multi-platform. |
| `ai-bg-remover` | ❌ | Already exists (rembg). Not differentiated. |
| **`emoji-alpha-matting`** | ✅ | Tells you exactly what it does:<br>• `emoji` — emoji/sticker domain<br>• `alpha-matting` — the technical core (alpha channel matting)<br>• Combines intent + technique |

---

## 🎓 Lessons learned from v1

(These will inform v2-v10.)

### What worked
- ✅ **Pluggable backends** — Users can choose speed vs quality vs license
- ✅ **Mermaid in docs** — Renders natively in GitHub
- ✅ **Cookbook format** — Copy-pasteable recipes beat abstract API docs
- ✅ **AI disclosure in PRs** — Transparency builds trust
- ✅ **Real demo assets, not placeholders** — Makes a HUGE difference

### What we'll improve in v2
- 🔄 **Auto-detect grid** — v1 requires 3×4. v2+ will auto-detect
- 🔄 **Web UI on day 1** — v1's web UI is post-launch. v2+ ships Gradio on day 1
- 🔄 **Better type hints** — Use `typing.Protocol` for swappable backends
- 🔄 **Public roadmap issues** — Each roadmap item = a GitHub issue
- 🔄 **Benchmark CI** — Run benchmarks on every PR to detect regressions

---

## 🤝 How to join / contribute

Want to build a skill in the series?

1. **Pick a slot** from the matrix above
2. **Open a Discussion** at https://github.com/Mibslee/emoji-alpha-matting/discussions/categories/skill-ideas with your idea
3. **Propose a design** following the common structure (pyproject, docs/, .github/, README sections)
4. **Build + ship** in your own repo (under your name or under `Mibslee/`)
5. **Cross-link** from this roadmap

> 📜 **All skills in the series are MIT-licensed** (unless stated otherwise). You can fork and rebrand — we just ask you keep the "Inspired by ShaneStudio Skills" link.

---

## 📊 Series health metrics (planned)

Once we have ≥3 skills shipped, track these in a dashboard:

| Metric | Target |
|---|---|
| **Total stars** across series | 1k+ |
| **Combined monthly PyPI downloads** | 5k+ |
| **% of skills with Web UI** | 100% |
| **% of skills with 80%+ test coverage** | 100% |
| **% of skills with Cookbook** | 100% |
| **# of cross-skill integrations** | 5+ |

---

## 🗓️ Timeline (rough)

| Quarter | Milestone |
|---|---|
| Q2 2026 | v1 `emoji-alpha-matting` shipped ✅ |
| Q3 2026 | v2 `wechat-emoji-studio` beta |
| Q4 2026 | v3 `image-bg-replacer` beta + v4 `vector-memory` |
| Q1 2027 | v5-v6 audio + video skills |
| Q2 2027 | Series dashboard live + 5+ skills |

> ⚠️ Timeline is aspirational. Real shipping speed depends on real-world demand.

---

## 💬 Feedback

This roadmap is a **living document**. If you have ideas:

- 💡 [Open a discussion](https://github.com/Mibslee/emoji-alpha-matting/discussions/categories/skill-ideas)
- 📧 Email: [shanestudio_ai@163.com](mailto:shanestudio_ai@163.com)
- 🐦 Twitter / X: @shanestudio_ (when set up)

---

**Made with ❤️ by [Shane · ShaneStudio](mailto:shanestudio_ai@163.com)**
*Building the AI creative toolkit I wish existed.*
