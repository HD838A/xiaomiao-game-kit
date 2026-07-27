from games.air_battle_logic import AirBattleGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 35
SHOT_MS = 110
ENEMY_SHOT_MS = 5000
POWERUP_DROP_MS = 7000


def _draw_player(display, x, y, color):
    display.fill_rect(x - 2, y - 7, 5, 14, color)
    display.fill_rect(x - 6, y + 2, 13, 4, color)
    display.fill_rect(x - 1, y - 5, 3, 4, 0xFFFF)


def _draw_enemy(display, x, y):
    display.fill_rect(x - 5, y - 3, 11, 7, 0xF800)
    display.fill_rect(x - 2, y - 5, 5, 11, 0xFD20)
    display.fill_rect(x - 7, y + 2, 3, 2, 0xF800)
    display.fill_rect(x + 5, y + 2, 3, 2, 0xF800)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    for star_x, star_y in ((12, 25), (46, 54), (98, 31), (142, 68), (27, 91), (120, 102)):
        display.fill_rect(star_x, star_y, 1, 1, board.WHITE)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("AIR BATTLE", 2, 4, board.WHITE)
    display.text("S:%d" % game.score, 84, 4, board.YELLOW)
    display.text("L:%d" % game.lives, 124, 4, board.RED)

    for bullet_x, bullet_y in game.bullets:
        display.fill_rect(bullet_x - 1, bullet_y - 3, 3, 5, board.YELLOW)
    for bullet_x, bullet_y in game.enemy_bullets:
        display.fill_rect(bullet_x - 1, bullet_y - 2, 3, 5, board.MAGENTA)
    for powerup_x, powerup_y, kind in game.powerups:
        color = board.YELLOW if kind == "aoe" else board.GREEN
        display.fill_rect(powerup_x - 4, powerup_y - 4, 9, 9, color)
        display.fill_rect(powerup_x - 1, powerup_y - 1, 3, 3, board.WHITE)
    for enemy_x, enemy_y, _speed in game.enemies:
        _draw_enemy(display, enemy_x, enemy_y)
    _draw_player(display, game.player_x, game.PLAYER_Y, board.CYAN)
    if game.powerup_type:
        label = "AOE" if game.powerup_type == "aoe" else "FAST"
        display.fill_rect(50, 18, 61, 10, board.BLUE)
        display.text(label + " %d" % game.powerup_seconds, 53, 19, board.YELLOW)

    if game.won or game.over:
        display.fill_rect(28, 50, 104, 30, board.BLUE)
        display.text("YOU WIN!" if game.won else "GAME OVER", 44, 56, board.WHITE)
        display.text("A:RETRY", 48, 68, board.YELLOW)
    else:
        display.text("L/R MOVE", 2, 118, board.CYAN)
        display.text("UP: FIRE", 96, 118, board.CYAN)
    display.show()


def run(board):
    game = AirBattleGame(board.ticks_ms())
    saved = load_game("air_battle")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    last_shot = last_frame - SHOT_MS
    last_enemy_shot = last_frame
    last_powerup_drop = last_frame
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "air_battle", game)
            return

        if game.won or game.over:
            if board.input.was_pressed("a"):
                game.reset()
                last_frame = board.ticks_ms()
                last_shot = last_frame - SHOT_MS
                last_enemy_shot = last_frame
                last_powerup_drop = last_frame
                _draw(board, game)
            board.sleep_ms(15)
            continue

        if board.input.is_down("left"):
            game.move_player(-3)
        if board.input.is_down("right"):
            game.move_player(3)

        now = board.ticks_ms()
        if board.input.is_down("up") and board.ticks_diff(now, last_shot) >= game.shot_interval_ms:
            if game.shoot():
                board.tone(1050, 8)
                last_shot = now
        if board.ticks_diff(now, last_enemy_shot) >= ENEMY_SHOT_MS:
            if game.fire_enemy_bullet():
                board.tone(360, 8)
            last_enemy_shot = now
        if board.ticks_diff(now, last_powerup_drop) >= POWERUP_DROP_MS:
            game.drop_powerup()
            last_powerup_drop = now

        if board.ticks_diff(now, last_frame) >= FRAME_MS:
            elapsed_ms = board.ticks_diff(now, last_frame)
            event = game.step(elapsed_ms)
            last_frame = now
            if "hit" in event:
                board.tone(1250, 16)
            if "hurt" in event:
                board.tone(260, 50)
            if "powerup" in event:
                board.tone(1500, 45)
            elif event == "win":
                board.tone(1450, 110)
            elif event == "game_over":
                board.tone(180, 100)
            _draw(board, game)
        board.sleep_ms(5)
