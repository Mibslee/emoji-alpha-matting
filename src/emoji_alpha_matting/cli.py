"""Command-line interface."""

import argparse
import sys

from . import __version__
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
  emoji-matting --version
  emoji-matting --list-tools
        """,
    )
    parser.add_argument('--version', action='version', version=f'emoji-matting {__version__}')
    parser.add_argument('--list-tools', action='store_true',
                        help='列出可用 backend + 安装状态')
    parser.add_argument('source', nargs='?', help='源图路径 (PNG/JPG)')
    parser.add_argument('output_dir', nargs='?', help='输出目录')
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

    # --list-tools: 打印 backend 状态后退出
    if args.list_tools:
        print(f"emoji-matting {__version__}\n")
        print("可用 backend:\n")
        for name, pkg, install_hint in [
            ('birefnet', 'transformers + torch + torchvision',
             'pip install "emoji-alpha-matting[birefnet]"'),
            ('rembg', 'rembg[cpu]',
             'pip install "emoji-alpha-matting[rembg]"'),
        ]:
            try:
                __import__(pkg.split(' + ')[0].split('[')[0])
                status = '✅ 已安装'
            except ImportError:
                status = '❌ 未安装'
            print(f"  {name:10s} {status:12s} → {install_hint}")
        print()
        return 0

    # --version 已经由 argparse 处理
    if not args.source or not args.output_dir:
        parser.error("需要 source 和 output_dir (或用 --version / --list-tools)")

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
