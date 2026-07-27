PIECES = (
    (((0, 1), (1, 1), (2, 1), (3, 1)), ((2, 0), (2, 1), (2, 2), (2, 3))),
    (((1, 0), (2, 0), (1, 1), (2, 1)),),
    (((1, 0), (0, 1), (1, 1), (2, 1)), ((1, 0), (1, 1), (2, 1), (1, 2)), ((0, 1), (1, 1), (2, 1), (1, 2)), ((1, 0), (0, 1), (1, 1), (1, 2))),
    (((1, 0), (2, 0), (0, 1), (1, 1)), ((1, 0), (1, 1), (2, 1), (2, 2))),
    (((0, 0), (1, 0), (1, 1), (2, 1)), ((2, 0), (1, 1), (2, 1), (1, 2))),
    (((0, 0), (0, 1), (1, 1), (2, 1)), ((1, 0), (2, 0), (1, 1), (1, 2)), ((0, 1), (1, 1), (2, 1), (2, 2)), ((1, 0), (1, 1), (0, 2), (1, 2))),
    (((2, 0), (0, 1), (1, 1), (2, 1)), ((1, 0), (1, 1), (1, 2), (2, 2)), ((0, 1), (1, 1), (2, 1), (0, 2)), ((0, 0), (1, 0), (1, 1), (1, 2))),
)


class TetrisGame:
    WIDTH = 10
    HEIGHT = 14
    WIN_SCORE = 100

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def reset(self):
        self.board = [[0] * self.WIDTH for _ in range(self.HEIGHT)]
        self.score = 0
        self.lines = 0
        self.won = False
        self.over = False
        self.piece_index = 0
        self.rotation = 0
        self.piece_x = 3
        self.piece_y = 0
        self._spawn_piece()

    def _random(self, limit):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed % limit

    def cells(self, piece_index=None, rotation=None, x=None, y=None):
        if piece_index is None:
            piece_index = self.piece_index
        if rotation is None:
            rotation = self.rotation
        if x is None:
            x = self.piece_x
        if y is None:
            y = self.piece_y
        shape = PIECES[piece_index][rotation % len(PIECES[piece_index])]
        return tuple((x + dx, y + dy) for dx, dy in shape)

    def _can_place(self, piece_index, rotation, x, y):
        for px, py in self.cells(piece_index, rotation, x, y):
            if px < 0 or px >= self.WIDTH or py < 0 or py >= self.HEIGHT:
                return False
            if self.board[py][px]:
                return False
        return True

    def _spawn_piece(self):
        self.piece_index = self._random(len(PIECES))
        self.rotation = 0
        self.piece_x = 3
        self.piece_y = 0
        if not self._can_place(self.piece_index, self.rotation, self.piece_x, self.piece_y):
            self.over = True
            return False
        return True

    def move(self, dx, dy):
        if self.over or self.won:
            return False
        x = self.piece_x + dx
        y = self.piece_y + dy
        if not self._can_place(self.piece_index, self.rotation, x, y):
            return False
        self.piece_x = x
        self.piece_y = y
        return True

    def rotate(self):
        if self.over or self.won:
            return False
        rotation = (self.rotation + 1) % len(PIECES[self.piece_index])
        for offset in (0, -1, 1, -2, 2):
            if self._can_place(self.piece_index, rotation, self.piece_x + offset, self.piece_y):
                self.rotation = rotation
                self.piece_x += offset
                return True
        return False

    def clear_completed_lines(self):
        kept = [row for row in self.board if not all(row)]
        cleared = self.HEIGHT - len(kept)
        if cleared:
            self.board = [[0] * self.WIDTH for _ in range(cleared)] + kept
            self.lines += cleared
            self.score += cleared * 10
            if self.score >= self.WIN_SCORE:
                self.won = True
        return cleared

    def _lock_piece(self):
        color = self.piece_index + 1
        for x, y in self.cells():
            self.board[y][x] = color
        cleared = self.clear_completed_lines()
        if self.won:
            return "win"
        if not self._spawn_piece():
            return "game_over"
        return "clear" if cleared else "lock"

    def step(self):
        if self.over or self.won:
            return "finished"
        if self.move(0, 1):
            return "fall"
        return self._lock_piece()

    def hard_drop(self):
        if self.over or self.won:
            return "finished"
        while self.move(0, 1):
            pass
        return self._lock_piece()
