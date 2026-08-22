# 🐱 小喵游戏工坊

## 用说话完成 Vibe Coding

这是一个由小学生使用 **Vibe Coding** 开发的游戏项目。开发时的主要输入方式是 [无线麦（Remote Mic）](https://github.com/HD838A/remote-mic-app)：它可以把小米蓝牙遥控器 2 Pro / RC003 变成 Mac 的语音输入设备，按住语音键说出想法，松开即可结束输入。

**特别推荐给打字不快的小朋友、初学者，以及更习惯用说话表达想法的人。** 不必先练出很快的打字速度，也能把游戏规则、修改意见和新创意清楚地告诉 AI，让 Vibe Coding 更轻松、更自然。

<p align="center">
  <img src="assets/gallery/IMG_4047.jpg" width="31%" alt="小喵掌机游戏菜单" />
  <img src="assets/gallery/IMG_4048.jpg" width="31%" alt="小喵掌机第四页游戏菜单" />
</p>

这是学而思 ESP32 小喵掌机的小游戏系统：包含硬件检测、22 个小游戏和游戏菜单。

掌机的安装、恢复、白屏排查和游戏上传都已交给 `xiaomiao-recover` skill 自动处理。使用者不需要运行终端命令，也不需要手动下载或烧录固件。

## 只需连接机器

1. 将掌机电源开关拨到 `ON`。
2. 用能传输数据的 Micro-USB 线连接掌机顶部接口和电脑。
3. 在 AI Agent 中说明你要恢复、安装、更新游戏或排查故障。

Agent 会识别串口，使用项目中已验证的固件和恢复程序，并在完成后引导你确认屏幕、按键和蜂鸣器是否正常。

如果你希望保留原厂系统，可以在让 Agent 开始烧录前说明；如果不需要，直接说明允许完整恢复即可。

## 恢复后的画面

成功后，掌机会显示游戏菜单：

```text
XIAOMIAO GAMES
> HARDWARE TEST
  SNAKE
  BREAKOUT
```

先进入 `HARDWARE TEST`，确认色块、六个按键和蜂鸣器正常。这里的实际画面确认很重要：串口没有报错并不代表屏幕一定已经恢复。

## 游戏介绍

<p align="center">
  <img src="assets/gallery/IMG_4049.jpg" width="31%" alt="小喵掌机数独游戏" />
  <img src="assets/gallery/IMG_4050.jpg" width="31%" alt="小喵掌机答题游戏" />
</p>
<p align="center">
  <img src="assets/gallery/IMG_4051.jpg" width="31%" alt="小喵掌机骰子对战游戏" />
  <img src="assets/gallery/IMG_4052.jpg" width="31%" alt="小喵掌机弹珠游戏" />
</p>

以下是按掌机 160×128 画布生成的游戏画面预览；它们用于展示每款游戏的布局和操作提示，不替代实机照片。

<p align="center">
  <img src="assets/gallery/game-snake.svg" width="18%" alt="贪吃蛇游戏画面预览" />
  <img src="assets/gallery/game-breakout.svg" width="18%" alt="打砖块游戏画面预览" />
  <img src="assets/gallery/game-sokoban.svg" width="18%" alt="推箱子游戏画面预览" />
  <img src="assets/gallery/game-gomoku.svg" width="18%" alt="五子棋游戏画面预览" />
  <img src="assets/gallery/game-maze.svg" width="18%" alt="迷宫游戏画面预览" />
</p>
<p align="center">
  <img src="assets/gallery/game-racing.svg" width="18%" alt="赛车游戏画面预览" />
  <img src="assets/gallery/game-tetris.svg" width="18%" alt="俄罗斯方块游戏画面预览" />
  <img src="assets/gallery/game-air-battle.svg" width="18%" alt="飞机大战游戏画面预览" />
  <img src="assets/gallery/game-2048.svg" width="18%" alt="2048 游戏画面预览" />
  <img src="assets/gallery/game-pinball.svg" width="18%" alt="弹珠游戏画面预览" />
</p>
<p align="center">
  <img src="assets/gallery/game-star-run.svg" width="18%" alt="跑星星游戏画面预览" />
  <img src="assets/gallery/game-jump-quest.svg" width="18%" alt="跳跃游戏画面预览" />
  <img src="assets/gallery/game-pixel-duel.svg" width="18%" alt="像素对战游戏画面预览" />
  <img src="assets/gallery/game-text-quest.svg" width="18%" alt="文字冒险游戏画面预览" />
  <img src="assets/gallery/game-sudoku.svg" width="18%" alt="数独游戏画面预览" />
</p>
<p align="center">
  <img src="assets/gallery/game-catch-it.svg" width="18%" alt="接水果游戏画面预览" />
  <img src="assets/gallery/game-quiz-time.svg" width="18%" alt="答题游戏画面预览" />
  <img src="assets/gallery/game-dice-duel.svg" width="18%" alt="骰子对战游戏画面预览" />
  <img src="assets/gallery/game-memory.svg" width="18%" alt="记忆翻牌游戏画面预览" />
  <img src="assets/gallery/game-mines.svg" width="18%" alt="扫雷游戏画面预览" />
</p>
<p align="center">
  <img src="assets/gallery/game-pong.svg" width="18%" alt="Pong 游戏画面预览" />
</p>

| 项目 | 玩法与目标 |
| --- | --- |
| HARDWARE TEST | 逐项检查彩色屏幕、六个按键和蜂鸣器。 |
| SNAKE | 吃食物让蛇变长；速度会逐步加快，并保存高分排名。 |
| BREAKOUT | 移动挡板反弹小球，打掉全部砖块。 |
| SOKOBAN | 推动箱子到目标位置；离开时可保存关卡进度。 |
| GOMOKU | 支持双人对弈，或与不同难度的 AI 下五子棋。 |
| MAZE | 在每次不同的迷宫中找到出口；岔路走错会失去生命，每局有一次提示。 |
| RACING | 在不断加速的道路上躲开车辆，挑战更长的生存时间。 |
| TETRIS | 移动、旋转和快速落下方块；消行累积分数。 |
| AIR BATTLE | 驾驶战机射击敌人，收集强化并击败 50 架敌机。 |
| 2048 | 滑动数字方块并合并相同数字，冲击 2048。 |
| PINBALL | 发射小球、操控左右挡板、撞击弹簧得分。 |
| STAR RUN | 在限时关卡中移动并收集全部星星。 |
| JUMP QUEST | 从平台起跳、避开坠落，抵达终点旗帜。 |
| PIXEL DUEL | 在三场回合制战斗中选择攻击、魔法和治疗策略。 |
| TEXT QUEST | 通过文字选项探索冒险路线，安全抵达终点。 |
| SUDOKU | 在 9×9 数独盘上填入正确数字，完成整张棋盘。 |
| CATCH IT | 移动篮子接住苹果、躲开其他水果，完成五个目标。 |
| QUIZ TIME | 回答五道题，答对至少三题即可通过。 |
| DICE DUEL | 双人猜骰子点数；猜对对方失去一枚金币。 |
| MEMORY | 翻开卡片找出六组相同的图案。 |
| MINES | 标记地雷并打开所有安全格子。 |
| PONG | 控制挡板击回小球，先得五分获胜。 |
| BLOCK WORLD | 在无通关的俯视方块世界中移动、挖掘和放置方块；短按 B 退出，长按 B 查看分类背包。 |

## 开发新游戏

直接告诉 AI Agent 你想做的游戏，例如迷宫、俄罗斯方块或答题游戏。Agent 会创建、注册、测试并上传游戏；方向键用于选择或移动，A 是主要操作键，B 始终返回游戏菜单。

## 项目内容

- `skills/xiaomiao-recover`：掌机恢复与故障处理 skill
- `device/`：运行在掌机上的菜单、驱动和游戏
- `scripts/`：供 AI Agent 调用的恢复、烧录和上传工具
- `firmware/`：已实机验证的 MicroPython 固件
- `docs/`：硬件和开发参考资料

目标硬件固定为 ESP32-WROVER-B、4MB Flash、ST7735 160×128 小喵掌机。

## 开源与安全

项目包含一份已验证的官方 MicroPython 固件；不会包含原厂备份、游戏 ROM、账号凭证、Wi-Fi 密码或 API 密钥。硬件资料和上游代码继续遵守各自许可证。
