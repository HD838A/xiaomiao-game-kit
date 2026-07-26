# 从 0 到 1：连接、刷机和开发第一个游戏

这份指南默认使用 macOS。Windows 和 Linux 的差异主要是串口名称。

## 1. 需要准备什么

- 学而思 ESP32 小喵掌机
- 一根支持数据传输的 Micro-USB 数据线
- 电脑
- 可选：USB-C 转 USB-A 转接器
- 可选：FAT32 格式的 MicroSD/TF 卡

入门阶段不需要：

- USB-TTL 串口模块
- J-Link
- 面包板
- 焊接工具
- ESP-IDF 编译环境

板上的 GD32F350 会把电脑 USB 转成 ESP32 UART，并控制 ESP32 的自动下载和复位。

## 2. 硬件怎么连接

1. 把掌机电源开关拨到 `ON`。
2. 将 Micro-USB 数据线插入掌机顶部的数据口。
3. 数据线另一端连接电脑，尽量直连，不使用无供电 USB Hub。
4. 等待 3～5 秒。

这是唯一必需的硬件连接。不要把线接到底部 GPIO 扩展口。

如果插线后只能充电、电脑没有串口，最常见原因是使用了“只能充电”的 USB 线。

## 3. 打开终端并进入项目

```bash
cd /path/to/xiaomiao-game-kit
```

安装工具：

```bash
python3 -m pip install esptool mpremote
```

如果系统 Python 不允许安装，可使用虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install esptool mpremote
```

## 4. 确认电脑识别设备

```bash
python3 scripts/device.py ports
```

macOS 通常显示：

```text
/dev/cu.usbmodem2101
```

Linux 通常是：

```text
/dev/ttyACM0
```

Windows 通常是：

```text
COM8
```

后续命令中的 `PORT` 都替换成这个值。

### 没有串口怎么办

依次尝试：

1. 换一根确认能传文件的 Micro-USB 数据线。
2. 换电脑 USB 口，避免无供电 Hub。
3. 关闭串口监视器、Arduino IDE、Thonny 等可能占用串口的软件。
4. 拔线，关闭掌机，等待 5 秒，重新开机并插线。
5. 按一次掌机正面底部的 RST/维护按钮。

正常情况下不需要按键组合进入下载模式，GD32 会自动控制 ESP32 的 IO0 和复位。

## 5. 必须先备份原厂固件

```bash
python3 scripts/device.py backup --port PORT
```

例如：

```bash
python3 scripts/device.py backup --port /dev/cu.usbmodem2101
```

完成后得到：

```text
backups/xiaomiao-factory-backup.bin
```

文件大小必须是：

```text
4194304
```

把它复制到另一个安全位置。它是恢复机器出厂状态最重要的文件。

备份可能需要几分钟。脚本使用 `--no-stub`，用于规避部分批次 GD32 USB CDC 长时间传输不稳定的问题。

## 6. 下载官方 MicroPython 固件

```bash
python3 scripts/download_firmware.py
```

脚本会：

1. 从 MicroPython 官方发布地址下载 ESP32 SPIRAM 固件。
2. 校验 SHA-256。
3. 保存到 `firmware/`。

## 7. 烧录一次 MicroPython

```bash
python3 scripts/device.py flash \
  --port PORT \
  --firmware firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

例如：

```bash
python3 scripts/device.py flash \
  --port /dev/cu.usbmodem2101 \
  --firmware firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

这个步骤只需要做一次。以后开发新游戏只上传 `.py` 文件，不需要重复刷固件。

### 后续需要完整恢复时

确认串口后，一条命令会下载并校验固件、全片擦写、写入固件并上传游戏系统：

```bash
python3 scripts/recover.py --port PORT
```

默认会校验原厂 4MB 备份。只有明确放弃备份时，才能追加 `--skip-backup`；这会永久清除掌机现有数据。

## 8. 上传游戏系统

```bash
python3 scripts/device.py upload --port PORT
```

设备重启后会出现：

```text
XIAOMIAO GAMES
> HARDWARE TEST
  SNAKE
  BREAKOUT
```

操作：

- 上/下：选择
- A：进入
- B：返回

先运行 `HARDWARE TEST`：

- 顶部应显示红、绿、蓝、黄、青五个色块。
- 按下六个按键时，对应文字应变黄。
- 按 A 应听到蜂鸣器。
- 按 B 返回菜单。

如果红蓝互换，说明当前屏幕批次使用 BGR 顺序，需要调整 `device/xiaomiao/drivers/st7735.py` 的 MADCTL 配置。

## 9. 创建第一个自己的游戏

运行：

```bash
python3 scripts/new_game.py my_game "MY GAME"
```

将自动完成：

- 创建 `device/games/my_game.py`
- 把游戏注册到启动器菜单

模板已经实现：

- 方向键移动方块
- A 键切换颜色并发声
- B 键返回
- 约 30 FPS 游戏循环

现在编辑：

```text
device/games/my_game.py
```

修改后重新上传：

```bash
python3 scripts/device.py upload --port PORT
```

这就是日常开发循环：

```text
编辑 Python → 上传 → 自动重启 → 实机测试
```

不再烧写 MicroPython 固件。

## 10. 推荐的游戏开发顺序

1. 移动一个方块
2. 接住下落物
3. 贪吃蛇
4. 打砖块
5. 俄罗斯方块
6. 加启动画面和最高分
7. 最后再接入 TF 卡资源与存档

## 11. 如何恢复原厂固件

确认备份文件大小为 4MB 后：

```bash
python3 -m esptool \
  --chip esp32 \
  --port PORT \
  --baud 115200 \
  --no-stub \
  write_flash 0x0 backups/xiaomiao-factory-backup.bin
```

恢复时写入偏移是 `0x0`，因为备份是整片 Flash 镜像。

## 12. 常见问题

### `Failed to connect`

- 确认电源开关为 ON。
- 换数据线。
- 关闭占用串口的软件。
- 拔插 USB 后重试。
- 按一次 RST 后立即重试。

### 传输约 20～30 秒后断开

- 保留脚本中的 `--no-stub`。
- 使用 `115200` 波特率。
- 不使用 USB Hub。

### 烧录完成但白屏

- 先运行上传命令；固件本身可能只启动空白 MicroPython。
- 检查是否把固件写到了 `0x1000`，并使用官方标准 SPIRAM 固件。
- 检查上传的 `main.py` 是否在设备根目录。
- 确认 `st7735.py` 在软件复位前对 GPIO19 执行 `高 50ms → 低 50ms → 高 150ms` 硬复位；这是本机已验证的必要步骤。
- 串口正常不代表 LCD 正常；实际确认菜单和 `HARDWARE TEST` 的色块可见。

### 屏幕花屏

- 把 SPI 频率从 `20_000_000` 降到 `8_000_000`。
- 不要同时初始化 TF 卡和屏幕为两个独立 SPI 所有者。
- GPIO19 在当前项目中用于显示复位。接入 TF 卡前必须重新设计其共享所有权，不能删除显示硬复位脉冲。

### 修改代码后没有变化

- 确认上传命令使用正确串口。
- 重新拔插或执行 `mpremote connect PORT reset`。
- 用 `mpremote connect PORT fs ls` 检查设备文件。
