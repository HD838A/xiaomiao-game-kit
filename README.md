# 🐱 小喵游戏工坊

这是一个给“学而思 ESP32 小喵掌机”做小游戏的项目。

你不需要从头制造游戏机，也不需要学会很难的 C 语言。我们先给掌机装上现成的 MicroPython，再用比较容易读懂的 Python 写游戏。

## 我能用它做什么？

项目里已经有：

- 🧪 硬件检查：检查彩色屏幕、六个按键和蜂鸣器
- 🐍 贪吃蛇
- 🧱 打砖块
- 🗂️ 游戏选择菜单
- ✨ 一条命令创建新游戏

以后还可以自己加入俄罗斯方块、接金币、迷宫、赛车和答题游戏。

## 开始前，请找一位大人帮忙

第一次安装系统会改动掌机里的程序。请先让大人帮你备份原来的系统，备份完成后才刷机。

需要准备：

1. 小喵掌机
2. 一根可以传数据的 Micro-USB 线
3. 一台电脑

不需要焊接，也不需要另外购买串口模块。

## 第一次安装

先把掌机开关拨到 `ON`，再用 Micro-USB 数据线连接电脑。

在电脑的“终端”里进入本项目：

```bash
cd /path/to/xiaomiao-game-kit
```

安装两个小工具：

```bash
python3 -m pip install esptool mpremote
```

寻找掌机：

```bash
python3 scripts/device.py ports
```

电脑会显示一个名字，例如：

```text
/dev/cu.usbmodem2101
```

下面把这个名字叫作 `PORT`。运行命令时，要把 `PORT` 换成电脑显示的真实名字。

### 1. 先保存掌机原来的系统

```bash
python3 scripts/device.py backup --port PORT
```

看到备份成功后，再继续下一步。

### 2. 准备现成的 MicroPython 系统

```bash
python3 scripts/download_firmware.py
```

### 3. 把 MicroPython 装进掌机

```bash
python3 scripts/device.py flash \
  --port PORT \
  --firmware firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin
```

MicroPython 就像掌机的新“游戏底座”。这一步通常只做一次。

烧录工具会确认默认位置存在大小正确的 4MB 原厂备份；没有备份时会拒绝写入。只有明确传入 `--skip-backup` 才能绕过此保护，现有设备数据将不可恢复。

### 4. 把小游戏放进掌机

```bash
python3 scripts/device.py upload --port PORT
```

掌机会重新启动，然后显示：

```text
XIAOMIAO GAMES
> HARDWARE TEST
  SNAKE
  BREAKOUT
```

按键用法：

- `↑`、`↓`：挑选游戏
- `A`：进入游戏
- `B`：回到游戏菜单

第一次请先打开 `HARDWARE TEST`：

- 能看到五种颜色：屏幕正常
- 按键名字会变黄：按键正常
- 按 A 会响：蜂鸣器正常
- 按 B 返回：测试完成

## 之后一键恢复

仓库只随版本保存一份已实机验证的官方固件；恢复命令仍会从官方来源重新下载并强制校验 SHA-256，再全片擦写和上传游戏系统：

```bash
python3 scripts/recover.py --port PORT
```

它会检查默认的 4MB 原厂备份。只有明确放弃备份时，才可追加 `--skip-backup`；这会抹除掌机现有数据且无法恢复原厂内容。完成后必须在掌机上实际看到菜单，并运行 `HARDWARE TEST` 确认色块、六键和蜂鸣器。

恢复所用的 Codex skill 也随仓库保存于 [skills/xiaomiao-recover](skills/xiaomiao-recover/SKILL.md)。

## 做第一个自己的游戏

输入：

```bash
python3 scripts/new_game.py my_game "MY GAME"
```

它会帮你准备好一个新游戏。打开这个文件：

[device/games/my_game.py](device/games/template.py)

模板里的小方块可以用方向键移动：

- 方向键：移动
- A：换颜色并发出声音
- B：返回菜单

修改代码后，把游戏重新送进掌机：

```bash
python3 scripts/device.py upload --port PORT
```

平时做游戏只需要重复：

```text
修改代码 → 上传 → 在掌机上试玩
```

不需要每次重新刷系统。

## 去哪里找更详细的帮助？

- 家长和初学者：[从 0 到 1 操作指南](docs/GETTING_STARTED.md)
- 程序员和硬件开发者：[技术开发手册](docs/TECHNICAL_GUIDE.md)
- 项目架构速览：[架构说明](docs/ARCHITECTURE.md)
- 搜集到的仓库、固件和视频：[资料搜集档案](docs/RESEARCH_SOURCES.md)

## 遇到问题怎么办？

### 电脑找不到掌机

- 确认使用的是“数据线”，不是只能充电的线。
- 换一个 USB 接口。
- 把掌机关机再开机。
- 关闭可能占用串口的软件。

### 屏幕是黑的

完成刷机后，还要运行一次 `upload`，因为游戏和菜单是第二步上传进去的。

### 想恢复原来的系统

不要删除 `backups/xiaomiao-factory-backup.bin`。恢复方法写在[从 0 到 1 操作指南](docs/GETTING_STARTED.md)里。

## 谢谢这些开源项目

本项目使用了社区整理的硬件资料和 MicroPython 固件：

- https://github.com/pysn2012/xueersi-xiaomiao
- https://github.com/ZyoungInc/xueersi-idf

项目只提交已验证的 `firmware/ESP32_GENERIC-SPIRAM-20260406-v1.28.0.bin`；不会提交其他固件二进制、游戏 ROM、个人 Wi-Fi 密码、API 密钥或你的原厂固件备份。固件同时保留 URL 和 SHA-256，确保可重复下载和校验。
