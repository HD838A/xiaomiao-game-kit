# Project Instructions

- 默认使用中文文档和回复，代码标识符使用英文。
- 目标硬件固定为学而思 ESP32 小喵掌机（ESP32-WROVER-B、4MB Flash、ST7735 160×128）。
- 保持 `device/games/*_logic.py` 可在 CPython 下运行，不得依赖 `machine`、`framebuf` 或其他 MicroPython 专属模块。
- 新游戏通过 `device/games/catalog.py` 注册，并实现 `run(board)`。
- B 键是所有游戏的统一返回键；A 键是主要动作键。
- 修改后至少运行 `python3 -m unittest discover -s tests -v`。
- 烧录前必须提醒用户备份原厂 4MB Flash。
- 仅允许提交已实机验证、由 `scripts/download_firmware.py` 固定 URL 与 SHA-256 校验的 `firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin`；不提交其他固件二进制、ROM、API 密钥、Wi-Fi 密码或设备备份。
