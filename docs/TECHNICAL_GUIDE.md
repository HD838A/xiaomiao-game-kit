# 小喵掌机技术开发手册

本文面向需要维护、扩展或移植本项目的开发人员。儿童和首次使用者应先阅读根目录 [README](../README.md)；逐步刷机流程见 [GETTING_STARTED](GETTING_STARTED.md)；上游仓库、固件、视频和搜索结论见 [资料搜集档案](RESEARCH_SOURCES.md)。

## 1. 项目定位

目标硬件是社区通常称为“学而思小喵掌机”的 ESP32-WROVER-B 教育掌机。

本项目采用：

```text
第三方 MicroPython 固件
        +
项目自带硬件抽象层
        +
Python 游戏启动器与游戏模块
```

这样可以避免为每款小游戏重新编译、合并和烧录 ESP-IDF 固件。第一次写入 MicroPython 后，日常迭代只通过串口上传 `.py` 文件。

### 1.1 当前目标

- 为固定硬件提供稳定、统一的显示、输入和蜂鸣器接口。
- 让一款游戏以一个 Python 模块的形式安装和卸载。
- 游戏逻辑可以在 CPython 上运行单元测试。
- 保留未来接入 TF 卡、资源包、存档和 ESP-IDF 后端的空间。

### 1.2 非目标

- 不分发商业游戏 ROM。
- 不提供原厂固件备份。
- 当前不追求模拟器级性能。
- 当前不使用 LVGL 作为默认渲染后端。
- 当前不实现通用 ESP32 开发板兼容层。

## 2. 已确认的硬件

| 模块 | 型号或参数 |
|---|---|
| 主控 | ESP32-WROVER-B / ESP32-D0WD，双核 240MHz |
| Flash | 4MB |
| PSRAM | 8MB，ESP32 常用映射空间约 4MB |
| 屏幕 | ST7735S 类 SPI TFT，物理 128×160 |
| 逻辑方向 | 横屏 160×128 |
| 输入 | 上、下、左、右、A、B 六键，低电平有效 |
| 音频 | GPIO14 无源蜂鸣器，LEDC/PWM |
| 存储 | MicroSD/TF，SPI 模式 |
| USB 协处理器 | GD32F350G8 |
| USB 接口 | 顶部 Micro-USB 数据口 |

GD32 负责 USB CDC、ESP32 UART0 桥接以及自动复位/自动下载控制。正常刷机不需要外接 USB-TTL，也不需要手工操作 IO0。

## 3. 引脚分配

### 3.1 TFT 与 TF 卡

| 信号 | GPIO | 备注 |
|---|---:|---|
| SPI SCK | 18 | TFT 与 TF 共用 |
| SPI MOSI | 23 | TFT 与 TF 共用 |
| SPI MISO | 19 | TF MISO，同时涉及 TFT RESET 线路 |
| TFT CS | 5 | 屏幕片选 |
| TFT DC | 4 | 数据/命令 |
| TF CS | 22 | TF 卡片选 |

GPIO19 是最重要的板级约束。ST7735 在本掌机上需要 GPIO19 的启动硬复位；驱动会仅在显示初始化阶段执行高→低→高脉冲，随后保持复位线为高。当前项目未实现 TF 卡访问，启用 TF 时必须重新设计该共享线路的所有权。

接入 TF 卡时必须保证：

- SPI2 总线只初始化一次。
- TFT 和 TF 使用各自 CS。
- 不创建互相争抢 SPI2 的两个独立总线所有者。
- TFT 传输和 TF 文件读写不得并发。

### 3.2 按键

| 按键 | GPIO | 限制 |
|---|---:|---|
| UP | 2 | 启动相关引脚，板载电路已固定 |
| DOWN | 13 | 普通输入 |
| LEFT | 27 | 普通输入 |
| RIGHT | 35 | 仅输入，无内部上下拉 |
| A | 34 | 仅输入，无内部上下拉 |
| B | 12 | Strapping pin，上电阶段避免外部高电平 |

所有按键低电平有效。GPIO34/35 的内部上下拉不可用，代码依赖掌机本身的按键电路，不能把这两个引脚设置为输出。

### 3.3 其他资源

