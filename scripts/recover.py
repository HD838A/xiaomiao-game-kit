#!/usr/bin/env python3
"""下载已验证固件、全擦写并上传小喵游戏系统。"""

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIRMWARE = ROOT / "firmware" / "ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin"


def run(command):
    print("+", " ".join(str(part) for part in command))
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(
        description="一键恢复小喵掌机：下载并校验固件、烧录、上传游戏系统"
    )
    parser.add_argument("--port", required=True, help="掌机串口，例如 /dev/cu.usbmodem2101")
    parser.add_argument(
        "--backup",
        default=ROOT / "backups" / "xiaomiao-factory-backup.bin",
        help="有效的 4MB 原厂备份路径",
    )
    parser.add_argument(
        "--skip-backup",
        action="store_true",
        help="仅在明确放弃原厂备份时使用；会全片擦除现有数据",
    )
    parser.add_argument("--baud", type=int, default=115200)
    args = parser.parse_args()

    if args.skip_backup:
        print("警告：已按显式请求跳过原厂备份；恢复会擦除设备现有数据。")
    else:
        print("将校验 4MB 原厂备份；缺失或大小不正确时会取消烧录。")

    run([sys.executable, ROOT / "scripts" / "download_firmware.py"])
    flash_command = [
        sys.executable,
        ROOT / "scripts" / "device.py",
        "flash",
        "--port",
        args.port,
        "--firmware",
        FIRMWARE,
        "--backup",
        args.backup,
        "--baud",
        str(args.baud),
    ]
    if args.skip_backup:
        flash_command.append("--skip-backup")
    run(flash_command)
    run([sys.executable, ROOT / "scripts" / "device.py", "upload", "--port", args.port])
    print("恢复完成。请在掌机上确认菜单和 HARDWARE TEST 的色块、六键、蜂鸣器。")


if __name__ == "__main__":
    main()
