from games.pixel_duel_logic import PixelDuelGame
from games.save_state import confirm_exit, load_game, restore_game


def _bar(display, x, y, width, value, maximum, color, board):
    display.fill_rect(x, y, width, 5, 0x2104)
    filled = width * value // maximum
    if filled:
        display.fill_rect(x, y, filled, 5, color)
    display.rect(x, y, width, 5, board.WHITE)


def _draw_hero(display, board):
    display.fill_rect(25, 54, 15, 19, board.CYAN)
    display.fill_rect(28, 48, 9, 8, 0xFFDB)
    display.fill_rect(25, 47, 15, 3, board.BLUE)
    display.fill_rect(22, 58, 3, 12, board.YELLOW)
    display.fill_rect(28, 73, 4, 7, board.WHITE)
    display.fill_rect(35, 73, 4, 7, board.WHITE)


def _draw_enemy(display, game, board):
    if game.battle == 1:
        color = board.GREEN
        display.fill_rect(113, 57, 24, 15, color)
        display.fill_rect(118, 52, 14, 7, color)
        display.fill_rect(118, 61, 3, 3, board.BLACK)
        display.fill_rect(129, 61, 3, 3, board.BLACK)
    elif game.battle == 2:
        color = board.RED
        display.fill_rect(116, 53, 16, 22, color)
        display.fill_rect(112, 57, 4, 14, color)
        display.fill_rect(132, 57, 4, 14, color)
        display.fill_rect(119, 48, 10, 6, 0xFFDB)
        display.fill_rect(119, 59, 3, 3, board.BLACK)
        display.fill_rect(127, 59, 3, 3, board.BLACK)
    else:
        color = 0x801F
        display.fill_rect(111, 57, 28, 17, color)
        display.fill_rect(118, 50, 15, 11, color)
        display.fill_rect(107, 53, 10, 5, color)
        display.fill_rect(134, 53, 10, 5, color)
        display.fill_rect(120, 56, 3, 3, board.YELLOW)
        display.fill_rect(129, 56, 3, 3, board.YELLOW)


def _draw(board, game, message=""):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("PIXEL DUEL %d/3" % game.battle, 18, 4, board.WHITE)
    display.text("HERO", 5, 22, board.CYAN)
    display.text("%d/%d" % (game.player_hp, game.MAX_HP), 5, 31, board.WHITE)
    _bar(display, 5, 40, 53, game.player_hp, game.MAX_HP, board.GREEN, board)
    display.text("MP:%d" % game.player_mp, 5, 47, board.YELLOW)
    display.text(game.enemy_name, 104, 22, board.RED)
    display.text("%d/%d" % (game.enemy_hp, game.enemy_max_hp), 104, 31, board.WHITE)
    _bar(display, 102, 40, 53, game.enemy_hp, game.enemy_max_hp, board.RED, board)
    _draw_hero(display, board)
    _draw_enemy(display, game, board)

    if game.cleared or game.over or game.enemy_hp == 0:
        display.fill_rect(25, 84, 110, 27, board.BLUE)
        if game.cleared:
            display.text("KINGDOM SAFE!", 28, 90, board.YELLOW)
            display.text("A:MENU", 52, 101, board.WHITE)
        elif game.over:
            display.text("HERO FALLS", 40, 90, board.RED)
            display.text("A:RETRY", 48, 101, board.YELLOW)
        else:
            display.text("BATTLE WIN!", 40, 90, board.YELLOW)
            display.text("A:NEXT", 52, 101, board.WHITE)
    else:
        for index, label in enumerate(game.ACTIONS):
            x = 4 + index * 52
            color = board.YELLOW if index == game.selection else board.WHITE
            if index == game.selection:
                display.rect(x, 91, 48, 16, color)
            display.text(label, x + (48 - len(label) * 8) // 2, 96, color)
        display.text("L/R:SEL A:GO B:EXIT", 4, 116, board.CYAN)
    if message:
        display.fill_rect(40, 79, 80, 10, board.BLACK)
        display.text(message, 48, 79, board.CYAN)
    display.show()


def run(board):
    game = PixelDuelGame()
    saved = load_game("pixel_duel")
    if saved:
        restore_game(game, saved)
    message = ""
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game, message), "pixel_duel", game)
            return
        if game.cleared:
            if board.input.was_pressed("a"):
                return
            board.sleep_ms(15)
            continue
        if game.over:
            if board.input.was_pressed("a"):
                game.reset()
                message = ""
                _draw(board, game)
            board.sleep_ms(15)
            continue
        if game.enemy_hp == 0:
            if board.input.was_pressed("a"):
                game.next_battle()
                message = ""
                _draw(board, game)
            board.sleep_ms(15)
            continue

        if board.input.was_pressed("left"):
            game.move_selection(-1)
            message = ""
            _draw(board, game)
        elif board.input.was_pressed("right"):
            game.move_selection(1)
            message = ""
            _draw(board, game)
        elif board.input.was_pressed("a"):
            event = game.take_turn()
            message = "NO MP" if event == "no_mp" else ""
            if event == "attack":
                board.tone(800, 25)
            elif event == "magic":
                board.tone(1250, 45)
            elif event == "heal":
                board.tone(1050, 30)
            elif event in ("victory", "complete"):
                board.tone(1500, 100)
            elif event == "defeat":
                board.tone(180, 120)
            _draw(board, game, message)
        board.sleep_ms(8)
