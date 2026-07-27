from games.tetris_logic import TetrisGame
from games.save_state import confirm_exit, load_game, restore_game


CELL = 7
LEFT = 45
TOP = 17
FALL_MS = 520
COLORS = (0, 0x07FF, 0xFFE0, 0xC81F, 0x07E0, 0xF800, 0xFD20, 0x001F)


def _draw_cell(display, x, y, color):
    display.fill_rect(LEFT + x * CELL, TOP + y * CELL, CELL - 1, CELL - 1, color)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("TETRIS", 2, 4, board.CYAN)
    display.text("S:%d" % game.score, 112, 4, board.WHITE)

    width = game.WIDTH * CELL
    height = game.HEIGHT * CELL
    display.rect(LEFT - 1, TOP - 1, width + 2, height + 2, board.WHITE)
    for y, row in enumerate(game.board):
        for x, value in enumerate(row):
            if value:
                _draw_cell(display, x, y, COLORS[value])
    if not game.over and not game.won:
        color = COLORS[game.piece_index + 1]
        for x, y in game.cells():
            _draw_cell(display, x, y, color)

    if game.won or game.over:
        display.fill_rect(29, 50, 102, 30, board.BLUE)
        display.text("YOU WIN!" if game.won else "GAME OVER", 43, 56, board.WHITE)
        display.text("A:RETRY", 48, 68, board.YELLOW)
    else:
        display.text("A:ROT D:DROP", 2, 118, board.CYAN)
        display.text("L/R:MOVE", 90, 118, board.CYAN)
    display.show()


def _handle_event(board, event):
    if event == "clear":
        board.tone(1100, 40)
    elif event == "win":
        board.tone(1450, 110)
    elif event == "game_over":
        board.tone(180, 100)
    elif event == "lock":
        board.tone(650, 8)


def run(board):
    game = TetrisGame(board.ticks_ms())
    saved = load_game("tetris")
    if saved:
        restore_game(game, saved)
    last_fall = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "tetris", game)
            return

        if game.won or game.over:
            if board.input.was_pressed("a"):
                game.reset()
                last_fall = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(15)
            continue

        changed = False
        event = None
        if board.input.was_pressed("left"):
            changed = game.move(-1, 0)
        elif board.input.was_pressed("right"):
            changed = game.move(1, 0)
        elif board.input.was_pressed("a"):
            changed = game.rotate()
        elif board.input.was_pressed("down"):
            event = game.hard_drop()
            changed = True
            last_fall = board.ticks_ms()

        now = board.ticks_ms()
        if event is None and board.ticks_diff(now, last_fall) >= FALL_MS:
            event = game.step()
            changed = True
            last_fall = now
        if event is not None:
            _handle_event(board, event)
        if changed:
            _draw(board, game)
        board.sleep_ms(8)
