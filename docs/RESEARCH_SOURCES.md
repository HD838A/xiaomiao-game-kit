# 学而思小喵掌机资料搜集档案

更新日期：2026-07-26

本文保存项目建立前后搜集到的公开资料、社区固件、相关仓库和验证结论，方便后续开发者继续追踪来源。

这些资料主要对应以下名称：

- 学而思小喵掌机
- 学而思编程掌机
- 学而思 ESP32 掌机
- Xueersi XiaoMiao
- Xueersi ESP32
- MeowBit v1 for Xueersi Coding
- 部分商品外壳或宣传中使用的 `HELLO Code`

直接搜索 `HELLO Code ESP32` 会产生大量无关结果。社区项目主要使用“小喵掌机”和 `xueersi` 命名。

## 1. 核心资料仓库

### 1.1 pysn2012/xueersi-xiaomiao

- 仓库：https://github.com/pysn2012/xueersi-xiaomiao
- 定位：MicroPython、LVGL MicroPython、ESPHome、硬件引脚和示例。
- 许可证：Apache-2.0。
- 搜集时状态：108 Stars，27 Forks。
- 创建时间：2026-05-20。
- 最近推送时间：2026-06-29。

主要内容：

```text
bins/
├── lvgl9.3_mpy_ESP32_GENERIC_SPIRAM_4MB_st7735.bin
└── lvgl9.3_mpy_ESP32_GENERIC_SPIRAM_4MB_st7735.bin
esphome/
lvgl-mpy/
microptyhon/
```

注意：上游目录名确实拼写为 `microptyhon`。

仓库中的 `microptyhon/main.py` 引用了：

```python
driver.st7735_buf
lib.easydisplay
lib.easymenu
lib.easybutton
lib.buzzer_lib
```

但这些完整目录没有全部提交。因此该文件应视为作者环境中的应用示例，而不是克隆后可直接运行的独立工程。本项目只使用其公开固件和已确认的硬件资料，设备运行时由本项目自行提供。

#### 固件 A：FrameBuffer/MicroPython

下载地址：

```text
https://raw.githubusercontent.com/pysn2012/xueersi-xiaomiao/main/bins/lvgl9.3_mpy_ESP32_GENERIC_SPIRAM_4MB_st7735.bin
```

大小：

```text
1,629,952 bytes
```

SHA-256：

```text
1b1aa823bcd4498d410e7c3fb3741b29d56e6a6b30064701f494d72012fa2be9
```

镜像头检查：

| 文件内偏移 | 特征 | 写入 Flash 后地址 |
|---:|---|---:|
| `0x0000` | ESP32 image magic `E9` | `0x1000` |
| `0x7000` | 分区表 magic `AA50` | `0x8000` |
| `0xF000` | 应用 image magic `E9` | `0x10000` |

结论：整个文件应写入 Flash `0x1000`。

#### 固件 B：LVGL MicroPython

下载地址：

```text
https://raw.githubusercontent.com/pysn2012/xueersi-xiaomiao/main/bins/lvgl9.3_mpy_ESP32_GENERIC_SPIRAM_4MB_st7735.bin
```

大小：

```text
2,576,016 bytes
```

SHA-256：

```text
1b1aa823bcd4498d410e7c3fb3741b29d56e6a6b30064701f494d72012fa2be9
```

镜像内部同样在文件 `0x7000` 和 `0xF000` 发现分区表与应用头，因此推断整个文件写入 Flash `0x1000`。

本项目默认采用固件 A，因为 `framebuf` API 更简单，更适合儿童和 Python 初学者开发轻量游戏。

### 1.2 ZyoungInc/xueersi-idf

- 仓库：https://github.com/ZyoungInc/xueersi-idf
- 定位：ESP-IDF、LVGL、原理图、GD32 工程和底层协议。
- 搜集时状态：93 Stars，20 Forks。
- 创建时间：2026-07-05。
- 最近推送时间：2026-07-08。

重要资料：

- ESP32-WROVER-B 固件工程。
- ST7735 屏幕驱动。
- 六键、光照、热敏、蜂鸣器和 MicroSD。
- `xueersi-xiaomiao-schematic.pdf` 原理图。
- GD32F350G8 USB CDC 工程。
- ESP32 与 GD32 的 I2C `0x40` 关系。

