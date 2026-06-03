---
name: 🐛 Bug Report
about: Report a bug to help us improve emoji-alpha-matting
title: '[BUG] '
labels: bug, needs-triage
assignees: ''
---

## 🐛 Bug Description

<!-- A clear and concise description of what the bug is. -->

## 📋 Environment

| Item | Value |
|---|---|
| **emoji-alpha-matting version** | <!-- run `pip show emoji-alpha-matting` --> |
| **Python version** | <!-- run `python --version` --> |
| **OS** | <!-- macOS 14.5 / Ubuntu 22.04 / Windows 11 / etc. --> |
| **Backend** | <!-- BiRefNet / rembg / BiRefNet-HR --> |
| **Device** | <!-- CPU / CUDA (which GPU?) / Apple Silicon (M1/M2/M3) --> |
| **Install method** | <!-- `pip install "emoji-alpha-matting[full]"` / from source / etc. --> |

## 🔄 Steps to Reproduce

1. <!-- First step -->
2. <!-- Second step -->
3. <!-- ... -->

```python
# Minimal code to reproduce (if applicable)
from emoji_alpha_matting import EmojiMatting

matting = EmojiMatting(tool="birefnet", padding=8)
emojis = matting.process(
    source="input.png",       # path to a problematic source if sharable
    output_dir="out",
)
```

```bash
# Or CLI command
emoji-matting input.png output/ --tool birefnet
```

## ✅ Expected Behavior

<!-- What you expected to happen. -->

## ❌ Actual Behavior

<!-- What actually happened. Include the full traceback if available. -->

```
Paste the full error output / traceback here.
```

## 📸 Screenshots / Output

<!-- If applicable, add screenshots or sample input/output images to help explain the problem.
     Drag and drop images directly into the comment box. -->

- **Input image:** <!-- attach input.png if you can share -->
- **Output images:** <!-- attach the broken outputs (emoji_*.png) -->

## 🧠 What I Already Tried

<!-- e.g. tried with `tool='rembg'` and it works / tried with smaller image / etc. -->

## 🔍 Additional Context

<!-- Anything else relevant: related issues, links to discussions, etc. -->

---

**Checklist:**
- [ ] I have searched [existing issues](https://github.com/Mibslee/emoji-alpha-matting/issues) and this is not a duplicate
- [ ] I have tested with the latest version
- [ ] I have provided the full traceback (if any)
- [ ] I have provided a minimal reproduction (if possible)
