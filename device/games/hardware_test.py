BUTTONS = ("up", "down", "left", "right", "a", "b")


def _draw(board):
    display = board.display
    display.fill(board.BLACK)
    display.text("HARDWARE TEST", 24, 5, board.WHITE)

    colors = (
        board.RED,
        board.GREEN,
        board.BLUE,
        board.YELLOW,
        board.CYAN,
    )
    for index, color in enumerate(colors):
        display.fill_rect(index * 32, 20, 32, 18, color)

    display.text("PRESS BUTTONS", 24, 48, board.CYAN)
    for index, name in enumerate(BUTTONS):
        x = 8 + (index % 3) * 52
        y = 66 + (index // 3) * 18
        active = board.input.is_down(name)
        color = board.YELLOW if active else board.WHITE
        display.text(name.upper(), x, y, color)

    display.text("A:BEEP", 8, 112, board.GREEN)
    display.text("B:BACK", 96, 112, board.GREEN)
    display.show()


def run(board):
    _draw(board)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            return
        if board.input.was_pressed("a"):
            board.tone(880, 100)
        _draw(board)
        board.sleep_ms(30)