架构结论：

```text
电脑 USB
   │
   ▼
GD32F350G8
 ├─ USB CDC
 ├─ ESP32 UART0 桥
 ├─ ESP32 自动复位/下载
 ├─ I2C 从机 0x40
 └─ 电机与 LED 控制
   │
   ▼
ESP32-WROVER-B
 ├─ TFT
 ├─ TF 卡
 ├─ 六键
 ├─ 蜂鸣器
 └─ 传感器
```

Release：

- 页面：https://github.com/ZyoungInc/xueersi-idf/releases/tag/stable
- 文件：https://github.com/ZyoungInc/xueersi-idf/releases/download/stable/letsgo.bin
- 文件大小：825,552 bytes。
- SHA-256：

```text
aa0405cf218cf4adbd115e53a3ece883dc37fe75906f7900659b588252ba2365
```

仓库 README 称 Release 为合并镜像，但文件命名和发布内容仍较早，使用前应重新核对具体版本说明。本项目不把它作为默认开发固件。

### 1.3 xuyuejia/XUEERSI_ESP32_Board

- 仓库：https://github.com/xuyuejia/XUEERSI_ESP32_Board
- 定位：ESP-IDF 5.4、LVGL 9、ST7735 显示演示和详细开发手册。
- 搜集时状态：11 Stars，2 Forks。
- 创建时间：2026-06-25。

重要文件：

```text
README.md
学而思编程机_小喵掌机_开发手册.md
main/main.c
flash.py
sdkconfig.defaults
```

没有公开 Release 或已提交的最终构建 `.bin`，需自行编译。

仓库记录了以下实机问题：

- ST7735 需要额外初始化寄存器。
- LVGL 旋转设置必须和面板方向一致。
- RGB565 字节序需要注意。
- ESP32 PSRAM 与 DMA 同时使用可能发生缓存一致性问题。
- 屏幕与 TF 卡共享 SPI。

### 1.4 LNC0831/xiaomiao-esp32

- 仓库：https://github.com/LNC0831/xiaomiao-esp32
- 定位：ESP-IDF 5.5 板级驱动。
- 描述：ST7735 DMA 双缓冲，作者报告约 74 FPS。
- 搜集时状态：3 Stars。

主要组件：

```text
xm_display
xm_input
xm_buzzer
xm_sensors
xm_sdcard
```

适合作为未来 ESP-IDF 后端的实现参考。目前没有公开 Release。

### 1.5 qiwenmin/xiaomiao-demo

- 仓库：https://github.com/qiwenmin/xiaomiao-demo
- 定位：PlatformIO + Arduino 学习工程。

包含：

- 硬件资源和引脚说明。
- 显示、按钮、蜂鸣器、传感器和 TF 卡示例。
- Pong 游戏。

目前没有公开 Release。

### 1.6 ailyProject 板级支持

板定义：

```text
https://github.com/ailyProject/aily-blockly-boards/tree/main/xueersi_esp32
```

库注册表：

```text
https://github.com/ailyProject/aily-blockly-libraries
```

已发现的相关库：

- `xueersi_esp32_button`
- `xueersi_esp32_sd`
- `xueersi_esp32_tft-screen`

板包描述中引用：

```text
https://github.com/pysn2012/xueersi-xiaomiao
```

这说明社区已经开始为该设备建立图形化编程支持。

### 1.7 diegosanzmartin/Reversing-Meowbit-v1

- 仓库：https://github.com/diegosanzmartin/Reversing-Meowbit-v1
- 创建时间：2023-03-29。
- 定位：KittenBot 为 Xueersi Coding 平台开发的 MeowBit v1 硬件逆向。
- 许可证：MIT。

包含 PCB 正反面照片、显示和按键测试代码。公开照片显示顶部为 Micro-USB 接口，并可用于对照小喵掌机的硬件来源。

该仓库主要是硬件逆向资料，没有可直接使用的 ESP32 游戏固件。

## 2. 可直接使用的社区固件与游戏系统

### 2.1 Retro-Go

