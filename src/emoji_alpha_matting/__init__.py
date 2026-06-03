"""ShaneStudio Skills — emoji-alpha-matting (v1)

This is the first skill in the ShaneStudio open-source skill series.
See docs/SHANE_STUDIO_SKILLS_ROADMAP.md for the full vision.

Skill naming convention (for cross-skill composition):
- emoji_alpha_matting.EmojiMatting  (Python class)
- emoji_alpha_matting.MattingConfig  (Python config)
- emoji-matting  (CLI command)
- emoji-alpha-matting  (PyPI package)
- Mibslee/emoji-alpha-matting  (GitHub repo)
- shane-emoji-matting  (Hermes skill)
"""

from .core import (
    is_hole_bg_color,
    find_cats,
    smart_fill_holes,
    extract_cat,
    validate_image,
    make_banner,
    add_white_outline,
    add_drop_shadow,
)
from .backends import get_alpha
from .matting import EmojiMatting, MattingConfig

# Series metadata (used by future cross-skill tooling)
SHANE_STUDIO_SKILL = {
    "id": "emoji-alpha-matting",
    "series": "shane-studio-skills",
    "version": "1.0.0",
    "position": 1,  # First in the series
    "composes_with": [
        # Skills that can use this one
        "shane-wechat-emoji-studio",  # v2
        "shane-image-bg-replacer",    # v3
    ],
    "composed_by": [],  # This skill does not depend on other ShaneStudio skills (yet)
    "schema_version": "1.0",
}

__version__ = "1.0.0"
__all__ = [
    # Main API
    "EmojiMatting",
    "MattingConfig",
    # Backends
    "get_alpha",
    # Core (advanced — for plugin authors and custom pipelines)
    "is_hole_bg_color",
    "find_cats",
    "smart_fill_holes",
    "extract_cat",
    "validate_image",
    "make_banner",
    # Post-processing
    "add_white_outline",
    "add_drop_shadow",
    # Series metadata
    "SHANE_STUDIO_SKILL",
]
