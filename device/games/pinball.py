from games.pinball_logic import PinballGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 30


def _draw_bumper(display, x, y, color):
    display.fill_rect(x - 6, y - 8, 13, 17, color)
    display.fill_rect(x - 8, y - 5, 17, 11, color)
    display.fill_rect(x - 3, y - 3, 7, 7, 0xFFFF)


def _draw_flipper(display, left, active, board):
    if left:
        x = 22
        y = 96 if active else 103
        display.fill_rect(x, y, 56, 5, board.YELLOW)
        display.fill_rect(x + 4, y - 3 if active else y + 5, 20, 3, board.YELLOW)
    else:
        x = 80
        y = 96 if active else 103
        display.fill_rect(x, y, 74, 5, board.YELLOW)
        display.fill_rect(x + 50, y - 3 if active else y + 5, 20, 3, board.YELLOW)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("PINBALL", 2, 4, board.WHITE)
    display.text("S:%d" % game.score, 72, 4, board.YELLOW)
    display.text("B:%d" % game.balls, 124, 4, board.CYAN)
    display.rect(2, game.TOP, 156, 99, board.WHITE)
    for x, y in game.BUMPERS:
        _draw_bumper(display, x, y, board.RED)
    display.fill_rect(76, 78, 9, 9, board.GREEN)
    _draw_flipper(display, True, game.left_flipper, board)
    _draw_flipper(display, False, game.right_flipper, board)
    display.fill_rect(game.ball_x - 2, game.ball_y - 2, 5, 5, board.WHITE)

    if game.won or game.game_over:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        display.text("YOU WIN!" if game.won else "GAME OVER", 44, 56, board.WHITE)
        display.text("A:RETRY", 52, 68, board.YELLOW)
    elif game.held:
        display.text("A:LAUNCH", 49, 116, board.CYAN)
    else:
        display.text("L/R:FLIP B:EXIT", 16, 116, board.CYAN)
    display.show()


def run(board):
    game = PinballGame()
    saved = load_game("pinball")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "pinball", game)
            return
        if game.won or game.game_over:
            if board.input.was_pressed("a"):
                game.reset()
                last_frame = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(15)
            continue

        game.set_flippers(
            board.input.is_down("left"), board.input.is_down("right")
        )
        if game.held and board.input.was_pressed("a"):
            game.launch()
            board.tone(900, 30)

        now = board.ticks_ms()
        if board.ticks_diff(now, last_frame) >= FRAME_MS:
            event = game.step()
            last_frame = now
            if event == "hit":
                board.tone(1300, 20)
            elif event == "lost_ball":
                board.tone(260, 70)
            elif event == "win":
                board.tone(1450, 110)
            elif event == "game_over":
                board.tone(180, 120)
            _draw(board, game)
        board.sleep_ms(5)
