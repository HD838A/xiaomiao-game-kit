from games.snake_logic import SnakeGame


CELL = 7
LEFT = 10
TOP = 20
INITIAL_INTERVAL_MS = 185
SPEEDUP_PER_POINT_MS = 3
MIN_INTERVAL_MS = 95


def _draw_border(display, board, game):
    width = game.WIDTH * CELL
    height = game.HEIGHT * CELL
    left = LEFT - 1
    top = TOP - 1
    display.fill_rect(left, top, width + 2, 1, board.CYAN)
    display.fill_rect(left, top + height + 1, width + 2, 1, board.CYAN)
    display.fill_rect(left, top, 1, height + 2, board.CYAN)
    display.fill_rect(left + width + 1, top, 1, height + 2, board.CYAN)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("SNAKE", 2, 4, board.GREEN)
    display.text(str(game.score), 120, 4, board.WHITE)
    _draw_border(display, board, game)

    if game.food:
        x, y = game.food
        display.fill_rect(LEFT + x * CELL, TOP + y * CELL, CELL - 1, CELL - 1, board.RED)

    for index, point in enumerate(game.snake):
        x, y = point
        color = board.YELLOW if index == 0 else board.GREEN
        display.fill_rect(LEFT + x * CELL, TOP + y * CELL, CELL - 1, CELL - 1, color)

    if not game.alive:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        display.text("GAME OVER", 44, 56, board.WHITE)
        display.text("A:RETRY", 48, 68, board.YELLOW)

    display.show()


def run(board):
    game = SnakeGame(board.ticks_ms())
    last_step = board.ticks_ms()
    _draw(board, game)

    while True:
        board.update()
        if board.input.was_pressed("b"):
            return

        if not game.alive:
            if board.input.was_pressed("a"):
                game.reset()
                last_step = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(10)
            continue

        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                game.turn(direction)

        now = board.ticks_ms()
        interval = max(
            MIN_INTERVAL_MS,
            INITIAL_INTERVAL_MS - game.score * SPEEDUP_PER_POINT_MS,
        )
        if board.ticks_diff(now, last_step) >= interval:
            result = game.step()
            last_step = now
            if result == "food":
                board.tone(1200, 22)
            elif result == "dead":
                board.tone(220, 100)
            _draw(board, game)

        board.sleep_ms(5)
