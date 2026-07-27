from games.racing_logic import RoadRacingGame
from games.save_state import confirm_exit, load_game, restore_game


FRAME_MS = 35
HOLD_RANK_MS = 650
READY_PAUSE_MS = 750
RANK_FILE = "/racing_survival_times.dat"
RANK_ROWS = 10
SILVER = 0xC618
BRONZE = 0xD4A3
ROAD_LEFT = 20
ROAD_WIDTH = 120
ROAD_COLOR = 0x7BEF
GRASS_COLOR = 0x03A0


def _load_times(path=RANK_FILE):
    times = []
    needs_cleanup = False
    try:
        with open(path, "r") as rank_file:
            for line in rank_file:
                try:
                    elapsed_ms = int(line.strip())
                    if elapsed_ms > 0:
                        times.append(elapsed_ms)
                    else:
                        needs_cleanup = True
                except ValueError:
                    needs_cleanup = True
    except OSError:
        pass
    times.sort(reverse=True)
    if len(times) > RANK_ROWS:
        del times[RANK_ROWS:]
        needs_cleanup = True
    if needs_cleanup:
        _save_times(times, path)
    return times


def _save_times(times, path=RANK_FILE):
    try:
        with open(path, "w") as rank_file:
            for elapsed_ms in times[:RANK_ROWS]:
                rank_file.write("%d\n" % elapsed_ms)
    except OSError:
        pass


def _record_time(times, elapsed_ms, path=RANK_FILE):
    _record_time_with_rank(times, elapsed_ms, path)
    return times


def _record_time_with_rank(times, elapsed_ms, path=RANK_FILE):
    """保存存活时间，并返回本次成绩的名次；未上榜时返回 None。"""
    if elapsed_ms <= 0:
        return None
    times.sort(reverse=True)
    del times[RANK_ROWS:]
    if len(times) == RANK_ROWS and elapsed_ms <= times[-1]:
        return None
    rank = 1
    for saved_time in times:
        if saved_time >= elapsed_ms:
            rank += 1
    times.insert(rank - 1, elapsed_ms)
    del times[RANK_ROWS:]
    _save_times(times, path)
    return rank


