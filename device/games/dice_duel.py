from games.dice_duel_logic import DiceDuelGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 80


def _draw_die(display, x, y, value, board):
    display.fill_rect(x, y, 42, 42, board.WHITE)
    display.rect(x, y, 42, 42, board.YELLOW)
    positions = ((11, 11), (31, 11), (21, 21), (11, 31), (31, 31))
    pattern = {
        1: (2,), 2: (0, 4), 3: (0, 2, 4),
        4: (0, 1, 3, 4), 5: (0, 1, 2, 3, 4),
        6: (0, 1, 3, 4, 2),
    }[value]
    if value == 6:
        positions = ((11, 9), (31, 9), (11, 21), (31, 21), (11, 33), (31, 33))
        pattern = range(6)
    for index in pattern:
        px, py = positions[index]
        display.fill_rect(x + px - 2, y + py - 2, 5, 5, board.RED)


def _draw_choice(display, x, label, selected, board):
    color = board.YELLOW if selected else board.WHITE
    if selected:
        display.fill_rect(x - 3, 91, 64, 13, board.BLUE)
        display.rect(x - 3, 91, 64, 13, board.YELLOW)
    display.text(label, x, 94, color)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("P1:$%d" % game.money[0], 4, 4, board.WHITE)
    display.text("DICE", 64, 4, board.YELLOW)
    display.text("P2:$%d" % game.money[1], 116, 4, board.WHITE)
    _draw_die(display, 30, 35, game.dice[0], board)
    _draw_die(display, 88, 35, game.dice[1], board)

    if game.phase == "p1" or game.phase == "p2":
        player = 0 if game.phase == "p1" else 1
        display.text("P%d GUESS" % (player + 1), 48, 21, board.CYAN)
        _draw_choice(display, 19, "SMALL", game.guesses[player] == game.SMALL, board)
        _draw_choice(display, 101, "BIG", game.guesses[player] == game.BIG, board)
        display.text("L/R:SEL A:OK B:EXIT", 4, 116, board.CYAN)
    elif game.phase == "ready":
        display.text("P1:%s P2:%s" % (
            game.guess_text(game.guesses[0]), game.guess_text(game.guesses[1])
        ), 24, 85, board.WHITE)
        display.text("A:START", 52, 102, board.YELLOW)
        display.text("B:EXIT", 56, 116, board.CYAN)
    elif game.phase == "rolling":
        display.text("ROLLING...", 40, 91, board.YELLOW)
    else:
        display.text("%s  TOTAL:%d" % ("BIG" if game.is_big else "SMALL", game.total), 32, 84, board.YELLOW)
        if game.game_winner is not None:
            display.text("P%d HAS ALL $!" % (game.game_winner + 1), 32, 96, board.GREEN)
            display.text("A:MENU", 52, 112, board.WHITE)
        elif game.winner is None:
            display.text("SAME GUESS: NO $", 24, 96, board.CYAN)
            display.text("A:NEXT", 52, 112, board.WHITE)
        else:
            display.text("P%d WINS $1" % (game.winner + 1), 44, 96, board.GREEN)
            display.text("A:NEXT", 52, 112, board.WHITE)
    display.show()


def run(board):
    game = DiceDuelGame(seed=board.ticks_ms())
    saved = load_game("dice_duel")
    if saved:
        restore_game(game, saved)
    last_frame = board.ticks_ms()
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "dice_duel", game)
            return
        if game.phase == "p1" or game.phase == "p2":
            if board.input.was_pressed("left") or board.input.was_pressed("right"):
                game.toggle_guess()
                _draw(board, game)
            elif board.input.was_pressed("a"):
                game.confirm_guess()
                _draw(board, game)
        elif game.phase == "ready":
            if board.input.was_pressed("a"):
                game.start_roll()
                last_frame = board.ticks_ms()
                board.tone(900, 20)
                _draw(board, game)
        elif game.phase == "rolling":
            now = board.ticks_ms()
            if board.ticks_diff(now, last_frame) >= FRAME_MS:
                event = game.roll_step()
                last_frame = now
                board.tone(700 + game.dice[0] * 70, 8)
                if event in ("result", "game_over"):
                    board.tone(1400, 70)
                _draw(board, game)
        else:
            if board.input.was_pressed("a"):
                if game.game_winner is not None:
                    return
                game.next_round()
                _draw(board, game)
        board.sleep_ms(5)