| 功能 | GPIO/地址 |
|---|---|
| 蜂鸣器 | GPIO14 |
| 光照 ADC | GPIO36 / ADC1_CH0 |
| 热敏 ADC | GPIO39 / ADC1_CH3 |
| I2C SCL | GPIO15 |
| I2C SDA | GPIO21 |
| GD32 I2C | `0x40` |
| 可选 MPU6050 | `0x68` |
| UART0 TX/RX | GPIO1 / GPIO3 |
| 扩展 GPIO | 33、32、26、25 |

## 4. 第三方固件基线

默认固件来源：

```text
https://github.com/pysn2012/xueersi-xiaomiao
```

文件：

```text
ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

固定 SHA-256：

```text
cd6b90b2c0874c0361a632f0f540e8efdcfbcf8ef72103369295b0e92fee8b55
```

`scripts/download_firmware.py` 会下载并强制校验哈希。上游文件发生变化时脚本会停止，不会静默写入未知固件。

### 4.1 镜像布局

对固件二进制进行头部检查得到：

| 文件内偏移 | 内容 | 写入 Flash 后的位置 |
|---:|---|---:|
| `0x0000` | ESP32 bootloader image | `0x1000` |
| `0x7000` | ESP32 partition table magic | `0x8000` |
| `0xF000` | MicroPython app image | `0x10000` |

因此整个文件的烧录基址是：

```text
0x1000
```

不是 `0x0`。设备脚本固定使用这个地址。

`device.py flash` 会在写入前校验 `backups/xiaomiao-factory-backup.bin` 是否存在且恰为 4,194,304 字节；未通过校验时会拒绝烧录。只有明确传入 `--skip-backup` 才能绕过此保护，且原厂数据将不可恢复。

原厂 4MB 整片备份则从 Flash `0x0` 读取，所以恢复整片备份时写入地址是 `0x0`。

## 5. 电脑端工具

依赖：

```text
Python 3
esptool
mpremote
```

安装：

```bash
python3 -m pip install esptool mpremote
```

推荐使用虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install esptool mpremote
```

### 5.1 串口名称

| 平台 | 常见名称 |
|---|---|
| macOS | `/dev/cu.usbmodem*`、`/dev/cu.usbserial*` |
| Linux | `/dev/ttyACM*`、`/dev/ttyUSB*` |
| Windows | `COMx` |

检测：

```bash
python3 scripts/device.py ports
```

### 5.2 为什么使用 `--no-stub`

部分设备的 GD32 USB CDC 桥在长时间高速传输中会断开。本项目的备份和烧录命令默认：

- `--no-stub`
- `115200` 波特率

这比追求高速更保守，优先保证第一次备份和刷机成功。

## 6. 目录结构

```text
xiaomiao-game-kit/
├── device/                     # 上传到 MicroPython 文件系统
│   ├── boot.py
│   ├── main.py
│   ├── games/
│   │   ├── catalog.py
│   │   ├── hardware_test.py
│   │   ├── snake.py
│   │   ├── snake_logic.py
│   │   ├── breakout.py
│   │   ├── breakout_logic.py
│   │   └── template.py
│   └── xiaomiao/
│       ├── board.py
│       ├── input.py
│       ├── launcher.py
│       └── drivers/st7735.py
├── scripts/
│   ├── device.py
│   ├── download_firmware.py
│   └── new_game.py
├── tests/
├── firmware/                   # 已验证的官方固件；仅固定版本的 .bin 纳入 Git
├── backups/                    # 设备备份；被 Git 忽略
└── docs/
```

## 7. 启动流程

```text
ESP32 ROM bootloader
        │
        ▼
MicroPython boot.py
        │
        ▼
device/main.py
        │
        ▼
Board()
 ├─ 初始化 SPI2
 ├─ 初始化 ST7735
 ├─ 初始化六键 Input
 └─ 初始化 GPIO14 PWM
        │
        ▼
Launcher.run()
        │
        ▼
动态导入 games.<name>
        │
        ▼
run(board)
```

游戏返回后，启动器从 `sys.modules` 删除游戏模块并执行 `gc.collect()`，减少多次进出游戏造成的堆占用。

## 8. Board API

游戏只应通过传入的 `board` 对象访问硬件。

### 8.1 显示

```python
board.display.fill(board.BLACK)
board.display.pixel(x, y, board.WHITE)
board.display.line(x1, y1, x2, y2, color)
board.display.rect(x, y, w, h, color)
board.display.fill_rect(x, y, w, h, color)
board.display.text("HELLO", x, y, color)
board.display.show()
```

