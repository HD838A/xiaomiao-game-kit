#!/usr/bin/env python3
import hashlib
from pathlib import Path
from urllib.request import urlopen


URL = "https://www.micropython.org/resources/firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin"
SHA256 = "cd6b90b2c0874c0361a632f0f540e8efdcfbcf8ef72103369295b0e92fee8b55"
ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "firmware" / "ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin"


def main():
    print(f"下载：{URL}")
    with urlopen(URL) as response:
        data = response.read()

    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise SystemExit(
            "固件 SHA-256 不匹配；上游文件可能已经更新。\n"
            f"预期：{SHA256}\n实际：{digest}"
        )

    TARGET.write_bytes(data)
    print(f"已保存：{TARGET}")
    print(f"大小：{len(data)} 字节")
    print(f"SHA-256：{digest}")


if __name__ == "__main__":
    main()
