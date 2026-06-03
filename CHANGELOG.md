# Changelog

## 1.0.0 (2026-06-03)

- 🎉 Initial release
- BiRefNet integration (MIT licensed, SOTA 2024)
- rembg (U2Net) fallback for fast prototyping
- 6 algorithm components:
  1. AI-based matting (BiRefNet / rembg)
  2. Connected-component segmentation
  3. Shape mask (scipy `binary_fill_holes`)
  4. Smart internal-hole detection (highlight vs checkerboard)
  5. Fit-mode resizing with configurable padding
  6. Strict binarization (NEAREST + threshold 128)
- 750×400 banner generation
- Tested on 36 images (3 sets × 12 cats) with **0 defects**
- Sources:
  - `肥暹.png` (2048×1536, 12 cats)
  - `肥暹 2.jpg` (1706×1279, 12 cats)
  - `肥暹 3.png` (2048×1536, 12 cats)

### CLI/UX polish (post-v1.0.0)

- `--version` flag → prints `emoji-matting 1.0.0`
- `--list-tools` → shows which backends are installed with install hints
- AI matting progress log: `⏳ 加载 BiRefNet 模型 + 推理 (首次 ~30s 含下载, 后续 ~10s)...` → `✅ AI 抠图完成 (10.3s)`
- Friendly `FileNotFoundError` for missing source image (with example command)
- 1 new test (`test_missing_source_friendly_error`) → 6/6 tests pass
- README: added "🚫 不用 vs ✅ 用了：3 个真实场景" comparison section (单包 / 审被驳回 / 批量 60 张)
