from games.block_world_logic import BlockWorldGame


TILE = 8
MAP_X = 0
MAP_Y = 19
BACKPACK_HOLD_MS = 600


def _tile_color(board, block):
    return {
        BlockWorldGame.GRASS: board.GREEN,
        BlockWorldGame.DIRT: board.RED,
        BlockWorldGame.STONE: board.WHITE,
        BlockWorldGame.ORE: board.MAGENTA,
    }.get(block, board.BLACK)


def _draw_player(display, game, board):
    x = MAP_X + game.player_x * TILE
    y = MAP_Y + game.player_y * TILE
    display.fill_rect(x + 1, y + 1, 6, 6, board.CYAN)
    display.pixel(x + 2, y + 2, board.WHITE)
    display.pixel(x + 5, y + 2, board.WHITE)


def _draw_target(display, game, board):
    x, y = game.target()
    if not 0 <= x < game.WIDTH or not 0 <= y < game.HEIGHT:
        return
    px = MAP_X + x * TILE
    py = MAP_Y + y * TILE
    display.rect(px, py, TILE, TILE, board.YELLOW)


def _draw(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 17, board.BLUE)
    display.text("BLOCK", 2, 4, board.WHITE)
    display.text("A:ACT", 60, 4, board.CYAN)
    display.text("B:EXIT", 108, 4, board.CYAN)

    for y in range(game.HEIGHT):
        for x in range(game.WIDTH):
            block = game.world[y][x]
            if block:
                display.fill_rect(
                    MAP_X + x * TILE,
                    MAP_Y + y * TILE,
                    TILE - 1,
                    TILE - 1,
                    _tile_color(board, block),
                )
    _draw_target(display, game, board)
    _draw_player(display, game, board)

    dirt = game.inventory.get(BlockWorldGame.DIRT, 0)
    stone = game.inventory.get(BlockWorldGame.STONE, 0)
    ore = game.inventory.get(BlockWorldGame.ORE, 0)
    display.text("D:%d S:%d O:%d" % (dirt, stone, ore), 2, 116, board.YELLOW)
    display.text("HOLD B:PACK", 80, 116, board.CYAN)
    display.show()


def _draw_inventory(board, game):
    display = board.display
    display.fill(board.BLACK)
    display.fill_rect(0, 0, board.WIDTH, 18, board.BLUE)
    display.text("BACKPACK", 4, 5, board.WHITE)
    rows = (
        (BlockWorldGame.GRASS, "GRASS", board.GREEN),
        (BlockWorldGame.DIRT, "DIRT", board.RED),
        (BlockWorldGame.STONE, "STONE", board.WHITE),
        (BlockWorldGame.ORE, "ORE", board.MAGENTA),
    )
    for index, (block, name, color) in enumerate(rows):
        y = 27 + index * 20
        display.fill_rect(20, y, 12, 12, color)
        display.rect(20, y, 12, 12, board.CYAN)
        display.text(name, 42, y + 2, board.WHITE)
        display.text("x%d" % game.inventory.get(block, 0), 112, y + 2, board.YELLOW)
    display.text("B:BACK", 58, 116, board.CYAN)
    display.show()


def run(board):
    game = BlockWorldGame()
    backpack_open = False
    b_started_at = None
    _draw(board, game)
    while True:
        board.update()
        now = board.ticks_ms()

        if board.input.is_down("b") and b_started_at is None:
            b_started_at = now

        if not backpack_open and b_started_at is not None:
            if board.ticks_diff(now, b_started_at) >= BACKPACK_HOLD_MS:
                backpack_open = True
                b_started_at = None
                board.tone(900, 30)

        if backpack_open:
            if board.input.was_pressed("b"):
                backpack_open = False
                board.tone(650, 20)
                _draw(board, game)
            else:
                _draw_inventory(board, game)
            board.sleep_ms(35)
            continue

        if board.input.was_released("b"):
            held_ms = 0 if b_started_at is None else board.ticks_diff(now, b_started_at)
            b_started_at = None
            if held_ms < BACKPACK_HOLD_MS:
                return

        for direction in ("up", "down", "left", "right"):
            if board.input.was_pressed(direction):
                moved = game.move(direction)
                board.tone(760 if moved else 220, 16)
                break

        if board.input.was_pressed("a"):
            event = game.action()
            board.tone(1200 if event in ("mine", "place") else 220, 22)

        _draw(board, game)
        board.sleep_ms(35)
