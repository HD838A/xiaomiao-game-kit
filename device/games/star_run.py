from games.star_run_logic import StarRunGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 45


def _draw_player(display, x, board):
    display.fill_rect(x - 7, 101, 15, 7, board.CYAN)
    display.fill_rect(x - 3, 97, 7, 5, board.CYAN)
    display.fill_rect(x - 9, 108, 4, 3, board.WHITE)
    display.fill_rect(x + 5, 108, 4, 3, board.WHITE)


def _draw_star(display, x, y, board):
    display.fill_rect(x - 1, y - 4, 3, 9, board.YELLOW)
    display.fill_rect(x - 4, y - 1, 9, 3, board.YELLOW)


def _draw_bomb(display, x, y, board):
    display.fill_rect(x - 4, y - 4, 9, 9, board.RED)
    display.fill_rect(x - 1, y - 6, 3, 3, board.WHITE)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("STAR %d/5" % game.level, 2, 4, board.WHITE)
    display.text("L:%d" % game.lives, 70, 4, board.RED)
    display.text("%d/%d" % (game.stars, game.goal), 98, 4, board.YELLOW)
    display.text("T:%d" % game.seconds_left, 126, 4, board.CYAN)
    display.fill_rect(0, 113, board.WIDTH, 3, board.GREEN)
    for x, y, bomb in game.items:
        if bomb:
            _draw_bomb(display, x, y, board)
        else:
            _draw_star(display, x, y, board)
    _draw_player(display, game.player_x, board)

    if game.cleared:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        display.text("ALL CLEAR" if game.level == 5 else "LEVEL CLEAR", 40, 56, board.WHITE)
        display.text("A:NEXT", 52, 68, board.YELLOW)
    elif game.over:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        display.text("TIME UP" if game.timed_out else "GAME OVER", 52 if game.timed_out else 44, 56, board.WHITE)
        display.text("A:RETRY", 52, 68, board.YELLOW)
    else:
        display.text("L/R:MOVE B:EXIT", 16, 116, board.CYAN)
    display.show()


def run(board):
    game = StarRunGame(seed=board.ticks_ms())
    saved = load_game("star_run")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "star_run", game)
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
            elapsed_ms = board.ticks_diff(now, last_frame)
            event = game.step(elapsed_ms)
            last_frame = now
            if event == "star":
                board.tone(1300, 18)
            elif event == "hit":
                board.tone(220, 70)
            elif event == "clear":
                board.tone(1450, 100)
            elif event in ("over", "timeout"):
                board.tone(180, 120)
        _draw(board, game)
        board.sleep_ms(5)
