from games.game2048_logic import Game2048
from games.save_state import confirm_exit, load_game, restore_game


CELL = 25
LEFT = 30
TOP = 19
TILE_COLORS = {
    2: 0x4208, 4: 0x528A, 8: 0xFD20, 16: 0xFC60, 32: 0xF800,
    64: 0xC81F, 128: 0x801F, 256: 0x001F, 512: 0x03EF,
    1024: 0x07E0, 2048: 0xFFE0,
}


def _tile_text(value):
    if value >= 1024:
        return "%dK" % (value // 1024)
    return str(value)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("2048", 2, 4, board.WHITE)
    display.text("S:%d" % game.score, 88, 4, board.YELLOW)
    display.fill_rect(LEFT - 2, TOP - 2, CELL * 4 + 4, CELL * 4 + 4, 0x2104)
    for y, row in enumerate(game.board):
        for x, value in enumerate(row):
            px = LEFT + x * CELL
            py = TOP + y * CELL
            color = TILE_COLORS.get(value, board.WHITE)
            display.fill_rect(px, py, CELL - 2, CELL - 2, color if value else 0x4208)
            if value:
                label = _tile_text(value)
                text_x = px + (CELL - len(label) * 8) // 2
                display.text(label, text_x, py + 8, board.BLACK if value >= 8 else board.WHITE)

    if game.won or game.over:
        display.fill_rect(24, 49, 112, 30, board.BLUE)
        display.text("YOU WIN!" if game.won else "GAME OVER", 44, 55, board.WHITE)
        display.text("A:RETRY", 52, 68, board.YELLOW)
    else:
        display.text("ARROWS:MOVE B:EXIT", 8, 116, board.CYAN)
    display.show()


def run(board):
    game = Game2048(board.ticks_ms())
    saved = load_game("game2048")
    if saved:
        restore_game(game, saved)
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "game2048", game)
            return
        if game.won or game.over:
            if board.input.was_pressed("a"):
                game.reset()
                _draw(board, game)
            board.sleep_ms(15)
            continue
        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                event = game.move(direction)
                if event == "move":
                    board.tone(850, 15)
                elif event == "win":
                    board.tone(1450, 110)
                elif event == "over":
                    board.tone(180, 100)
                _draw(board, game)
                break
        board.sleep_ms(8)
