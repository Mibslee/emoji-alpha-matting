"""emoji-alpha-matting — AI background removal for emoji sticker packs.

Skill naming convention:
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
]