- 仓库：https://github.com/KoCleo/retro-go-for-xueersi-xiaomiao
- Release：https://github.com/KoCleo/retro-go-for-xueersi-xiaomiao/releases/tag/1.0
- 固件：https://github.com/KoCleo/retro-go-for-xueersi-xiaomiao/releases/download/1.0/retro-go_xiaomiao_4mb.bin
- 大小：2,228,480 bytes。
- SHA-256：

```text
4aa4386d100bfdd6f2ff828521486d25356f4610f91ac6eff28611e519c6c7c9
```

二进制检查发现：

- bootloader 位于文件 `0x1000`
- 分区表位于文件 `0x8000`
- 应用位于文件 `0x10000`

因此这是从 Flash `0x0` 写入的合并镜像。

支持的模拟器类型包括 NES、Game Boy、Game Boy Color、Master System、Game Gear 等。ROM 版权由使用者自行负责。

### 2.2 Xiaomiao Loader

- 仓库：https://github.com/jsfaint/xiaomiao-loader
- Release：https://github.com/jsfaint/xiaomiao-loader/releases/tag/v1.0.0
- 固件：https://github.com/jsfaint/xiaomiao-loader/releases/download/v1.0.0/xiaomiao-loader-merged.bin
- 大小：655,360 bytes。

功能：

- 常驻 factory 分区。
- 从 TF 卡 `/boot` 选择 `.bin` 或 `.img`。
- 把选中的应用写入 OTA 分区。
- 按住 B 开机进入 Loader 菜单。
- 日常开机快速进入上次选择的 ROM。

该方案适合以后把每款 ESP-IDF 游戏做成独立固件。

### 2.3 Tetris

- 仓库：https://github.com/jsfaint/tetris-miao
- Release：https://github.com/jsfaint/tetris-miao/releases/tag/v1.0.0
- 合并固件：https://github.com/jsfaint/tetris-miao/releases/download/v1.0.0/tetris-miao-merged.bin
- 应用固件：https://github.com/jsfaint/tetris-miao/releases/download/v1.0.0/tetris-miao.bin

文件大小：

```text
tetris-miao-merged.bin  786,432 bytes
tetris-miao.bin         602,992 bytes
```

项目基于 ESP-IDF 5.5.4 与 LVGL 9.5.0，包含独立纯 C 游戏逻辑测试，并支持 Xiaomiao Loader。

### 2.4 XRS Gomoku

- 仓库：https://github.com/xuyuejia/XUEERSI_ESP32_Gomoku
- 固件目录：https://github.com/xuyuejia/XUEERSI_ESP32_Gomoku/tree/master/firmware

提供：

```text
bootloader.bin
partition-table.bin
gomoku-lvgl-v1.0.0-esp32.bin
```

应用固件大小：

```text
540,848 bytes
```

SHA-256：

```text
1eea3338ee2b6aeeea4b61d915eda7db4aa0cc31c1a57d3f26bded909b56b095
```

三段烧录地址：

```text
bootloader.bin                 0x1000
partition-table.bin            0x8000
gomoku-lvgl-v1.0.0-esp32.bin   0x10000
```

### 2.5 Nofrendo NES

- 仓库：https://github.com/noahgeek/nofrendo-xiaomiao
- 定位：NES 模拟器、TF 卡 ROM、Wi-Fi 文件管理和双槽存档。

搜集时未发现公开 Release，需要自行使用 Arduino/PlatformIO 构建。

### 2.6 Xiaomiao Desktop

- 仓库：https://github.com/rainrainrainbow/xiaomiao-desktop
- 定位：Metro 风格桌面系统和 Loader 集成。

搜集时未发现公开 Release，需要自行使用 ESP-IDF 构建并合并镜像。

### 2.7 Claude Buddy

- 仓库：https://github.com/learnerbruse1/-esp32-_ClaudeBudy
- 固件：

```text
https://raw.githubusercontent.com/learnerbruse1/-esp32-_ClaudeBudy/main/flash_unified.bin
```

- 大小：4,194,304 bytes。
- SHA-256：

```text
ab6a07734756eea3731d5443b9344385d8aad01d7c42dd5d21a415b00ae7cea3
```

