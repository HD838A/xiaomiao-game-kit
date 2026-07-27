from games.snake_logic import SnakeGame
from games.save_state import confirm_exit, load_game, restore_game


CELL = 7
LEFT = 10
TOP = 20
INITIAL_INTERVAL_MS = 185
SPEEDUP_PER_POINT_MS = 3
MIN_INTERVAL_MS = 95
HOLD_RANK_MS = 650
READY_PAUSE_MS = 1000
SCORE_FILE = "/snake_scores.dat"
RANK_ROWS = 10
SILVER = 0xC618
BRONZE = 0xD4A3


def _load_scores(path=SCORE_FILE):
    scores = []
    needs_cleanup = False
    try:
        with open(path, "r") as score_file:
            for line in score_file:
                try:
                    score = int(line.strip())
                    if score > 0:
                        scores.append(score)
                    else:
                        needs_cleanup = True
                except ValueError:
                    needs_cleanup = True
    except OSError:
        pass
    scores.sort(reverse=True)
    if len(scores) > RANK_ROWS:
        scores = scores[:RANK_ROWS]
        needs_cleanup = True
    if needs_cleanup:
        _save_scores(scores, path)
    return scores


def _save_scores(scores, path=SCORE_FILE):
    try:
        with open(path, "w") as score_file:
            for score in scores:
                score_file.write("%d\n" % score)
    except OSError:
        pass


def _record_score(scores, score, path=SCORE_FILE):
    _record_score_with_rank(scores, score, path)
    return scores


def _record_score_with_rank(scores, score, path=SCORE_FILE):
    """保存分数，并返回本次成绩的名次；未上榜时返回 None。"""
    if score <= 0:
        return None
    scores.sort(reverse=True)
    del scores[RANK_ROWS:]
    if len(scores) == RANK_ROWS and score <= scores[-1]:
        return None
    rank = 1
    for saved_score in scores:
        if saved_score >= score:
            rank += 1
    scores.insert(rank - 1, score)
    del scores[RANK_ROWS:]
    _save_scores(scores, path)
    return rank


def _draw_border(display, board, game):
    width = game.WIDTH * CELL
    height = game.HEIGHT * CELL
    left = LEFT - 1
    top = TOP - 1
    display.fill_rect(left, top, width + 2, 1, board.CYAN)
    display.fill_rect(left, top + height + 1, width + 2, 1, board.CYAN)
    display.fill_rect(left, top, 1, height + 2, board.CYAN)
    display.fill_rect(left + width + 1, top, 1, height + 2, board.CYAN)


def _draw_leaderboard(board, scores, current_rank=None):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 17, board.BLUE)
    if current_rank is not None:
        display.text("NEW #%d" % current_rank, 2, 4, board.CYAN)
    display.text("SNAKE RANK", 72, 4, board.WHITE)

    if not scores:
        display.text("NO RECORDS", 40, 52, board.WHITE)
    for index, score in enumerate(scores[:RANK_ROWS]):
        y = 24 + index * 9
        if index == 0:
            color = board.YELLOW
            label = "1ST"
        elif index == 1:
            color = SILVER
            label = "2ND"
        elif index == 2:
            color = BRONZE
            label = "3RD"
        else:
            color = board.WHITE
            label = "%02d" % (index + 1)

        if index < 3:
            display.fill_rect(10, y - 1, 140, 9, color)
            text_color = board.BLACK
        else:
            text_color = color
        if index + 1 == current_rank:
            display.text(">", 2, y, board.CYAN)
        display.text(label, 16, y, text_color)
        display.text("SCORE %d" % score, 64, y, text_color)

    display.text("A/B:BACK", 48, 116, board.CYAN)
    display.show()


def _show_leaderboard(board, scores, current_rank=None):
    _draw_leaderboard(board, scores, current_rank)
    while True:
        board.update()
        if board.input.was_pressed("a") or board.input.was_pressed("b"):
            return
        board.sleep_ms(20)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.text("SNAKE", 2, 4, board.GREEN)
    display.text(str(game.score), 120, 4, board.WHITE)
    _draw_border(display, board, game)
    if game.alive:
        display.text("HOLD A:RANK", 2, 120, board.CYAN)

    if game.food:
        x, y = game.food
        display.fill_rect(LEFT + x * CELL, TOP + y * CELL, CELL - 1, CELL - 1, board.RED)

    for index, point in enumerate(game.snake):
        x, y = point
        color = board.YELLOW if index == 0 else board.GREEN
        display.fill_rect(LEFT + x * CELL, TOP + y * CELL, CELL - 1, CELL - 1, color)

    if not game.alive:
        display.fill_rect(28, 49, 104, 30, board.BLUE)
        display.text("GAME OVER", 44, 56, board.WHITE)
        display.text("A:RETRY", 48, 68, board.YELLOW)

    display.show()


def _draw_ready(board, game):
    _draw(board, game)
    display = board.display
    display.fill_rect(48, 52, 64, 22, board.BLUE)
    display.text("READY!", 56, 59, board.YELLOW)
    display.show()


def run(board):
    game = SnakeGame(board.ticks_ms())
    saved = load_game("snake")
    if saved:
        restore_game(game, saved)
    scores = _load_scores()
    recorded = False
    a_down_since = None
    a_hold_used = False
    last_step = board.ticks_ms()
    _draw(board, game)

    while True:
        board.update()
        now = board.ticks_ms()
        if board.input.was_pressed("b"):
            confirm_exit(board, lambda: _draw(board, game), "snake", game)
            return

        if not game.alive:
            if board.input.was_pressed("a"):
                game.reset()
                recorded = False
                last_step = board.ticks_ms()
                _draw(board, game)
            board.sleep_ms(10)
            continue

        if not board.input.is_down("a"):
            a_down_since = None
            a_hold_used = False
        elif a_down_since is None:
            a_down_since = now
        elif (
            not a_hold_used
            and board.ticks_diff(now, a_down_since) >= HOLD_RANK_MS
        ):
            a_hold_used = True
            if not recorded:
                current_rank = _record_score_with_rank(scores, game.score)
            else:
                current_rank = None
            _show_leaderboard(board, scores, current_rank)
            game.reset()
            recorded = False
            last_step = board.ticks_ms()
            _draw_ready(board, game)
            board.sleep_ms(READY_PAUSE_MS)
            _draw(board, game)
            continue

        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                game.turn(direction)

        interval = max(
            MIN_INTERVAL_MS,
            INITIAL_INTERVAL_MS - game.score * SPEEDUP_PER_POINT_MS,
        )
        if board.ticks_diff(now, last_step) >= interval:
            result = game.step()
            last_step = now
            if result == "food":
                board.tone(1200, 22)
            elif result == "dead":
                current_rank = _record_score_with_rank(scores, game.score)
                recorded = True
                board.tone(220, 100)
                if current_rank is not None:
                    _show_leaderboard(board, scores, current_rank)
            _draw(board, game)

        board.sleep_ms(5)
