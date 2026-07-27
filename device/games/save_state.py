"""面向小喵掌机小游戏的轻量级完整状态存档。"""


def _path(game_id):
    return "/game_save_%s.dat" % game_id


def load_game(game_id, path=None):
    """读取指定游戏的存档；不存在或损坏时返回 None。"""
    try:
        with open(path or _path(game_id), "r") as save_file:
            payload = eval(save_file.read())
        if isinstance(payload, dict) and isinstance(payload.get("game"), dict):
            return payload
    except Exception:
        pass
    return None


def restore_game(game, payload):
    """把已读取的完整游戏对象状态恢复到新建实例。"""
    # MicroPython 的实例 __dict__ 不支持 dict.update，逐字段赋值可在
    # CPython 和掌机固件上保持一致。
    for name, value in payload["game"].items():
        setattr(game, name, value)
    extra = payload.get("extra", {})
    return extra if isinstance(extra, dict) else {}


def save_game(game_id, game, extra=None, path=None):
    """保存游戏所有实例字段，以及运行器提供的额外状态。"""
    payload = {"game": game.__dict__, "extra": extra or {}}
    try:
        with open(path or _path(game_id), "w") as save_file:
            save_file.write(repr(payload))
        return True
    except OSError:
        return False


def discard_game(game_id, path=None):
    """清除旧进度；保留文件占位以避免依赖删除文件。"""
    try:
        with open(path or _path(game_id), "w") as save_file:
            save_file.write("NONE")
    except OSError:
        pass


def confirm_exit(board, redraw, game_id, game, extra=None):
    """显示统一退出确认页。A 保存，B 放弃存档。"""
    redraw()
    display = board.display
    display.fill_rect(24, 49, 112, 31, board.BLUE)
    display.text("SAVE PROGRESS?", 28, 54, board.WHITE)
    display.text("A:YES  B:NO", 36, 68, board.YELLOW)
    display.show()

    while True:
        board.update()
        if board.input.was_pressed("a"):
            saved = save_game(game_id, game, extra)
            board.tone(1000 if saved else 180, 35)
            return saved
        if board.input.was_pressed("b"):
            discard_game(game_id)
            board.tone(440, 20)
            return False
        board.sleep_ms(20)
