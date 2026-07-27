from games.catch_it_logic import CatchItGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 45


def _draw_basket(display, x, board):
    display.fill_rect(x - 12, 102, 25, 8, board.YELLOW)
    display.fill_rect(x - 9, 110, 19, 4, 0xFC60)
    display.fill_rect(x - 15, 99, 4, 5, board.WHITE)
    display.fill_rect(x + 12, 99, 4, 5, board.WHITE)


def _draw_fruit(display, x, y, fruit, board):
    if fruit == CatchItGame.APPLE:
        display.fill_rect(x - 4, y - 3, 9, 7, board.RED)
        display.fill_rect(x - 2, y - 5, 3, 2, board.GREEN)
        display.fill_rect(x, y - 6, 2, 2, board.WHITE)
    elif fruit == CatchItGame.ORANGE:
        display.fill_rect(x - 4, y - 3, 9, 7, 0xFD20)
        display.fill_rect(x - 1, y - 5, 3, 2, board.GREEN)
    elif fruit == CatchItGame.BANANA:
        display.fill_rect(x - 4, y - 4, 3, 7, board.YELLOW)
        display.fill_rect(x - 1, y + 1, 6, 3, board.YELLOW)
        display.fill_rect(x + 3, y - 2, 3, 4, board.YELLOW)
    else:
        display.fill_rect(x - 4, y - 4, 4, 4, 0x801F)
        display.fill_rect(x, y - 4, 4, 4, 0x801F)
        display.fill_rect(x - 2, y, 4, 4, 0x801F)
        display.fill_rect(x - 1, y - 6, 2, 2, board.GREEN)


def _draw(board, game):
    display = board.display
    display.fill(0x0010)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("CATCH %d/5" % game.level, 2, 4, board.WHITE)
    display.text("L:%d" % game.lives, 72, 4, board.RED)
    display.text("%d/%d" % (game.caught, game.goal), 108, 4, board.YELLOW)
    display.fill_rect(0, 115, board.WIDTH, 2, board.GREEN)
    for x, y, fruit in game.items:
        _draw_fruit(display, x, y, fruit, board)
    _draw_basket(display, game.player_x, board)

    if game.cleared or game.over:
        display.fill_rect(27, 48, 106, 30, board.BLUE)
        if game.cleared and game.level == 5:
            display.text("ALL CAUGHT!", 40, 55, board.YELLOW)
            display.text("A:MENU", 52, 68, board.WHITE)
        elif game.cleared:
            display.text("LEVEL CLEAR", 40, 55, board.YELLOW)
            display.text("A:NEXT", 52, 68, board.WHITE)
        else:
            display.text("GAME OVER", 44, 55, board.RED)
            display.text("A:RETRY", 48, 68, board.YELLOW)
    else:
        display.text("L/R:MOVE B:EXIT", 16, 118, board.CYAN)
    display.show()


def run(board):
    game = CatchItGame(seed=board.ticks_ms())
    saved = load_game("catch_it")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "catch_it", game)
            return
        if game.cleared:
            if board.input.was_pressed("a"):
                if game.next_level() == "complete":
                    return
                last_frame = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(15)
            continue
        if game.over:
            if board.input.was_pressed("a"):
                game.reset_level()
                last_frame = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(15)
            continue

        if board.input.is_down("left"):
            game.move(-game.PLAYER_SPEED)
        if board.input.is_down("right"):
            game.move(game.PLAYER_SPEED)
        now = board.ticks_ms()
        if board.ticks_diff(now, last_frame) >= FRAME_MS:
            event = game.step()
            last_frame = now
            if event == "apple":
                board.tone(1300, 18)
            elif event == "bad_fruit":
                board.tone(220, 70)
            elif event == "clear":
                board.tone(1500, 100)
            elif event == "over":
                board.tone(180, 120)
        _draw(board, game)
        board.sleep_ms(5)
