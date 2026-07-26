#!/usr/bin/env python3
import argparse
import glob
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEVICE_DIR = ROOT / "device"
BACKUP_SIZE = 0x400000


def run(command, check=True):
    print("+", " ".join(str(part) for part in command))
    return subprocess.run(command, check=check)


def require_module(name):
    result = subprocess.run(
        [sys.executable, "-c", f"import {name}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if result.returncode:
        raise SystemExit(
            f"缺少 {name}。请运行：python3 -m pip install esptool mpremote"
        )


def ports(_args):
    if sys.platform == "darwin":
        patterns = ("/dev/cu.usbmodem*", "/dev/cu.usbserial*")
    elif sys.platform.startswith("linux"):
        patterns = ("/dev/ttyACM*", "/dev/ttyUSB*")
    else:
        print("Windows 请在设备管理器中查看 COM 端口。")
        return

    found = []
    for pattern in patterns:
        found.extend(glob.glob(pattern))
    if not found:
        print("未发现候选串口。")
    for path in sorted(found):
        print(path)


def backup(args):
    require_module("esptool")
    target_dir = ROOT / "backups"
    target_dir.mkdir(exist_ok=True)
    target = target_dir / args.output
    if target.exists():
        raise SystemExit(f"备份文件已存在，不会覆盖：{target}")

    run(
        [
            sys.executable,
            "-m",
            "esptool",
            "--chip",
            "esp32",
            "--port",
            args.port,
            "--baud",
            str(args.baud),
            "--no-stub",
            "read_flash",
            "0",
            hex(BACKUP_SIZE),
            str(target),
        ]
    )
    size = target.stat().st_size
    if size != BACKUP_SIZE:
        raise SystemExit(f"备份大小错误：{size}，预期 {BACKUP_SIZE}")
    print(f"原厂固件已备份：{target}")


def flash(args):
    require_module("esptool")
    firmware = Path(args.firmware).resolve()
    if not firmware.is_file():
        raise SystemExit(f"找不到固件：{firmware}")

    if args.skip_backup:
        print("警告：按显式请求跳过原厂备份，现有设备数据将不可恢复。")
    else:
        backup = Path(args.backup).resolve()
        if not backup.is_file():
            raise SystemExit(
                "未找到原厂 4MB 备份，已取消烧录。请先运行：\n"
                "python3 scripts/device.py backup --port PORT\n"
                "如已明确放弃备份，可额外传入 --skip-backup。"
            )
        if backup.stat().st_size != BACKUP_SIZE:
            raise SystemExit(
                f"原厂备份大小错误：{backup}，"
                f"预期 {BACKUP_SIZE} 字节，实际 {backup.stat().st_size} 字节。"
            )

    connection = [
        sys.executable,
        "-m",
        "esptool",
        "--chip",
        "esp32",
        "--port",
        args.port,
        "--baud",
        str(args.baud),
    ]
    run(connection + ["erase_flash"])
    run(
        connection
        + ["--no-stub"]
        + [
            "write_flash",
            "--verify",
            "--no-progress",
            "--flash_mode",
            "dio",
            "--flash_size",
            "4MB",
            "--flash_freq",
            "40m",
            "0x1000",
            str(firmware),
        ]
    )


def _remote_path(path):
    return ":/" + path.relative_to(DEVICE_DIR).as_posix()


def _interrupt_to_repl(port):
    import serial

    connection = serial.Serial(port, 115200, timeout=0.05)
    try:
        connection.dtr = False
        connection.rts = False
        time.sleep(0.15)
        connection.reset_input_buffer()
        for _ in range(80):
            connection.write(b"\x03")
            connection.flush()
            time.sleep(0.05)
    finally:
        connection.close()


def _hard_reset(port):
    """Reset the ESP32 through the USB bridge without changing Flash."""
    run(
        [
            sys.executable,
            "-m",
            "esptool",
            "--chip",
            "esp32",
            "--port",
            port,
            "--baud",
            "115200",
            "--no-stub",
            "chip_id",
        ]
    )


def upload(args):
    require_module("mpremote")
    require_module("esptool")
    require_module("serial")

    directories = sorted(
        (
            path
            for path in DEVICE_DIR.rglob("*")
            if path.is_dir() and "__pycache__" not in path.parts
        ),
        key=lambda path: len(path.parts),
    )
    files = sorted(
        path
        for path in DEVICE_DIR.rglob("*")
        if path.is_file()
        and path.suffix == ".py"
        and "__pycache__" not in path.parts
    )

    _hard_reset(args.port)
    _interrupt_to_repl(args.port)

    remote_directories = tuple(
        "/" + path.relative_to(DEVICE_DIR).as_posix()
        for path in directories
    )
    mkdir_code = (
        "import os\nfor path in %r:\n try: os.mkdir(path)\n except OSError: pass"
        % (remote_directories,)
    )
    command = [
        sys.executable,
        "-m",
        "mpremote",
        "connect",
        args.port,
        "resume",
        "exec",
        mkdir_code,
    ]
    for path in files:
        command.extend(["+", "fs", "cp", str(path), _remote_path(path)])

    run(command)
    _hard_reset(args.port)
    print("上传完成，设备已通过硬件复位启动。")


def build_parser():
    parser = argparse.ArgumentParser(description="小喵掌机设备工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ports_parser = subparsers.add_parser("ports", help="列出候选串口")
    ports_parser.set_defaults(func=ports)

    backup_parser = subparsers.add_parser("backup", help="备份 4MB 原厂固件")
    backup_parser.add_argument("--port", required=True)
    backup_parser.add_argument("--baud", type=int, default=115200)
    backup_parser.add_argument(
        "--output",
        default="xiaomiao-factory-backup.bin",
    )
    backup_parser.set_defaults(func=backup)

    flash_parser = subparsers.add_parser("flash", help="烧录 MicroPython 固件")
    flash_parser.add_argument("--port", required=True)
    flash_parser.add_argument("--firmware", required=True)
    flash_parser.add_argument(
        "--backup",
        default=ROOT / "backups" / "xiaomiao-factory-backup.bin",
        help="已验证的 4MB 原厂备份路径（默认：backups/xiaomiao-factory-backup.bin）",
    )
    flash_parser.add_argument(
        "--skip-backup",
        action="store_true",
        help="明确放弃原厂备份后才允许使用；会导致现有设备数据不可恢复",
    )
    flash_parser.add_argument("--baud", type=int, default=115200)
    flash_parser.set_defaults(func=flash)

    upload_parser = subparsers.add_parser("upload", help="上传设备端代码")
    upload_parser.add_argument("--port", required=True)
    upload_parser.set_defaults(func=upload)
    return parser


def main():
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
