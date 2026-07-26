# Project Instructions

- 默认使用中文文档和回复，代码标识符使用英文。
- 目标硬件固定为学而思 ESP32 小喵掌机（ESP32-WROVER-B、4MB Flash、ST7735 160×128）。
- 保持 `device/games/*_logic.py` 可在 CPython 下运行，不得依赖 `machine`、`framebuf` 或其他 MicroPython 专属模块。
- 新游戏通过 `device/games/catalog.py` 注册，并实现 `run(board)`。
- B 键是所有游戏的统一返回键；A 键是主要动作键。
- 修改后至少运行 `python3 -m unittest discover -s tests -v`。
- 烧录前必须提醒用户备份原厂 4MB Flash。
- 仅允许提交已实机验证、由 `scripts/download_firmware.py` 固定 URL 与 SHA-256 校验的 `firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin`；不提交其他固件二进制、ROM、API 密钥、Wi-Fi 密码或设备备份。

## 新任务检查点

- 每次开始新的用户任务、且在修改任何文件前，先运行 `git status --short` 检查上一任务是否留下改动。
- 若工作区有改动且其范围明确属于上一任务：先检查 diff、运行与其相称的验证（至少遵循本文件的测试要求）、只暂存相关文件并创建一个独立的本地提交，然后才开始新任务。
- 若工作区干净，不创建空提交；若改动来源或范围不明确，不得擅自提交，应先向用户确认。
- 此检查点只创建本地 commit；除非用户明确要求，不推送、不创建 PR，也不修改远程仓库。
