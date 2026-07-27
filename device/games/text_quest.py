from games.text_quest_logic import TextQuestGame
from games.save_state import confirm_exit, load_game, restore_game


def _draw(board, game, message=""):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("TEXT QUEST", 36, 4, board.WHITE)
    display.text("HP:%d" % game.hp, 5, 22, board.RED)
    display.text(game.title, 62, 22, board.YELLOW)
    display.fill_rect(4, 34, 152, 42, 0x2104)
    display.text(game.lines[0], 10, 42, board.WHITE)
    display.text(game.lines[1], 10, 55, board.WHITE)
    if game.cleared or game.over:
        display.fill_rect(22, 82, 116, 27, board.BLUE)
        if game.cleared:
            display.text("YOU GOT THE STAR!", 24, 88, board.YELLOW)
            display.text("A:MENU", 52, 100, board.WHITE)
        else:
            display.text("LOST IN THE DARK", 24, 88, board.RED)
            display.text("A:RETRY", 48, 100, board.YELLOW)
    else:
        for index, choice in enumerate(game.choices):
            y = 82 + index * 13
            color = board.YELLOW if index == game.selection else board.WHITE
            if index == game.selection:
                display.fill_rect(5, y - 1, 150, 10, 0x2945)
                display.text(">", 9, y, color)
            display.text(choice[0], 22, y, color)
        display.text("U/D:SEL A:GO B:EXIT", 0, 116, board.CYAN)
    if message:
        display.fill_rect(53, 68, 62, 9, board.BLACK)
        display.text(message, 56, 68, board.CYAN)
    display.show()


def run(board):
    game = TextQuestGame()
    saved = load_game("text_quest")
    if saved:
        restore_game(game, saved)
    message = ""
    _draw(board, game)
    while True:
        board.update()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game, message), "text_quest", game)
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
        if board.input.was_pressed("up"):
            game.move_selection(-1)
            message = ""
            _draw(board, game)
        elif board.input.was_pressed("down"):
            game.move_selection(1)
            message = ""
            _draw(board, game)
        elif board.input.was_pressed("a"):
            event = game.choose()
            if event == "hurt":
                message = "HP -1"
                board.tone(220, 70)
            elif event == "heal":
                message = "HP +1"
                board.tone(1100, 35)
            elif event == "clear":
                message = ""
                board.tone(1500, 100)
            elif event == "over":
                message = ""
                board.tone(180, 120)
            else:
                message = ""
                board.tone(800, 18)
            _draw(board, game, message)
        board.sleep_ms(8)
