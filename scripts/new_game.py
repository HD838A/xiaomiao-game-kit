#!/usr/bin/env python3
import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GAMES_DIR = ROOT / "device" / "games"
CATALOG = GAMES_DIR / "catalog.py"
TEMPLATE = GAMES_DIR / "template.py"


def main():
    parser = argparse.ArgumentParser(description="创建并注册一个小喵游戏")
    parser.add_argument("name", help="模块名，例如 pong")
    parser.add_argument("title", help='菜单标题，例如 "PONG"')
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9_]*", args.name):
        raise SystemExit("模块名只能使用小写字母、数字和下划线，并以字母开头。")

    target = GAMES_DIR / f"{args.name}.py"
    if target.exists():
        raise SystemExit(f"文件已存在，不会覆盖：{target}")

    catalog_text = CATALOG.read_text(encoding="utf-8")
    module = f"games.{args.name}"
    if module in catalog_text:
        raise SystemExit(f"游戏已经注册：{module}")

    marker = "GAMES = [\n"
    if marker not in catalog_text:
        raise SystemExit("无法识别 catalog.py 格式。")

    target.write_text(TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    entry = f'    ("{args.title}", "{module}"),\n'
    catalog_text = catalog_text.replace(marker, marker + entry, 1)
    CATALOG.write_text(catalog_text, encoding="utf-8")

    print(f"已创建：{target}")
    print(f"已注册：{args.title} -> {module}")
    print("下一步：编辑游戏文件，然后运行 device.py upload。")


if __name__ == "__main__":
    main()
