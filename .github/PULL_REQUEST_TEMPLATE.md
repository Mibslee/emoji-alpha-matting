## 📋 Description

<!-- A clear and concise description of what this PR does.
     Link the related issue: Fixes #123, Closes #456 -->

### 🎯 Type of Change

- [ ] 🐛 Bug fix (non-breaking change that fixes an issue)
- [ ] ✨ New feature (non-breaking change that adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to change)
- [ ] 📚 Documentation update
- [ ] ⚡ Performance improvement
- [ ] ♻️ Code refactor (no functional change)
- [ ] 🧪 Test improvement
- [ ] 🔧 Build / CI / tooling change

### 📖 Related Issues

<!-- Link issues with keywords so they auto-close on merge:
     Fixes #123
     Closes #456
     Related to #789 -->

## 🧪 Testing

### Test Coverage

- [ ] I have added tests that prove my fix/feature works
- [ ] New and existing unit tests pass locally (`pytest tests/ -v`)
- [ ] I have manually tested with real sticker pack images

### Test Details

```bash
# Commands you ran to test
pytest tests/ -v
emoji-matting my_test.png out/ --tool birefnet
```

**Test source image** (if applicable): <!-- describe or attach -->

## 📸 Before / After

<!-- For visual changes, attach before/after images. -->

| Before | After |
|---|---|
| (image) | (image) |

## ✅ Checklist

- [ ] My code follows the project's style guidelines (`black` + `isort`)
- [ ] I have performed a self-review of my code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have updated the documentation (README, docs/) accordingly
- [ ] My changes generate no new warnings
- [ ] I have added an entry to [CHANGELOG.md](CHANGELOG.md) under "Unreleased"
- [ ] Any dependent changes have been merged and published

## 🔄 Backward Compatibility

- [ ] This PR is **fully backward compatible**
- [ ] This PR introduces a breaking change (explain below)

<!-- If breaking change, describe the migration path: -->

## 📚 Documentation Impact

- [ ] No documentation changes needed
- [ ] README.md updated
- [ ] docs/ updated
- [ ] API docstring updated

## 🙏 Attribution

<!-- If you used AI assistance (Copilot, Claude, GPT, etc.), disclose it.
     This project was built with AI assistance; we believe in transparency. -->

- [ ] This PR used AI assistance: <!-- e.g. "Generated test cases with Claude" -->
- [ ] No AI assistance used

---

**By submitting this PR, I confirm:**
- [ ] I have read [CONTRIBUTING.md](CONTRIBUTING.md) and agree to follow the [Code of Conduct](.github/CODE_OF_CONDUCT.md)
- [ ] My contribution is licensed under the project's MIT License
