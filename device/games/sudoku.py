from games.sudoku_logic import SudokuGame
from games.save_state import confirm_exit, load_game, restore_game


CELL = 12
LEFT = 26
TOP = 17


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("SUDOKU", 2, 4, board.WHITE)
    display.text("A:NUM", 66, 4, board.YELLOW)
    display.text("B:EXIT", 112, 4, board.CYAN)

    display.fill_rect(LEFT - 1, TOP - 1, CELL * 9 + 2, CELL * 9 + 2, board.WHITE)
    for row in range(9):
        for column in range(9):
            x = LEFT + column * CELL
            y = TOP + row * CELL
            value = game.grid[row][column]
            selected = (row, column) == (game.row, game.column)
            if selected:
                display.fill_rect(x + 1, y + 1, CELL - 2, CELL - 2, board.BLUE)
            elif (row // 3 + column // 3) % 2:
                display.fill_rect(x + 1, y + 1, CELL - 2, CELL - 2, 0x2104)
            if value:
                if game.is_given(row, column):
                    color = board.WHITE
                elif game.is_valid_at(row, column):
                    color = board.YELLOW
                else:
                    color = board.RED
                display.text(str(value), x + 2, y + 2, color)
        if row in (2, 5):
            display.fill_rect(LEFT, TOP + (row + 1) * CELL - 1, CELL * 9, 2, board.WHITE)
    for column in (2, 5):
        display.fill_rect(LEFT + (column + 1) * CELL - 1, TOP, 2, CELL * 9, board.WHITE)

    if game.completed:
        display.fill_rect(27, 48, 106, 29, board.BLUE)
        display.text("SUDOKU CLEAR!", 32, 55, board.YELLOW)
        display.text("A:MENU", 52, 67, board.WHITE)
    display.show()


def run(board):
    game = SudokuGame()
    saved = load_game("sudoku")
    if saved:
        restore_game(game, saved)
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "sudoku", game)
            return
        if game.completed:
            if board.input.was_pressed("a"):
                return
            board.sleep_ms(15)
            continue
        moved = False
        if board.input.was_pressed("up"):
            game.move(-1, 0)
            moved = True
        elif board.input.was_pressed("down"):
            game.move(1, 0)
            moved = True
        elif board.input.was_pressed("left"):
            game.move(0, -1)
            moved = True
        elif board.input.was_pressed("right"):
            game.move(0, 1)
            moved = True
        elif board.input.was_pressed("a"):
            event = game.cycle_current()
            if event == "correct":
                board.tone(1000, 15)
            elif event == "wrong":
                board.tone(180, 35)
            elif event == "complete":
                board.tone(1500, 100)
            _draw(board, game)
        if moved:
            _draw(board, game)
        board.sleep_ms(8)
