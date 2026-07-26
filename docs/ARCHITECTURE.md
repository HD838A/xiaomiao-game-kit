# 架构

本页只提供架构速览。完整硬件、固件、API、部署与故障诊断见 [技术开发手册](TECHNICAL_GUIDE.md)。

## 分层

```text
Launcher / Games
       │
       ▼
Board API
 ├─ Input
 ├─ Display
 └─ Buzzer
       │
       ▼
MicroPython / ESP32
```

`board.py` 是游戏唯一需要认识的硬件入口。游戏不应自行重复创建 SPI、GPIO 或 PWM 对象。

## 游戏生命周期

1. 启动器动态导入游戏模块。
2. 调用游戏的 `run(board)`。
3. 游戏使用 B 键返回。
4. 启动器删除模块引用并执行 `gc.collect()`。
5. 重新绘制游戏列表。

## 逻辑与渲染分离

`*_logic.py` 必须是纯 Python：

- 不导入 `machine`
- 不导入 `framebuf`
- 不直接访问时间或随机硬件
- 状态变化由明确的方法触发

设备端 `snake.py`、`breakout.py` 负责：

- 输入
- 时间步进
- 绘制
- 音效
- 返回启动器

## 坐标与颜色

- 屏幕逻辑尺寸：160×128
- RGB565
- 左上角：`(0, 0)`
- 启动器和游戏仅使用横屏
