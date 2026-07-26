# Firmware

仓库只提交一份已实机验证的官方固件：

```text
ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

其 SHA-256 固定为下文所列的值，`scripts/download_firmware.py` 会重新下载并校验它。其他固件二进制和任何原厂备份不进入 Git。

运行：

```bash
python3 scripts/download_firmware.py
```

默认从 MicroPython 官方发布地址下载：

```text
ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

预期 SHA-256：

```text
cd6b90b2c0874c0361a632f0f540e8efdcfbcf8ef72103369295b0e92fee8b55
```

此镜像整体烧录到 ESP32 Flash 的 `0x1000`。

恢复掌机时优先使用项目根目录的一键命令：

```bash
python3 scripts/recover.py --port PORT
```
