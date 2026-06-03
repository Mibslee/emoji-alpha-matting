# 🛠️ Contributing to emoji-alpha-matting

> This guide is for developers who want to **contribute code** to emoji-alpha-matting. For general "how to use" questions, see [GETTING_STARTED.md](GETTING_STARTED.md) and [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 📑 Table of Contents

1. [Code of Conduct](#-code-of-conduct)
2. [Architecture Overview](#-architecture-overview)
3. [Development Setup](#-development-setup)
4. [Running Tests](#-running-tests)
5. [Code Style](#-code-style)
6. [Pull Request Workflow](#-pull-request-workflow)
7. [Release Process](#-release-process)
8. [Maintainer Notes](#-maintainer-notes)

---

## 🤝 Code of Conduct

By participating, you agree to uphold our [Code of Conduct](.github/CODE_OF_CONDUCT.md). Be kind, be respectful, be technical.

---

## 🏗 Architecture Overview

```
emoji-alpha-matting/
├── src/emoji_alpha_matting/
│   ├── __init__.py          # Public API: EmojiMatting, MattingConfig
│   ├── core.py              # Alpha matting algorithm (shape mask, hole detection)
│   ├── backends.py          # AI backend dispatcher (BiRefNet, rembg)
│   ├── matting.py           # EmojiMatting class — orchestrates the pipeline
│   └── cli.py               # `emoji-matting` CLI entry point
├── tests/                   # pytest tests (smoke + integration)
├── docs/                    # User-facing documentation
└── pyproject.toml           # Package metadata + dependencies
```

### Data flow

```
[Source Image (PIL.Image)]
        ↓
[Backend.get_alpha()]  →  Grayscale alpha mask (numpy.uint8 0-255)
        ↓
[core.find_cats()]     →  List of bounding boxes (one per emoji)
        ↓
[core.binarize()]      →  Binary alpha (0 or 255, no feathering)
        ↓
[core.fill_holes()]    →  Solid shapes, no transparent holes
        ↓
[core.crop_fit()]      →  Per-emoji 240×240 with padding
        ↓
[core.make_banner()]   →  Composite into 750×400 banner
        ↓
[Output: 12× RGBA PNGs + 1× banner.jpg]
```

### Key design decisions

| Decision | Rationale |
|---|---|
| **Pluggable backends** | Users choose speed (rembg) vs quality (BiRefNet) vs license compatibility |
| **Strict binarization** | Cleaner output for stickers (no fuzzy edges that look bad on solid backgrounds) |
| **No internal state in CLI** | Each `emoji-matting` call is stateless — easy to parallelize |
| **Pure NumPy + SciPy + PIL** | No GPU-only dependencies in the core; backends bring their own |

---

## 💻 Development Setup

### Prerequisites

- Python 3.11+
- Git 2.30+
- (Optional) CUDA-capable GPU for BiRefNet testing
- (Optional) Apple Silicon Mac for MPS testing

### Clone + install

```bash
git clone https://github.com/Mibslee/emoji-alpha-matting.git
cd emoji-alpha-matting

# Create venv
python3 -m venv .venv
source .venv/bin/activate

# Install with all extras (dev + full)
pip install -e ".[dev,full]"

# Verify
pytest --version
black --version
ruff --version
```

### What gets installed

| Extra | Includes |
|---|---|
| `dev` | `pytest`, `pytest-cov`, `black`, `ruff`, `mypy`, `hypothesis`, `tox` |
| `full` | `transformers`, `torch` (for BiRefNet backend) |
| (no extra) | `numpy`, `scipy`, `pillow`, `click`, `rich` (core only) |

---

## 🧪 Running Tests

### Quick smoke test

```bash
pytest tests/ -v
# 5 passed in 12.34s
```

### With coverage

```bash
pytest tests/ --cov=emoji_alpha_matting --cov-report=term-missing

# Output:
# Name                              Stmts   Miss  Cover
# -----------------------------------------------------
# src/emoji_alpha_matting/__init__.py     5      0   100%
# src/emoji_alpha_matting/core.py       180     12    93%
# ...
# -----------------------------------------------------
# TOTAL                                 350     28    92%
```

### Run a specific test

```bash
# By name pattern
pytest tests/ -k "binarize"

# By file
pytest tests/test_core.py -v

# Stop on first failure
pytest tests/ -x
```

### Test categories

| Test file | What it tests | Run with |
|---|---|---|
| `tests/test_smoke.py` | Basic import + happy path | `pytest tests/test_smoke.py` |
| `tests/test_core.py` | Algorithm correctness (unit) | `pytest tests/test_core.py` |
| `tests/test_integration.py` | End-to-end with real images | `pytest tests/test_integration.py` |
| `tests/test_backends.py` | Backend dispatch (mocked) | `pytest tests/test_backends.py` |

### Adding a new test

```python
# tests/test_core.py
import numpy as np
from emoji_alpha_matting.core import binarize

def test_binarize_clean_alpha():
    """Pure 0/255 alpha should remain unchanged."""
    alpha = np.array([[0, 255], [128, 200]], dtype=np.uint8)
    result = binarize(alpha, threshold=128)
    expected = np.array([[0, 255], [0, 255]], dtype=np.uint8)
    np.testing.assert_array_equal(result, expected)

def test_binarize_threshold_sensitivity():
    """Threshold should control the cutoff."""
    alpha = np.full((10, 10), 127, dtype=np.uint8)
    assert binarize(alpha, threshold=128).sum() == 0   # all below threshold
    assert binarize(alpha, threshold=127).sum() == 255 * 100  # all above
```

---

## 🎨 Code Style

### Formatter: `black`

```bash
# Check
black --check src/ tests/

# Auto-fix
black src/ tests/
```

Config in `pyproject.toml`:
```toml
[tool.black]
line-length = 100
target-version = ["py311", "py312", "py313"]
```

### Linter: `ruff`

```bash
ruff check src/ tests/
ruff check --fix src/ tests/
```

### Type checker: `mypy`

```bash
mypy src/emoji_alpha_matting/

# Strict mode (recommended for new code)
mypy --strict src/emoji_alpha_matting/core.py
```

### Docstring style: Google

```python
def find_cats(alpha: np.ndarray, connectivity: int = 2) -> list[BBox]:
    """Find all connected emoji regions in an alpha mask.

    Uses scipy.ndimage.label to identify connected components, then
    computes the bounding box of each. Filters out regions smaller
    than min_area.

    Args:
        alpha: Binary alpha mask (uint8, 0 = background, 255 = foreground).
        connectivity: 1 for 4-connectivity, 2 for 8-connectivity.
            Default is 2 (8-conn) which is more permissive.

    Returns:
        List of (x1, y1, x2, y2) bounding boxes, sorted top-to-bottom,
        left-to-right.

    Raises:
        ValueError: If alpha is not 2D or not uint8.

    Example:
        >>> alpha = np.zeros((100, 100), dtype=np.uint8)
        >>> alpha[10:30, 10:30] = 255
        >>> find_cats(alpha)
        [(10, 10, 29, 29)]
    """
```

### Pre-commit hooks (optional but recommended)

```bash
pip install pre-commit
pre-commit install

# Run manually
pre-commit run --all-files
```

`.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.4.0
    hooks:
      - id: black
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.5.0
    hooks:
      - id: ruff
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.10.0
    hooks:
      - id: mypy
```

---

## 🔄 Pull Request Workflow

### 1. Fork + branch

```bash
# Fork the repo on GitHub, then:
git remote add upstream https://github.com/Mibslee/emoji-alpha-matting.git
git fetch upstream
git checkout -b feature/my-cool-feature main
```

### 2. Make your changes

```bash
# Edit code
vim src/emoji_alpha_matting/core.py

# Add tests
vim tests/test_core.py

# Run tests iteratively
pytest tests/test_core.py -x

# Format + lint
black src/ tests/
ruff check --fix src/ tests/

# Update CHANGELOG.md
vim CHANGELOG.md
```

### 3. Commit

We use [Conventional Commits](https://www.conventionalcommits.org/):

```bash
git add -A
git commit -m "feat: add batch processing for 100+ stickers"
# or
git commit -m "fix: binarize threshold off-by-one for alpha=128"
# or
git commit -m "docs: clarify padding parameter in README"
# or
git commit -m "perf: cache BiRefNet model across process() calls"
# or
git commit -m "test: add property-based test for binarize"
```

### 4. Push + open PR

```bash
git push origin feature/my-cool-feature
gh pr create --title "feat: add batch processing" --body-file .github/PULL_REQUEST_TEMPLATE.md
```

### 5. Wait for CI

CI runs:
- ✅ pytest on Ubuntu + macOS × Python 3.11, 3.12, 3.13
- ✅ black --check
- ✅ ruff check
- ✅ mypy (lenient mode for now)
- ✅ License header check (any new files)

If CI fails, fix and push — the PR auto-updates.

### 6. Address review feedback

```bash
# Reviewer asks for a change
git add -A
git commit -m "refactor: address review feedback on batch API"
git push
```

### 7. Merge

A maintainer will merge your PR once:
- [x] All CI checks pass
- [x] At least 1 approving review
- [x] No unresolved review comments
- [x] Up-to-date with main

---

## 🚀 Release Process

We use [Semantic Versioning](https://semver.org/) and [Release Please](https://github.com/googleapis/release-please).

### Versioning rules

- **MAJOR** (1.0 → 2.0): Breaking API changes
- **MINOR** (1.0 → 1.1): New features, backward compatible
- **PATCH** (1.0.0 → 1.0.1): Bug fixes, backward compatible

### Release checklist (maintainer only)

1. [ ] Update `CHANGELOG.md` with all changes since last release
2. [ ] Bump version in `pyproject.toml`
3. [ ] Tag: `git tag -a v1.1.0 -m "Release 1.1.0"`
4. [ ] Push tag: `git push upstream v1.1.0`
5. [ ] GitHub Action auto-builds + publishes to PyPI
6. [ ] Manually draft GitHub Release with release notes
7. [ ] Announce on Twitter / Discord / etc.

---

## 🔧 Maintainer Notes

### Repository secrets (GitHub repo settings → Secrets)

| Secret | Used for |
|---|---|
| `PYPI_TOKEN` | Auto-publish to PyPI on tag |
| `CODECOV_TOKEN` | Coverage reporting |

### Local PyPI test release

```bash
# Build
python -m build

# Upload to TestPyPI first
twine upload --repository testpypi dist/*

# Verify
pip install --index-url https://test.pypi.org/simple/ emoji-alpha-matting

# Then real PyPI
twine upload dist/*
```

### Updating the BiRefNet model version

When Zheng Peng et al. release a new BiRefNet model:

1. Update `backends.py` `BIREFNET_REVISION = "..."`
2. Test on the canonical 2048×1536 cat image
3. Update benchmark in README.md
4. Note in CHANGELOG.md

### Adding a new backend

1. Create a function `get_alpha_<name>(img: PIL.Image) -> np.ndarray` in `backends.py`
2. Add it to the `BACKENDS` dict
3. Add CLI flag in `cli.py`
4. Add benchmark in README.md
5. Add tests in `tests/test_backends.py`

---

## 🙏 Recognition

Contributors are listed in [README.md](../README.md#-acknowledgments) under the "Acknowledgments" section. Significant contributors may be added to the `AUTHORS` file (we'll create it when needed).

---

**Welcome to the project! 🎉** Your contributions — whether bug reports, feature requests, documentation improvements, or code — are what make open source great.