这是从 Flash `0x0` 写入的 4MB 完整镜像，包含 Claude API 客户端、Wi-Fi 配置、投屏和工具箱。使用时需要自行配置 API 地址和密钥。

### 2.8 VibePad

- 仓库：https://github.com/heimaqzs/xueersi_esp32
- 定位：把掌机变成 BLE HID 键盘。
- 许可证：MIT。

仓库包含 PlatformIO 源码，没有公开 Release。

该仓库记录了重要刷机经验：

- GD32 USB CDC 长传输可能在约 20～30 秒后断开。
- `esptool` 建议使用 `--no-stub`。
- 原厂固件应先完整备份 4MB。
- 三段 ESP32 固件不能错误地把应用镜像单独写入 `0x0`。
- 屏幕 SPI 20MHz 在部分设备不稳定，8MHz 更保守。

## 3. GD32 协处理器固件

### 3.1 ZyoungInc/xueersi-idf 中的 GD32 工程

仓库内包含完整 GD32 SDK 与 USB CDC 工程。搜集时 README 说明 GD32 固件仍在开发，主要完成 USB 转串口，LED、电机和原协议兼容仍在演进。

### 3.2 Yanye0xFF/xueersi_xiaomiao_gd32_firmware

- 仓库：https://github.com/Yanye0xFF/xueersi_xiaomiao_gd32_firmware
- 定位：加入五档背光调节的 GD32 改造固件。

该项目需要：

- 移动电阻。
- 飞线连接。
- 使用 J-Link 或 DAPLink。
- 将 `app_out.bin` 烧入 GD32 地址 `0x08000000`。

这不是 ESP32 固件，不能通过普通 ESP32 `esptool` 烧录。它也不适合第一次使用者。

## 4. 网页资料

### 4.1 Wener 小喵掌机资料页

地址：

```text
https://wener.me/notes/hardware/soc/esp32/xueersi-xiaomiao
```

内容：

- 汇总硬件规格和 Pinout。
- 对照实物、PCB 和 MeowBit v1。
- 汇总 MicroPython、ESPHome 和社区固件。
- 记录屏幕排线和替换屏幕推测。

该页面明确说明部分结论属于社区实机观察和推测，不是官方资料。

### 4.2 学而思官网

地址：

```text
https://www.xueersi.com/
```

公开官网搜索没有发现该 ESP32 掌机的底层固件、完整原理图或官方开发 SDK。

## 5. B 站资料

### 5.1 ZYoungInc ESP-IDF/LVGL

- 标题：学而思20元开源掌机完全破解！移植esp32idf+lvgl系统
- 视频：https://www.bilibili.com/video/BV1QHTX6WEN7
- UP 主：ZYoungInc
- 搜集时播放量：约 1.9 万。

对应：

```text
https://github.com/ZyoungInc/xueersi-idf
```

### 5.2 刷机教程

- 标题：学而思小喵 编程掌机 刷机教程
- 视频：https://www.bilibili.com/video/BV1pETM6mE9h
- UP 主：炒鸡大帅比9961
- 简介关键词：ESP32、Retro-Go、游戏模拟器、刷机教程。

### 5.3 Retro-Go/NES 演示

- 标题：仅18元的“开源掌机”？基于ESP32的学而思编程掌机运行NES游戏演示
- 视频：https://www.bilibili.com/video/BV13o756GEYh
- UP 主：洛可KoCleo
- 搜集时播放量：约 1.9 万。

对应：

```text
https://github.com/KoCleo/retro-go-for-xueersi-xiaomiao
```

### 5.4 拆机与刷机

- 标题：22 元包邮 ESP32 开源掌机｜开箱拆机刷机全流程，游戏实测试玩
- 视频：https://www.bilibili.com/video/BV1zaTc6RE9Y
- UP 主：Arcvoid

视频简介列出的硬件包括 ESP32-D0WD、ST7735、温感、光感、TF 卡槽和扩展接口。

## 6. Twitter/X 搜索情况

本次尝试使用 `twitter-cli` 搜索，但本机没有可用的 X/Twitter 登录凭证。

随后使用公开网页索引搜索：

