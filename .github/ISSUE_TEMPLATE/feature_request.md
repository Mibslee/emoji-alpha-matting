---
name: 💡 Feature Request
about: Suggest an idea for emoji-alpha-matting
title: '[FEATURE] '
labels: enhancement, needs-triage
assignees: ''
---

## 💡 Feature Summary

<!-- A clear and concise one-line description of the feature. -->

## 🎯 Problem / Motivation

<!-- What problem does this solve? Why is it needed?
     e.g. "When making sticker packs for WeChat, I need to process 100 source images
     at once but the CLI only supports single files." -->

## 📖 Proposed Solution

<!-- Describe how you'd like this to work.
     Include CLI flags, Python API, or any UX changes. -->

```bash
# Example CLI
emoji-matting --batch sources/*.png output/ --concurrency 4
```

```python
# Example Python API
from emoji_alpha_matting import EmojiMatting, batch_process

matting = EmojiMatting(tool="birefnet")
batch_process(matting, sources=["a.png", "b.png"], output_dir="out/", concurrency=4)
```

## 🔄 Alternatives Considered

<!-- What other approaches did you consider? Why is the proposed one better? -->

## 🖼️ Mockups / Examples

<!-- Optional: ASCII art, screenshot, link to example source image, etc. -->

## 📊 Impact

<!--
- **Who benefits?** (sticker pack artists / emoji designers / integrators / ...)
- **Effort estimate:** (small / medium / large)
- **Risk:** (low / medium / high — e.g. would it break backward compatibility?)
-->

## 🗺 Roadmap Alignment

<!-- Check if this matches a planned Roadmap item. -->
- [ ] Aligns with v1.1 (multi-source grid detection)
- [ ] Aligns with v1.2 (batch processing)
- [ ] Aligns with v1.3 (Gradio WebUI)
- [ ] Aligns with v1.4 (ONNX export)
- [ ] Aligns with v2.0 (real-time GPU mode)
- [ ] Aligns with v2.1 (diffusion-based matting)
- [ ] Not in current roadmap — new direction

## 🤝 Contribution

- [ ] I'm willing to submit a PR for this feature
- [ ] I need help implementing it
- [ ] Just a suggestion, not implementing

---

**Checklist:**
- [ ] I have searched [existing feature requests](https://github.com/Mibslee/emoji-alpha-matting/issues?q=is%3Aissue+label%3Aenhancement) and this is not a duplicate
- [ ] I have clearly described the use case
