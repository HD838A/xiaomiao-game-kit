from games.breakout_logic import BreakoutGame
from games.save_state import confirm_exit, load_game, restore_game


COLORS = (0xF800, 0xFD20, 0xFFE0, 0x07E0)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("BREAKOUT", 2, 4, board.CYAN)
    display.text(str(game.score), 126, 4, board.WHITE)

    for col, row in game.bricks:
        display.fill_rect(
            col * game.BRICK_W,
            game.BRICK_TOP + row * game.BRICK_H,
            game.BRICK_W - 1,
            game.BRICK_H - 1,
            COLORS[row],
        )

    display.fill_rect(
        game.paddle_x,
        game.PADDLE_Y,
        game.PADDLE_W,
        game.PADDLE_H,
        board.WHITE,
    )
    display.fill_rect(
        game.ball_x,
        game.ball_y,
        game.BALL_SIZE,
        game.BALL_SIZE,
        board.YELLOW,
    )

    if not game.launched and game.alive:
        display.text("A:START", 52, 78, board.YELLOW)
    elif not game.alive:
        message = "YOU WIN" if game.won else "GAME OVER"
        display.fill_rect(28, 72, 104, 28, board.BLUE)
        display.text(message, 45, 77, board.WHITE)
        display.text("A:RETRY", 48, 89, board.YELLOW)

    display.show()


def run(board):
    game = BreakoutGame()
    saved = load_game("breakout")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)

    while True:
        board.update()

        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "breakout", game)
            return
        if board.input.was_pressed("a"):
            if not game.alive:
                game.reset()
            else:
                game.launch()

        if board.input.is_down("left"):
            game.move_paddle(-3)
        if board.input.is_down("right"):
            game.move_paddle(3)

        now = board.ticks_ms()
        if board.ticks_diff(now, last_frame) >= 33:
            event = game.step()
            last_frame = now
            if event == "brick":
                board.tone(1050, 10)
            elif event == "paddle":
                board.tone(720, 8)
            elif event in ("dead", "won"):
                board.tone(240 if event == "dead" else 1400, 90)
            _draw(board, game)

        board.sleep_ms(4)