```text
site:x.com "小喵掌机"
site:x.com "学而思" ESP32
site:twitter.com "小喵掌机"
site:x.com "HELLO Code" ESP32
```

公开索引未返回可核验的相关帖子。

这只能说明公开搜索引擎没有提供结果，不能证明 X/Twitter 上不存在相关讨论。如果未来需要继续调查，应先在本机浏览器登录 X，再使用 `twitter-cli` 原生搜索。

## 7. 原厂固件现状

截至本文更新时间，没有找到可以确认来源、版本和完整性的公开“学而思 HELLO Code 原厂 4MB 固件”下载。

多个社区仓库都要求用户在刷机前自行执行：

```bash
esptool --chip esp32 --port PORT --no-stub \
  read-flash 0 0x400000 xiaomiao-factory-backup.bin
```

个别 README 提及本地文件：

```text
firmware.bin
backup_current_4MB.bin
xiaomiao-firmware-backup-4MB.bin
```

但这些文件没有提交到公开仓库，不能作为可下载的原厂恢复包。

结论：

- 每台设备第一次改造前必须读取自己的完整 4MB 备份。
- 备份必须保存到项目目录之外的第二个安全位置。
- 不应把个人原厂备份提交到 Git。

## 8. 搜集得到的硬件结论

| 项目 | 结论 | 可信度 |
|---|---|---|
| 主控 | ESP32-WROVER-B / ESP32-D0WD | 高 |
| Flash | 4MB | 高 |
| PSRAM | 8MB，常用映射约 4MB | 高 |
| 屏幕 | ST7735S 类，128×160，横屏 160×128 | 高 |
| USB | 顶部 Micro-USB | 高 |
| USB 桥 | GD32F350G8 USB CDC | 高 |
| 自动下载 | GD32 控制 ESP32 IO0/复位 | 高 |
| TFT/TF | 共用 SPI2 | 高 |
| GPIO19 | TF MISO 与 TFT RESET 相关线路共用 | 高 |
| MPU6050 | 地址 `0x68`，并非所有批次安装 | 中 |
| 电机/LED | GD32 I2C 地址 `0x40` | 高 |
| 与 MeowBit v1 的关系 | 硬件高度相关/同源 | 中到高 |

## 9. 本项目采用这些资料的方式

本项目当前选择：

- 用 `pysn2012` 的 FrameBuffer MicroPython 固件作为解释器基线。
- 自己实现项目内的 ST7735、输入、蜂鸣器和启动器层。
- 默认不使用上游不完整的 `EasyMenu` 应用结构。
- 不默认使用 LVGL，降低儿童开发门槛。
- 使用 `--no-stub` 和 115200，优先保证 GD32 串口桥稳定。
- 屏幕只做软件复位，为未来 TF 卡支持保护 GPIO19。
- 游戏逻辑与硬件渲染分离，允许 CPython 单元测试。

## 10. 后续需要继续核验的事项

1. 不同出售批次的 ST7735 RGB/BGR 顺序。
2. 不同批次屏幕可稳定运行的最高 SPI 频率。
3. GD32 USB CDC 在 macOS、Windows、Linux 下的长传输稳定性。
4. 是否所有设备都能可靠自动进入 ESP32 下载模式。
5. 原厂固件版本是否存在批次差异。
6. GPIO19 在屏幕 Reset 和 TF MISO 之间的精确电路关系。
7. I2C `0x40` 的原厂 LED/电机协议。
8. MPU6050 的安装比例和板级差异。
9. TF 卡与完整 framebuffer 刷新的总线调度方案。
10. MicroPython 固件中冻结模块的确切清单和版本。

## 11. 资料使用注意

- GitHub Star、Fork 和播放量是搜集时快照，会随时间变化。
- 社区仓库不等于学而思官方固件。
- README 中的烧录命令可能针对不同镜像格式，必须先判断是整片镜像、合并镜像还是单独应用镜像。
- ESP32 固件与 GD32 固件是两个完全不同的目标，不能混刷。
- 第三方固件可能覆盖原厂数据，任何写入前都必须备份。
- ROM、字体、图片和音乐可能涉及独立版权，不因运行在开源固件上而自动获得授权。