def _time_text(elapsed_ms):
    return "%d.%dS" % (elapsed_ms // 1000, (elapsed_ms % 1000) // 100)


def _draw_car(display, x, y, color):
    display.fill_rect(x - 7, y - 9, 15, 19, color)
    display.fill_rect(x - 4, y - 7, 9, 7, 0xBDF7)
    display.fill_rect(x - 5, y + 4, 3, 4, 0x1111)
    display.fill_rect(x + 3, y + 4, 3, 4, 0x1111)
    display.fill_rect(x - 9, y - 6, 2, 6, 0)
    display.fill_rect(x + 8, y - 6, 2, 6, 0)


def _draw_obstacle(display, x, y, color):
    display.fill_rect(x - 12, y - 8, 25, 17, color)
    display.fill_rect(x - 9, y - 5, 19, 4, 0xFFFF)
    display.fill_rect(x - 10, y + 8, 4, 3, 0x1111)
    display.fill_rect(x + 7, y + 8, 4, 3, 0x1111)


def _draw_road(board, game):
    display = board.display
    display.fill(GRASS_COLOR)
    display.fill_rect(ROAD_LEFT, 16, ROAD_WIDTH, 99, ROAD_COLOR)
    display.fill_rect(ROAD_LEFT, 16, 2, 99, board.WHITE)
    display.fill_rect(ROAD_LEFT + ROAD_WIDTH - 2, 16, 2, 99, board.WHITE)
    dash_offset = game.progress % 24
    for lane_divider in (60, 100):
        y = -8 + dash_offset
        while y < 115:
            display.fill_rect(lane_divider - 1, y, 2, 12, board.WHITE)
            y += 24


def _draw(board, game, elapsed_ms):
    display = board.display
    _draw_road(board, game)
    first_row = max(0, (game.progress - 190) // game.ROW_SPACING)
    last_row = (game.progress + 70) // game.ROW_SPACING + 1
    for row_index in range(first_row, last_row + 1):
        y = game.obstacle_y(row_index)
        if 16 <= y <= 114:
            for lane in game.obstacle_lanes(row_index):
                _draw_obstacle(display, game.LANE_X[lane], y, board.RED)
    _draw_car(display, game.LANE_X[game.lane], game.PLAYER_Y, board.CYAN)

    display.fill_rect(0, 0, board.WIDTH, 16, board.BLUE)
    display.text("ROAD SURVIVAL", 2, 4, board.WHITE)
    display.fill_rect(0, 115, board.WIDTH, 13, board.BLACK)
    display.text("L:%d" % (game.MAX_HITS - game.hits), 2, 118, board.RED)
    display.text(_time_text(elapsed_ms), 107, 118, board.YELLOW)
    display.show()


def _draw_ready(board, game):
    _draw(board, game, 0)
    display = board.display
    display.fill_rect(42, 51, 76, 22, board.BLUE)
    display.text("READY!", 56, 58, board.YELLOW)
    display.show()


def _draw_leaderboard(board, times, current_rank=None):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 17, board.BLUE)
    if current_rank is not None:
        display.text("NEW #%d" % current_rank, 2, 4, board.CYAN)
    display.text("RACE RANK", 76, 4, board.WHITE)
    if not times:
        display.text("NO RECORDS", 40, 52, board.WHITE)
    for index, elapsed_ms in enumerate(times[:RANK_ROWS]):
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
        display.text(_time_text(elapsed_ms), 70, y, text_color)
    display.text("A/B:BACK", 48, 116, board.CYAN)
    display.show()


def _show_leaderboard(board, times, current_rank=None):
    _draw_leaderboard(board, times, current_rank)
    while True:
        board.update()
        if board.input.was_pressed("a") or board.input.was_pressed("b"):
            return
        board.sleep_ms(20)


def _new_attempt(board):
    game = RoadRacingGame()
    started = board.ticks_ms()
    _draw_ready(board, game)
    board.sleep_ms(READY_PAUSE_MS)
    return game, board.ticks_ms()


def run(board):
    times = _load_times()
    saved = load_game("racing")
    if saved:
        game = RoadRacingGame()
        extra = restore_game(game, saved)
        attempt_started = board.ticks_ms() - extra.get("elapsed_ms", 0)
    else:
        game, attempt_started = _new_attempt(board)
    last_frame = board.ticks_ms()
    a_down_since = None
    a_hold_used = False
    _draw(board, game, 0)

    while True:
        board.update()
        now = board.ticks_ms()
        if board.input.was_pressed("b"):
            elapsed_ms = board.ticks_diff(now, attempt_started)
            confirm_exit(
                board, lambda: _draw(board, game, elapsed_ms), "racing", game,
                {"elapsed_ms": elapsed_ms},
            )
            return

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
            _show_leaderboard(board, times)
            game, attempt_started = _new_attempt(board)
            last_frame = board.ticks_ms()
            _draw(board, game, 0)
            continue

        if board.input.was_pressed("left"):
            game.move_left()
        elif board.input.was_pressed("right"):
            game.move_right()

        if board.ticks_diff(now, last_frame) >= FRAME_MS:
            event = game.step()
            last_frame = now
            elapsed_ms = board.ticks_diff(now, attempt_started)
            if event == "hit":
                board.tone(260, 85)
            elif event == "game_over":
                current_rank = _record_time_with_rank(times, elapsed_ms)
                board.tone(180, 140)
                _show_leaderboard(board, times, current_rank)
                game, attempt_started = _new_attempt(board)
                last_frame = board.ticks_ms()
                _draw(board, game, 0)
                continue
            _draw(board, game, elapsed_ms)
        board.sleep_ms(5)
