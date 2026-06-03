# How to Contribute

## Setup

```bash
git clone https://github.com/yourname/emoji-alpha-matting
cd emoji-alpha-matting
python -m pip install -e ".[full,test]"
```

## Run tests

```bash
pytest tests/ -v
```

Tests use synthetic data (no model download needed) — fast.

## Run on real images

```bash
# Download BiRefNet (754MB, first time)
python -c "from transformers import AutoModelForImageSegmentation; AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet', trust_remote_code=True)"

# Process
python -m emoji_alpha_matting.cli your_image.png output_dir --tool birefnet
```

## Adding a new matting tool

1. Add a `get_alpha_<name>` function in `src/emoji_alpha_matting/backends.py`
2. Register it in the `get_alpha` dispatch function
3. Add a test in `tests/test_smoke.py`
4. Update README tool comparison table

## Style

- Type hints everywhere
- Docstrings on all public functions
- Run `pytest` before PR
- No hardcoded paths

## License

By contributing, you agree your contributions will be MIT-licensed.
