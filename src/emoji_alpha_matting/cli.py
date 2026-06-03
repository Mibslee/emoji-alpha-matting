"""Command-line interface."""

import argparse
import sys

from .matting import EmojiMatting


def main():
    parser = argparse.ArgumentParser(
        description='从带棋盘格/纯色背景的源图抠出 12 个透明 PNG + 合成 750×400 横幅',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
示例:
  emoji-matting source.png out/
  emoji-matting source.png out/ --tool birefnet
  emoji-matting source.png out/ --padding 16 --banner-color "#FFB6C1"
        """,
    )
    parser.add_argument('source', help='源图路径 (PNG/JPG)')
    parser.add_argument('output_dir', help='输出目录')
    parser.add_argument(
        '--tool', default='birefnet',
        choices=['birefnet', 'rembg'],
        help='抠图工具 (默认 birefnet, 推荐)',
    )
    parser.add_argument(
        '--target-size', type=int, default=240,
        help='单图目标尺寸 (默认 240)',
    )
    parser.add_argument(
        '--padding', type=int, default=8,
        help='cat 距离画布边距像素 (默认 8, 推荐 4-16)',
    )
    parser.add_argument(
        '--banner-color', default='#FF8C00',
        help='横幅底色 (默认 #FF8C00 橙)',
    )
    parser.add_argument(
        '--no-banner', action='store_true',
        help='不生成 banner',
    )

    args = parser.parse_args()

    # 解析 banner 颜色
    banner_color = (255, 140, 0)
    if args.banner_color.startswith('#'):
        h = args.banner_color.lstrip('#')
        banner_color = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    matting = EmojiMatting(
        tool=args.tool,
        target_size=args.target_size,
        padding=args.padding,
        banner_color=banner_color,
    )
    matting.process(
        source=args.source,
        output_dir=args.output_dir,
        banner=not args.no_banner,
    )


if __name__ == '__main__':
    main()
