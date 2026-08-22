from games.pong_logic import PongGame


FRAME_MS = 33


def _draw_center_line(display, board):
    # 用短虚线表示中线，减少小屏幕上的视觉拥挤。
    for y in range(PongGame.FIELD_TOP, PongGame.FIELD_BOTTOM, 8):
        display.fill_rect(board.WIDTH // 2 - 1, y, 2, 4, board.BLUE)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 18, board.BLUE)
    display.text("PONG", 4, 5, board.WHITE)
    # 两个比分分别使用挡板颜色，方便在黑白或低亮度环境中辨认。
    display.text("%d" % game.player_score, 67, 4, board.YELLOW)
    display.text("%d" % game.ai_score, 88, 4, board.RED)
    display.fill_rect(0, PongGame.FIELD_TOP - 2, board.WIDTH, 2, board.CYAN)
    display.fill_rect(0, PongGame.FIELD_BOTTOM, board.WIDTH, 2, board.CYAN)
    _draw_center_line(display, board)
    display.fill_rect(8, game.player_y, 4, PongGame.PADDLE_HEIGHT, board.YELLOW)
    display.fill_rect(board.WIDTH - 12, game.ai_y, 4, PongGame.PADDLE_HEIGHT, board.RED)
    if game.started:
        display.fill_rect(game.ball_x, game.ball_y, PongGame.BALL_SIZE, PongGame.BALL_SIZE, board.WHITE)

    if game.over:
        display.fill_rect(30, 48, 100, 31, board.BLUE)
        display.text("YOU WIN!" if game.winner == "player" else "TRY AGAIN", 43, 55, board.YELLOW)
        display.text("A:RETRY  B:EXIT", 35, 68, board.WHITE)
    elif not game.started:
        display.fill_rect(28, 48, 104, 31, board.BLUE)
        display.text("PONG", 62, 55, board.YELLOW)
        display.text("A:START", 52, 68, board.WHITE)
    else:
        display.text("UP/DN:MOVE B:EXIT", 16, 118, board.CYAN)
    display.show()


def run(board):
    game = PongGame()
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            return
        if board.input.was_pressed("a"):
            # A 负责开球；终局时先 reset，再立即开始新的一局。
            if game.over:
                game.reset()
            game.start()
            _draw(board, game)
        if game.started:
            # 掌机的上下键控制左挡板，右挡板由逻辑层自动跟随球。
            if board.input.is_down("up"):
                game.move_player(-PongGame.PADDLE_SPEED)
            if board.input.is_down("down"):
                game.move_player(PongGame.PADDLE_SPEED)
            now = board.ticks_ms()
            if board.ticks_diff(now, last_frame) >= FRAME_MS:
                event = game.step()
                last_frame = now
                if event in ("player_point", "win"):
                    board.tone(1350 if event == "win" else 1050, 55)
                elif event in ("ai_point", "lose"):
                    board.tone(220 if event == "lose" else 440, 70)
                _draw(board, game)
        board.sleep_ms(5)
