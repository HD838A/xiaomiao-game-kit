from games.sokoban_logic import SokobanGame


CELL = 8
TOP = 18
SAVE_FILE = "/sokoban_progress.dat"


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("SOKOBAN %d/%d" % (game.level_number, len(game.levels)), 2, 4, board.WHITE)
    display.text("M:%d" % game.moves, 118, 4, board.YELLOW)

    left = (board.WIDTH - game.width * CELL) // 2
    for y in range(game.height):
        for x in range(game.width):
            px = left + x * CELL
            py = TOP + y * CELL
            point = (x, y)
            if point in game.walls:
                display.fill_rect(px, py, CELL, CELL, board.BLUE)
                display.fill_rect(px + 1, py + 1, CELL - 2, CELL - 2, board.CYAN)
            elif point in game.targets:
                display.fill_rect(px + 2, py + 2, CELL - 4, CELL - 4, board.RED)

            if point in game.boxes:
                color = board.GREEN if point in game.targets else board.YELLOW
                display.fill_rect(px + 1, py + 1, CELL - 2, CELL - 2, color)

    player_x, player_y = game.player
    display.fill_rect(
        left + player_x * CELL + 2,
        TOP + player_y * CELL + 1,
        CELL - 4,
        CELL - 3,
        board.CYAN,
    )

    if game.completed:
        display.fill_rect(32, 51, 96, 29, board.GREEN)
        message = "ALL CLEAR" if game.level_index + 1 == len(game.levels) else "CLEAR"
        display.text(message, 48, 56, board.BLACK)
        display.text("A:NEXT", 52, 68, board.BLACK)
    else:
        display.text("A:RESET B:EXIT", 20, 116, board.GREEN)
    display.show()


def _load_progress(game):
    try:
        with open(SAVE_FILE, "r") as save_file:
            return game.restore_progress(save_file.read())
    except OSError:
        return False


def _save_progress(game):
    try:
        with open(SAVE_FILE, "w") as save_file:
            save_file.write(game.serialize_progress())
        return True
    except OSError:
        return False


def _discard_progress():
    try:
        with open(SAVE_FILE, "w") as save_file:
            save_file.write("NONE")
    except OSError:
        pass


def _confirm_exit(board, game):
    _draw(board, game)
    display = board.display
    display.fill_rect(24, 49, 112, 31, board.BLUE)
    display.text("SAVE PROGRESS?", 28, 54, board.WHITE)
    display.text("A:YES  B:NO", 36, 68, board.YELLOW)
    display.show()

    while True:
        board.update()
        if board.input.was_pressed("a"):
            saved = _save_progress(game)
            board.tone(1000 if saved else 180, 35)
            return
        if board.input.was_pressed("b"):
            _discard_progress()
            board.tone(440, 20)
            return
        board.sleep_ms(20)


def run(board):
    game = SokobanGame()
    _load_progress(game)
    _draw(board, game)

    while True:
        board.update()
        if board.input.was_pressed("b"):
            _confirm_exit(board, game)
            return

        if game.completed:
            if board.input.was_pressed("a"):
                game.next_level()
                board.tone(1050, 35)
                _draw(board, game)
            board.sleep_ms(20)
            continue

        if board.input.was_pressed("a"):
            game.reset()
            board.tone(440, 20)
            _draw(board, game)
            board.sleep_ms(20)
            continue

        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                result = game.move(direction)
                if result == "blocked":
                    board.tone(180, 12)
                elif result == "complete":
                    board.tone(1300, 70)
                else:
                    board.tone(780 if result == "push" else 620, 12)
                _draw(board, game)
                break

        board.sleep_ms(20)
