from games.jump_quest_logic import JumpQuestGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 28


def _draw_player(display, x, y, board):
    display.fill_rect(x + 2, y, 5, 3, board.RED)
    display.fill_rect(x + 1, y + 3, 7, 6, board.RED)
    display.fill_rect(x + 2, y + 6, 5, 4, board.BLUE)
    display.fill_rect(x, y + 10, 3, 2, board.WHITE)
    display.fill_rect(x + 6, y + 10, 3, 2, board.WHITE)


def _draw_enemy(display, x, y, board):
    display.fill_rect(x, y + 3, 9, 6, board.RED)
    display.fill_rect(x + 2, y + 1, 5, 3, board.RED)
    display.fill_rect(x + 1, y + 8, 2, 2, board.WHITE)
    display.fill_rect(x + 6, y + 8, 2, 2, board.WHITE)


def _draw(board, game):
    display = board.display
    display.fill(0x033F)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("JUMP %d/%d" % (game.level_number, game.level_count), 2, 4, board.WHITE)
    display.text("L:%d" % game.lives, 104, 4, board.RED)
    camera_x = max(0, min(game.world_width - board.WIDTH, game.player_x - 45))
    for platform_x, platform_width, platform_y in game.platforms:
        x = platform_x - camera_x
        if x < board.WIDTH and x + platform_width > 0:
            display.fill_rect(x, platform_y, platform_width, 4, board.GREEN)
            display.fill_rect(x, platform_y + 4, platform_width, 8, 0x8400)
    for enemy_x, enemy_y, _low, _high, _direction in game.enemies:
        x = enemy_x - camera_x
        if -10 < x < board.WIDTH:
            _draw_enemy(display, x, enemy_y, board)
    goal_x = game.goal_x - camera_x
    if -4 < goal_x < board.WIDTH:
        display.fill_rect(goal_x, 45, 2, 63, board.WHITE)
        display.fill_rect(goal_x + 2, 45, 14, 8, board.YELLOW)
    _draw_player(display, game.player_x - camera_x, game.player_y, board)

    if game.cleared or game.over:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        if game.over:
            display.text("GAME OVER", 44, 56, board.WHITE)
            display.text("A:RETRY", 52, 68, board.YELLOW)
        else:
            display.text("YOU WIN!" if game.level_number == game.level_count else "LEVEL CLEAR", 44 if game.level_number == game.level_count else 40, 56, board.WHITE)
            display.text("A:NEXT", 52, 68, board.YELLOW)
    else:
        display.text("A:JUMP B:EXIT", 24, 116, board.CYAN)
    display.show()


def run(board):
    game = JumpQuestGame()
    saved = load_game("jump_quest")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "jump_quest", game)
            return
        if game.cleared:
            if board.input.was_pressed("a"):
                if game.next_level() == "complete":
                    return
                last_frame = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(12)
            continue
        if game.over:
            if board.input.was_pressed("a"):
                game.reset_level()
                last_frame = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(12)
            continue
        if board.input.was_pressed("a") and game.jump():
            board.tone(1050, 28)
        move = 0
        if board.input.is_down("left"):
            move -= 3
        if board.input.is_down("right"):
            move += 3
        now = board.ticks_ms()
        if board.ticks_diff(now, last_frame) >= FRAME_MS:
            event = game.step(move)
            last_frame = now
            if event == "stomp":
                board.tone(1250, 24)
            elif event == "lost_life":
                board.tone(230, 70)
            elif event == "clear":
                board.tone(1450, 100)
            elif event == "over":
                board.tone(180, 120)
        _draw(board, game)
        board.sleep_ms(5)
