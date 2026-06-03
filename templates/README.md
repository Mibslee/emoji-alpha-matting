# Skill Template — v1

This directory contains the **reusable templates** for skill projects.
**Do not modify these files when building emoji-alpha-matting.**

## Files

| File | Purpose |
|---|---|
| `SKILL_TAXONOMY.yaml` | Canonical skill metadata schema |
| `pyproject.template.toml` | Standard pyproject.toml for any skill |
| `docs_structure.md` | Required sections for any skill's docs/ |
| `README_SECTIONS.md` | Required sections for any skill's README |
| `CONTRIBUTING.template.md` | Standard contributor guide |
| `.github/` | Standard CI + community files |

## How to use

```bash
# When starting a new project:
cp -r templates/* ../new-skill/
# Then customize placeholders
```

## Versioning

`TEMPLATE_VERSION = "1.0"` — bump when adding new mandatory fields/sections.
