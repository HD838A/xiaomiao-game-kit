"""Copy this module or use scripts/new_game.py to create a game."""


def run(board):
    x = 76
    y = 58
    color = board.YELLOW

    while True:
        board.update()

        if board.input.was_pressed("b"):
            return
        if board.input.is_down("left"):
            x = max(0, x - 2)
        if board.input.is_down("right"):
            x = min(board.WIDTH - 8, x + 2)
        if board.input.is_down("up"):
            y = max(18, y - 2)
        if board.input.is_down("down"):
            y = min(board.HEIGHT - 8, y + 2)
        if board.input.was_pressed("a"):
            color = board.CYAN if color == board.YELLOW else board.YELLOW
            board.tone(880, 20)

        display = board.display
        display.fill(board.BLACK)
        display.text("NEW GAME", 44, 5, board.WHITE)
        display.fill_rect(x, y, 8, 8, color)
        display.text("B:BACK", 104, 116, board.GREEN)
        display.show()
        board.sleep_ms(33)
