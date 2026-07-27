from games.quiz_time_logic import QuizTimeGame
from games.save_state import confirm_exit, load_game, restore_game


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("QUIZ %d/5" % game.question_number, 4, 4, board.WHITE)
    display.text("S:%d" % game.score, 100, 4, board.YELLOW)
    display.fill_rect(7, 24, 146, 34, 0x2104)
    display.text(game.lines[0], 14, 31, board.WHITE)
    display.text(game.lines[1], 14, 43, board.CYAN)

    if game.cleared or game.over:
        display.fill_rect(27, 66, 106, 31, board.BLUE)
        if game.cleared:
            display.text("QUIZ CLEAR!", 44, 73, board.YELLOW)
            display.text("A:MENU", 52, 86, board.WHITE)
        else:
            display.text("TRY AGAIN", 44, 73, board.RED)
            display.text("A:RETRY", 48, 86, board.YELLOW)
    else:
        for index, choice in enumerate(game.choices):
            y = 66 + index * 13
            if game.answered and index == game.question_data[2]:
                color = board.GREEN
            elif game.answered and index == game.selection:
                color = board.RED
            else:
                color = board.YELLOW if index == game.selection else board.WHITE
            if index == game.selection:
                display.fill_rect(7, y - 1, 146, 10, 0x2945)
                display.text(">", 12, y, color)
            display.text(choice, 28, y, color)
        if game.answered:
            display.text("RIGHT! A:NEXT" if game.last_correct else "WRONG! A:NEXT", 28, 111, board.GREEN if game.last_correct else board.RED)
        else:
            display.text("U/D:SEL A:OK B:EXIT", 0, 116, board.CYAN)
    display.show()


def run(board):
    game = QuizTimeGame(board.ticks_ms())
    saved = load_game("quiz_time")
    if saved:
        restore_game(game, saved)
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "quiz_time", game)
            return
        if game.cleared:
            if board.input.was_pressed("a"):
                return
            board.sleep_ms(15)
            continue
        if game.over:
            if board.input.was_pressed("a"):
                game.reset()
                _draw(board, game)
            board.sleep_ms(15)
            continue
        if game.answered:
            if board.input.was_pressed("a"):
                event = game.next_question()
                if event == "clear":
                    board.tone(1500, 100)
                elif event == "over":
                    board.tone(180, 120)
                _draw(board, game)
            board.sleep_ms(15)
            continue
        if board.input.was_pressed("up"):
            game.move_selection(-1)
            _draw(board, game)
        elif board.input.was_pressed("down"):
            game.move_selection(1)
            _draw(board, game)
        elif board.input.was_pressed("a"):
            event = game.submit()
            board.tone(1200 if event == "correct" else 180, 45)
            _draw(board, game)
        board.sleep_ms(8)
