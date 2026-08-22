from games.minesweeper_logic import MinesweeperGame
from games.save_state import confirm_exit, load_game, restore_game


CELL_W = 18
CELL_H = 15
GRID_X = 4
GRID_Y = 20
NUMBER_COLORS = (0x0000, 0x001F, 0x07E0, 0xF800, 0xF81F, 0xFD20, 0x07FF, 0x780F, 0xFFFF)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("MINES", 3, 4, board.CYAN)
    display.text("F:%d" % len(game.flagged), 57, 4, board.YELLOW)
    display.text("M:%d" % game.remaining_mines, 104, 4, board.GREEN)

    for index in range(game.CELL_COUNT):
        row, column = divmod(index, game.WIDTH)
        x = GRID_X + column * CELL_W
        y = GRID_Y + row * CELL_H
        if index in game.revealed:
            color = 0xBDF7
            display.fill_rect(x, y, CELL_W - 1, CELL_H - 1, color)
            if index in game.mines:
                display.text("*", x + 6, y + 3, board.RED)
            elif game.numbers[index]:
                display.text(str(game.numbers[index]), x + 6, y + 3, NUMBER_COLORS[game.numbers[index]])
        elif index in game.flagged:
            display.fill_rect(x, y, CELL_W - 1, CELL_H - 1, board.RED)
            display.text("F", x + 5, y + 3, board.WHITE)
        else:
            display.fill_rect(x, y, CELL_W - 1, CELL_H - 1, 0x4208)
        if index == game.cursor:
            # 双层高对比选中框：浅色已揭开格子上也不会和背景融在一起。
            display.rect(x - 1, y - 1, CELL_W + 1, CELL_H + 1, board.BLACK)
            display.rect(x, y, CELL_W - 1, CELL_H - 1, board.YELLOW)

    if not game.alive or game.won:
        display.fill_rect(28, 49, 104, 31, board.BLUE)
        display.text("YOU WIN!" if game.won else "BOOM!", 54, 55, board.YELLOW if game.won else board.RED)
        display.text("A:RETRY", 50, 69, board.WHITE)
    else:
        display.text("A OPEN  HOLD FLAG", 8, 114, board.CYAN)
    display.show()


def run(board):
    game = MinesweeperGame(board.ticks_ms())
    saved = load_game("minesweeper")
    if saved:
        restore_game(game, saved)
    _draw(board, game)
    a_started = None

    while True:
        board.update()
        now = board.ticks_ms()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "minesweeper", game)
            return
        if board.input.was_pressed("a"):
            a_started = now
        if board.input.was_released("a") and a_started is not None:
            held_ms = board.ticks_diff(now, a_started)
            a_started = None
            if not game.alive or game.won:
                if held_ms < 450:
                    game.reset()
                    _draw(board, game)
            elif held_ms >= 450:
                event = game.toggle_flag()
                if event:
                    board.tone(520 if event == "flag" else 360, 35)
                _draw(board, game)
            else:
                event = game.reveal()
                if event == "mine":
                    board.tone(180, 130)
                elif event == "win":
                    board.tone(1400, 120)
                elif event == "reveal":
                    board.tone(850, 18)
                _draw(board, game)
        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                game.move(direction)
                _draw(board, game)
                break
        board.sleep_ms(12)
