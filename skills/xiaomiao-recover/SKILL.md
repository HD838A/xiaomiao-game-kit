---
name: xiaomiao-recover
description: 恢复学而思 ESP32 小喵掌机（ESP32-WROVER-B、4MB Flash、ST7735 160×128）的已验证 MicroPython 与小游戏系统。用户提到小喵掌机刷机、白屏、恢复游戏菜单、重新烧录、固件/分区不兼容、连接 `/dev/cu.usbmodem*` 或希望一键恢复时使用。
---

# 小喵掌机恢复

在项目根目录使用 `scripts/recover.py` 一键恢复，或在需要排障时使用 `scripts/device.py` 与 `scripts/download_firmware.py` 分步操作。目标硬件固定为 4MB Flash 的 ESP32-WROVER-B 小喵掌机。

## 安全边界

- 在任何擦除或烧录前提醒用户：原厂 4MB Flash 备份能用于恢复，且该流程会全片擦除 Flash。
- 默认要求已有有效备份；仅当用户明确表示放弃备份时，才在恢复或 `flash` 命令中加入 `--skip-backup`。
- 先运行 `python3 scripts/device.py ports`，只对确定的唯一 `/dev/cu.usbmodem*`（或 Linux 对应串口）操作。
- 项目仅允许提交已实机验证、固定 SHA-256 的 `firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin`；不提交其他固件二进制、原厂备份、密钥或 Wi-Fi 密码。

## 已验证恢复流程

1. 在项目根目录安装或检查工具：`python3 -m pip install esptool mpremote`。
2. 运行一键恢复：

   ```bash
   python3 scripts/recover.py --port PORT
   ```

   用户明确放弃备份时才追加 `--skip-backup`。脚本会下载并 SHA-256 校验官方标准 SPIRAM 固件 `ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin`，完整擦除 4MB Flash、写入并校验固件，再上传全部游戏代码。

3. 显示初始化基线：`device/xiaomiao/drivers/st7735.py` 必须把 GPIO19 配置为输出，并在 `_init_panel()` 的软件复位前执行 `高 50ms → 低 50ms → 高 150ms` 的硬复位脉冲。这是本机已实测消除白屏的必要配置；当前项目未实现 TF 卡，未来接入 TF 时必须重新设计该共享引脚的所有权并重新完成整机验收。

4. 验收：运行 `python3 -m unittest discover -s tests -v`；掌机上进入 `HARDWARE TEST`，确认菜单、色块、六键和蜂鸣器。特别确认 Left：GPIO27 必须以 `Pin.IN, Pin.PULL_UP` 初始化，输入层以低电平判定按下。不要把“上传成功”或“串口无异常”视为屏幕已修复：必须由用户确认菜单和色块确实可见。

## 必须避免的错误路径

- 不使用 `ESP32_SPIRAM_1.24_SDCARDST7735.bin`：其分区表要求 8MB Flash，会在 4MB 设备上报分区超出芯片容量并反复重启。
- 不使用 `lvgl9.3_mpy_ESP32_GENERIC_SPIRAM_4MB_st7735.bin` 搭配当前项目：它使用 `machine.SPI.Bus`/`lcd_bus`，而本项目使用标准 `machine.SPI(2, ...)` 与 FrameBuffer，会报 `TypeError: can't create 'SPI' instances`。
- 固件切换后若看到 `filesystem appears to be corrupted`，说明旧文件系统仍在；执行全片擦除后重新烧录，不要只覆盖固件分区。

## 故障定位

- 找不到串口：确认顶部 Micro-USB 数据口、数据线、`ON` 开关和直连电脑。
- 白屏：先读取串口启动日志。若创建 SPI 报错，确认刷入的是官方标准 SPIRAM 固件。若日志没有异常而面板仍白，恢复 GPIO19 的 `高 50ms → 低 50ms → 高 150ms` 硬复位，之后再软件复位；本机曾出现固件、上传和串口均正常但 LCD 白屏，该顺序已实测恢复菜单显示。
- `mpremote` 无法进入 raw REPL：用 `esptool ... --no-stub chip_id` 硬复位，连续发送 Ctrl-C 中断 `main.py`，再用 `mpremote connect PORT resume`；项目的 `upload` 子命令已自动执行该流程。
- Left 无法按下或状态不稳定：检查 GPIO27 是否遗漏 `Pin.PULL_UP`；缺失会使低电平有效的按键输入浮空。

### 白屏且 REPL 无响应：先做无擦除唤醒

如果白屏同时出现 `mpremote ... resume` 无法进入 raw REPL，不要仅凭这一次失败就判定固件损坏或立刻重刷。先对已确认的唯一串口执行下面这一组**非破坏性**操作：

1. 运行 `python3 -m esptool --chip esp32 --port PORT --baud 115200 --no-stub chip_id`，让 esptool 在结束时通过 RTS 执行硬复位。
2. 以 115200 波特率打开串口，连续约 80 次发送 Ctrl-C（`0x03`，每次间隔约 50ms），中断可能卡在 `main.py` 中的启动程序。
3. 再尝试 `python3 -m mpremote connect PORT resume exec "import os; print(os.listdir())"`；若仍失败，可运行 `esptool ... flash_id` 进行只读 Flash 检查，它同样会在结束时执行一次硬复位。
4. 请用户确认菜单或 `HARDWARE TEST` 的色块是否已经恢复显示，再决定是否需要继续排障。

2026-07-26 的一次实机案例中，设备在上传后白屏且多次无法进入 raw REPL；执行上述硬复位、连续 Ctrl-C 与只读 Flash 检查后，屏幕恢复。由于显示恢复发生在这些命令之间、没有逐条操作后的可见状态记录，不能归因于其中某一条命令；后续应把这套序列作为一个整体优先尝试。该序列不会擦除或写入 Flash。

### 上传完成后必须硬件复位

本机的显示面板在 `mpremote ... + reset` 触发的 MicroPython 软重启后曾间歇性白屏，而 esptool 结束时由 USB 桥接器触发的硬件复位可以恢复显示。因此 `scripts/device.py upload` 上传完所有 `.py` 文件后，**不得**以 `mpremote + reset` 作为最终启动方式；应关闭 mpremote 连接后执行一次 `esptool --no-stub chip_id`，利用其结束时的硬件复位启动菜单。这个命令只读取芯片信息，不会擦除或写入 Flash。