屏幕常量：

```python
board.WIDTH   # 160
board.HEIGHT  # 128
```

颜色：

```python
board.BLACK
board.WHITE
board.RED
board.GREEN
board.BLUE
board.YELLOW
board.CYAN
board.MAGENTA
```

当前使用完整 RGB565 framebuffer：

```text
160 × 128 × 2 = 40,960 bytes
```

一帧完成所有绘制后只调用一次 `show()`。

### 8.2 输入

每轮循环先执行：

```python
board.update()
```

接口：

```python
board.input.is_down("left")
board.input.was_pressed("a")
board.input.was_released("b")
```

有效按键名：

```text
up down left right a b
```

输入层默认做 30ms 软件消抖，并区分稳定状态、按下边沿和释放边沿。

### 8.3 蜂鸣器

```python
board.tone(frequency=880, duration_ms=35, volume=7000)
board.silence()
```

`tone()` 当前是短时间阻塞调用。高帧率游戏应使用较短音效；需要音乐时应新增非阻塞音序器。

### 8.4 时间

```python
now = board.ticks_ms()
elapsed = board.ticks_diff(now, previous)
board.sleep_ms(5)
```

必须使用 `ticks_diff()` 处理 MicroPython tick 回绕。

## 9. 游戏模块契约

每款游戏实现：

```python
def run(board):
    ...
```

强制约定：

- B 键返回启动器。
- A 键作为主要动作。
- 不重新初始化 SPI、显示、按键或 PWM。
- 退出前停止由游戏启动的长音效或后台任务。
- 不修改启动器全局状态。

在 `device/games/catalog.py` 注册：

```python
GAMES = [
    ("GAME TITLE", "games.game_module"),
]
```

也可以使用：

```bash
python3 scripts/new_game.py game_module "GAME TITLE"
```

生成器拒绝覆盖已有文件，并自动写入目录。

## 10. 游戏逻辑与设备代码分离

推荐：

```text
games/pong.py          # 输入、绘制、声音、时间
games/pong_logic.py    # 位置、碰撞、得分、状态机
```

`*_logic.py` 不得导入：

- `machine`
- `framebuf`
- MicroPython 专属驱动

逻辑层应由明确输入驱动，例如：

```python
game.move_left()
event = game.step()
```

这样可以直接在电脑上测试：

```bash
python3 -m unittest discover -s tests -v
```

## 11. 帧循环建议

推荐的 30 FPS 循环：

```python
last_frame = board.ticks_ms()

while True:
    board.update()

    if board.input.was_pressed("b"):
        return

    now = board.ticks_ms()
    if board.ticks_diff(now, last_frame) >= 33:
        update_game()
        draw_game()
        board.display.show()
        last_frame = now

    board.sleep_ms(4)
```

原则：

- 输入可以高频轮询，逻辑与绘制使用固定时间步。
- 不在硬件 Timer/IRQ 回调中操作 framebuffer、LVGL 或文件系统。
- 避免在主循环里进行大文件读取和图片解码。
- 避免每帧创建大量临时列表、字典和字符串。
- 适时复用缓冲区并调用 `gc.collect()`。

## 12. 上传与开发循环

首次：

```bash
python3 scripts/device.py backup --port PORT
python3 scripts/download_firmware.py
python3 scripts/device.py flash --port PORT \
  --firmware firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
python3 scripts/device.py upload --port PORT
```

日常：

```bash
编辑代码
python3 -m unittest discover -s tests -v
python3 scripts/device.py upload --port PORT
```

上传脚本：

1. 在设备端创建 `games/`、`xiaomiao/` 等目录。
2. 复制全部 `.py` 文件。
3. 忽略 `__pycache__`。
4. 重启设备。

`mpremote` 使用冒号前缀表示设备文件，例如：

```bash
mpremote connect PORT fs cp device/main.py :/main.py
```

## 13. 硬件自检

启动器第一项是 `HARDWARE TEST`：

- 显示 RGB/黄/青色块。
- 实时显示六键状态。
- A 键触发 GPIO14 蜂鸣器。
- B 键退出。

建议每台新设备第一次刷机后先运行它。

