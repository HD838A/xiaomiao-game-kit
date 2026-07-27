from games.gomoku_logic import GomokuGame
from games.save_state import confirm_exit, load_game, restore_game


CELL = 7
LEFT = 31
TOP = 18
STONE = 5


def _mode_menu(board, selected):
    display = board.display
    display.fill(board.BLACK)
    display.text("GOMOKU", 48, 12, board.WHITE)
    choices = ("VS AI", "2 PLAYERS")
    for index, label in enumerate(choices):
        y = 47 + index * 20
        color = board.YELLOW if index == selected else board.WHITE
        display.text(">" if index == selected else " ", 32, y, color)
        display.text(label, 48, y, color)
    display.text("A:SELECT", 28, 98, board.GREEN)
    display.text("B:BACK", 40, 112, board.GREEN)
    display.show()


def _select_mode(board):
    selected = 0
    _mode_menu(board, selected)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            return None
        if board.input.was_pressed("up") or board.input.was_pressed("down"):
            selected = 1 - selected
            board.tone(700, 18)
            _mode_menu(board, selected)
        elif board.input.was_pressed("a"):
            board.tone(1050, 30)
            return (
                GomokuGame.MODE_AI
                if selected == 0
                else GomokuGame.MODE_TWO_PLAYER
            )
        board.sleep_ms(20)


def _difficulty_menu(board, selected):
    display = board.display
    display.fill(board.BLACK)
    display.text("AI LEVEL", 48, 12, board.WHITE)
    choices = ("EASY", "NORMAL", "HARD")
    for index, label in enumerate(choices):
        y = 40 + index * 18
        color = board.YELLOW if index == selected else board.WHITE
        display.text(">" if index == selected else " ", 32, y, color)
        display.text(label, 48, y, color)
    display.text("A:SELECT", 28, 102, board.GREEN)
    display.text("B:BACK", 40, 114, board.GREEN)
    display.show()


def _select_difficulty(board):
    selected = 1
    _difficulty_menu(board, selected)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            return None
        if board.input.was_pressed("up"):
            selected = (selected - 1) % 3
            board.tone(700, 18)
            _difficulty_menu(board, selected)
        elif board.input.was_pressed("down"):
            selected = (selected + 1) % 3
            board.tone(700, 18)
            _difficulty_menu(board, selected)
        elif board.input.was_pressed("a"):
            board.tone(1050, 30)
            return GomokuGame.DIFFICULTIES[selected]
        board.sleep_ms(20)


def _point(x, y):
    return LEFT + x * CELL, TOP + y * CELL


def _draw(board, game, cursor):
    display = board.display
    display.fill(board.GREEN)
    display.fill_rect(0, 0, board.WIDTH, 15, board.BLUE)
    display.text("GOMOKU", 2, 4, board.WHITE)
    mode = (
        "AI-" + game.difficulty[0].upper()
        if game.mode == GomokuGame.MODE_AI
        else "2P"
    )
    turn = "B" if game.current == GomokuGame.BLACK else "W"
    display.text(mode + " " + turn, 112, 4, board.WHITE)

    span = (GomokuGame.SIZE - 1) * CELL
    for index in range(GomokuGame.SIZE):
        offset = index * CELL
        display.hline(LEFT, TOP + offset, span + 1, board.BLACK)
        display.vline(LEFT + offset, TOP, span + 1, board.BLACK)

    for y in range(GomokuGame.SIZE):
        for x in range(GomokuGame.SIZE):
            stone = game.board[y][x]
            if stone:
                px, py = _point(x, y)
                color = board.BLACK if stone == GomokuGame.BLACK else board.WHITE
                display.fill_rect(px - 2, py - 2, STONE, STONE, color)

    if not game.winner and not game.draw:
        px, py = _point(cursor[0], cursor[1])
        display.rect(px - 3, py - 3, 7, 7, board.RED)

    if game.winner or game.draw:
        display.fill_rect(26, 52, 108, 27, board.BLUE)
        if game.draw:
            message = "DRAW"
        else:
            message = "BLACK WINS" if game.winner == GomokuGame.BLACK else "WHITE WINS"
        display.text(message, 42, 57, board.WHITE)
        display.text("A:RETRY", 48, 68, board.YELLOW)
    display.show()


def run(board):
    saved = load_game("gomoku")
    if saved:
        game_state = saved["game"]
        game = GomokuGame(
            game_state.get("mode", GomokuGame.MODE_AI),
            game_state.get("difficulty", GomokuGame.NORMAL),
        )
        extra = restore_game(game, saved)
        cursor = extra.get("cursor", [GomokuGame.SIZE // 2, GomokuGame.SIZE // 2])
    else:
        mode = _select_mode(board)
        if mode is None:
            return

        difficulty = GomokuGame.NORMAL
        if mode == GomokuGame.MODE_AI:
            difficulty = _select_difficulty(board)
            if difficulty is None:
                return
        game = GomokuGame(mode, difficulty)
        cursor = [GomokuGame.SIZE // 2, GomokuGame.SIZE // 2]
    _draw(board, game, cursor)
    directions = {
        "up": (0, -1),
        "down": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }

    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(
                board, lambda: _draw(board, game, cursor), "gomoku", game,
                {"cursor": cursor},
            )
            return

        if game.winner or game.draw:
            if board.input.was_pressed("a"):
                game.reset()
                cursor = [GomokuGame.SIZE // 2, GomokuGame.SIZE // 2]
                board.tone(700, 25)
                _draw(board, game, cursor)
            board.sleep_ms(20)
            continue

        moved = False
        for name, delta in directions.items():
            if board.input.was_pressed(name):
                cursor[0] = max(0, min(GomokuGame.SIZE - 1, cursor[0] + delta[0]))
                cursor[1] = max(0, min(GomokuGame.SIZE - 1, cursor[1] + delta[1]))
                board.tone(650, 10)
                moved = True
                break
        if moved:
            _draw(board, game, cursor)
        elif board.input.was_pressed("a"):
            result = game.place(cursor[0], cursor[1])
            if result == "invalid":
                board.tone(180, 18)
            else:
                board.tone(1100 if result == "win" else 820, 25)
                if (
                    result == "move"
                    and mode == GomokuGame.MODE_AI
                    and game.current == GomokuGame.WHITE
                ):
                    ai_result = game.choose_ai_move()
                    if ai_result[2] == "win":
                        board.tone(260, 60)
                    else:
                        board.tone(680, 20)
            _draw(board, game, cursor)
        board.sleep_ms(20)
