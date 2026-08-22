from games.memory_match_logic import MemoryMatchGame
from games.save_state import confirm_exit, load_game, restore_game


CARD_COLORS = (0xF800, 0xFD20, 0xFFE0, 0x07E0, 0x07FF, 0xF81F)
CARD_W = 35
CARD_H = 27
CARD_GAP = 4
CARD_X = 3
CARD_Y = 22


def _draw_card(display, board, game, index):
    row, column = divmod(index, game.COLUMNS)
    x = CARD_X + column * (CARD_W + CARD_GAP)
    y = CARD_Y + row * (CARD_H + CARD_GAP)
    selected = index == game.cursor
    if index in game.revealed:
        display.fill_rect(x, y, CARD_W, CARD_H, CARD_COLORS[game.deck[index]])
        display.text(str(game.deck[index] + 1), x + 15, y + 8, board.BLACK)
    else:
        display.fill_rect(x, y, CARD_W, CARD_H, 0x39E7)
        display.text("?", x + 15, y + 8, board.WHITE)
    if selected:
        display.rect(x - 1, y - 1, CARD_W + 2, CARD_H + 2, board.WHITE)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("MEMORY", 3, 4, board.CYAN)
    display.text("P:%d/6" % game.matched_pairs, 72, 4, board.GREEN)
    display.text("M:%d" % game.moves, 122, 4, board.YELLOW)

    for index in range(len(game.deck)):
        _draw_card(display, board, game, index)

    if game.cleared:
        display.fill_rect(22, 47, 116, 35, board.BLUE)
        display.text("ALL MATCHED!", 34, 53, board.YELLOW)
        display.text("A:RETRY", 50, 68, board.WHITE)
    else:
        display.text("ARROWS:MOVE A:FLIP", 5, 114, board.CYAN)
        display.text("B:BACK", 112, 114, board.GREEN)
    display.show()


def run(board):
    game = MemoryMatchGame(board.ticks_ms())
    saved = load_game("memory_match")
    if saved:
        restore_game(game, saved)
    _draw(board, game)

    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "memory_match", game)
            return
        if game.cleared:
            if board.input.was_pressed("a"):
                game.reset()
                _draw(board, game)
            board.sleep_ms(20)
            continue
        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                game.move(direction)
                _draw(board, game)
                break
        if board.input.was_pressed("a"):
            event = game.flip()
            if event == "first":
                board.tone(880, 25)
            elif event == "match":
                board.tone(1200, 45)
            elif event == "mismatch":
                _draw(board, game)
                board.tone(220, 45)
                board.sleep_ms(450)
                game.resolve_mismatch()
            elif event == "clear":
                board.tone(1500, 120)
            _draw(board, game)
        board.sleep_ms(12)
