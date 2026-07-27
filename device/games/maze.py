from games.maze_logic import MazeGame
from games.save_state import confirm_exit, load_game, restore_game


CELL = 7
TOP = 18
REPEAT_MS = 90
DIRECTION_NAMES = ("up", "down", "left", "right")
DIRECTION_STEPS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
ARROW_PIXELS = {
    "up": (
        (2, 0), (1, 1), (2, 1), (3, 1), (0, 2),
        (1, 2), (2, 2), (3, 2), (4, 2), (2, 3), (2, 4),
    ),
    "down": (
        (2, 0), (2, 1), (0, 2), (1, 2), (2, 2),
        (3, 2), (4, 2), (1, 3), (2, 3), (3, 3), (2, 4),
    ),
    "left": (
        (2, 0), (1, 1), (0, 2), (1, 2), (2, 2),
        (3, 2), (4, 2), (1, 3), (2, 4),
    ),
    "right": (
        (2, 0), (3, 1), (0, 2), (1, 2), (2, 2),
        (3, 2), (4, 2), (3, 3), (2, 4),
    ),
}


def _draw_arrow(display, x, y, direction, color):
    for offset_x, offset_y in ARROW_PIXELS[direction]:
        display.fill_rect(x + offset_x, y + offset_y, 1, 1, color)


def _arrow_cell(player, direction):
    dx, dy = DIRECTION_STEPS[direction]
    return player[0] + dx, player[1] + dy


def _draw(board, game, hint=None):
    display = board.display
    display.fill(board.BLACK)
    display.text("MAZE %d/%d" % (game.level_number, len(game.levels)), 2, 4, board.WHITE)
    display.text("L:%d" % game.lives, 126, 4, board.RED)

    left = (board.WIDTH - game.width * CELL) // 2
    for y in range(game.height):
        for x in range(game.width):
            px = left + x * CELL
            py = TOP + y * CELL
            point = (x, y)
            if point in game.walls:
                display.fill_rect(px, py, CELL, CELL, board.BLUE)
            elif point == game.goal:
                display.fill_rect(px + 2, py + 2, CELL - 4, CELL - 4, board.GREEN)
            elif point == game.start:
                display.fill_rect(px + 3, py + 3, 2, 2, board.WHITE)

    player_x, player_y = game.player
    display.fill_rect(
        left + player_x * CELL + 1,
        TOP + player_y * CELL + 1,
        CELL - 2,
        CELL - 2,
        board.YELLOW,
    )
    if hint is not None:
        arrow_x, arrow_y = _arrow_cell(game.player, hint)
        # Draw in the next, black corridor cell, not over the player marker.
        _draw_arrow(
            display,
            left + arrow_x * CELL + 1,
            TOP + arrow_y * CELL + 1,
            hint,
            board.YELLOW,
        )

    if game.cleared:
        display.fill_rect(28, 50, 104, 30, board.GREEN)
        message = "ALL CLEAR" if game.level_index + 1 == len(game.levels) else "LEVEL CLEAR"
        display.text(message, 40, 56, board.BLACK)
        display.text("A:NEXT", 52, 68, board.BLACK)
    else:
        if game.hint_available:
            display.text("A:HINT", 2, 116, board.CYAN)
        display.text("B:EXIT", 104, 116, board.CYAN)
    display.show()


def run(board):
    # Mix the current board clock with MazeGame's session nonce so reopening
    # the game always gets a different, rule-compliant campaign.
    game = MazeGame(seed=board.ticks_ms())
    saved = load_game("maze")
    if saved:
        restore_game(game, saved)
    last_move = board.ticks_ms()
    stopped_directions = set()
    _draw(board, game)

    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "maze", game)
            return

        if game.cleared:
            if board.input.was_pressed("a"):
                if game.next_level() == "complete":
                    return
                board.tone(1100, 35)
                _draw(board, game)
            board.sleep_ms(20)
            continue

        if board.input.was_pressed("a"):
            hint = game.use_hint()
            if hint is not None:
                board.tone(1050, 35)
                _draw(board, game, hint)
                board.sleep_ms(850)
                _draw(board, game)
            board.sleep_ms(20)
            continue

        for name in DIRECTION_NAMES:
            if not board.input.is_down(name):
                stopped_directions.discard(name)

        direction = None
        for name in DIRECTION_NAMES:
            if board.input.was_pressed(name) and name not in stopped_directions:
                direction = name
                break
        now = board.ticks_ms()
        if direction is None and board.ticks_diff(now, last_move) >= REPEAT_MS:
            for name in DIRECTION_NAMES:
                if board.input.is_down(name) and name not in stopped_directions:
                    direction = name
                    break

        if direction is not None:
            result = game.move(direction)
            last_move = now
            if result == "wall":
                stopped_directions.add(direction)
            elif result == "lost_life":
                # Resetting to the start must also end a held movement.  Without
                # this, a long press immediately walks the new life forward.
                for name in DIRECTION_NAMES:
                    if board.input.is_down(name):
                        stopped_directions.add(name)
                board.tone(240, 100)
            elif result == "game_over":
                board.tone(180, 180)
                display = board.display
                display.fill_rect(28, 50, 104, 30, board.RED)
                display.text("GAME OVER", 44, 58, board.WHITE)
                display.show()
                board.sleep_ms(1000)
                return "home"
            elif result == "clear":
                board.tone(1300, 70)
            _draw(board, game)

        board.sleep_ms(20)