如果红蓝互换，应检查 ST7735 MADCTL 的 RGB/BGR 位。当前驱动横屏配置为：

```text
MADCTL = 0x60
```

不同屏幕批次可能需要：

```text
MADCTL = 0x68
```

## 14. 恢复原厂固件

备份命令读取：

```text
Flash 0x0..0x3FFFFF
```

备份文件必须为 4,194,304 字节。

恢复：

```bash
python3 -m esptool \
  --chip esp32 \
  --port PORT \
  --baud 115200 \
  --no-stub \
  write_flash 0x0 backups/xiaomiao-factory-backup.bin
```

整片备份写入地址是 `0x0`，不要使用 MicroPython 固件的 `0x1000` 偏移。

## 15. 故障诊断

### 15.1 找不到串口

- 确认是 Micro-USB 数据线。
- 确认电源开关为 ON。
- 直连电脑 USB，避免无供电 Hub。
- 关闭 Arduino IDE、Thonny、串口终端。
- 拔插并按一次正面底部 RST/维护键。

### 15.2 `Failed to connect`

- 保持 `--no-stub`。
- 降低到 115200。
- 重插设备后立即执行。
- 确认没有第二个程序占用串口。

正常情况由 GD32 自动控制 IO0/EN。不建议初学者飞线操作 IO0。

### 15.3 烧录完成但黑屏

- 确认 MicroPython 固件写入 `0x1000`。
- 执行 `device.py upload`。
- 用 `mpremote connect PORT fs ls` 确认根目录存在 `main.py`。
- 进入 REPL 查看异常：

```bash
mpremote connect PORT repl
```

### 15.4 花屏或显示不稳定

- 将 `board.py` 中 SPI 频率从 20MHz 降至 8MHz。
- 检查 RGB/BGR。
- 检查是否有第二处重新初始化 SPI2。
- 暂时移除 TF 卡代码。

### 15.5 内存不足

- 游戏退出时释放大型对象。
- 把纯数据改为元组或紧凑字节数组。
- 避免每帧构造新容器。
- 将图片和地图改为分块加载。
- 进入游戏前后检查 `gc.mem_free()`。

## 16. 当前限制

- 尚未在本会话连接实机，因此显示颜色顺序、屏幕批次差异和 GD32 长传输行为仍需实机确认。
- TF 卡层尚未加入项目运行时。
- 只提供内置 8×8 ASCII 字体；中文 UI 需要额外字库。
- 蜂鸣器 API 为阻塞式短音效。
- 完整 framebuffer 每帧都传输，未实现脏矩形。
- MicroPython 适合轻量游戏；复杂模拟器、稳定 60 FPS 或大规模音频应改用 ESP-IDF。

## 17. 测试与交付检查

电脑端：

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q device scripts tests
python3 scripts/device.py --help
```

实机端：

1. 识别串口。
2. 完成 4MB 备份。
3. 固件哈希校验通过。
4. 烧录成功。
5. 上传成功。
6. `HARDWARE TEST` 五色色块正常。
7. 六键正常。
8. 蜂鸣器正常。
9. 贪吃蛇可运行并返回。
10. 打砖块可运行并返回。

## 18. 安全与版本控制

`.gitignore` 排除：

- 除已验证的 `ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin` 以外的固件 `.bin`
- 原厂备份
- Python 缓存
- 虚拟环境

不得提交：

- Wi-Fi SSID/密码
- API 密钥
- 串口抓取中的个人信息
- 商业 ROM
- 原厂固件备份

## 19. 上游与许可证

主要参考：

- `pysn2012/xueersi-xiaomiao`
- `ZyoungInc/xueersi-idf`
- `diegosanzmartin/Reversing-Meowbit-v1`

本项目自身代码使用 MIT License。随仓库保存的官方 MicroPython 固件继续遵守其原有许可证；下载脚本也会获取同一指定文件并校验哈希。硬件资料和上游代码继续遵守各自许可证。

## 20. 建议路线图

1. 完成首台实机硬件验收。
2. 增加非阻塞音效队列。
3. 增加最高分/NVS 存档接口。
4. 增加 TF 卡单一总线管理器。
5. 增加 RGB565 图片转换工具。
6. 增加中文点阵字体子集。
7. 增加游戏包元数据和动态目录扫描。
8. 评估 ESP-IDF 后端与 Loader 格式。
