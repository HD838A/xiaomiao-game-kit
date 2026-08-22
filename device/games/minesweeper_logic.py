class MinesweeperGame:
    """八列六行的扫雷游戏，首次翻开的位置及其邻居保证安全。"""

    WIDTH = 8
    HEIGHT = 6
    CELL_COUNT = WIDTH * HEIGHT
    MINE_COUNT = 10

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def _random(self, limit):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed % limit

    def _neighbors(self, index):
        row, column = divmod(index, self.WIDTH)
        for row_delta in (-1, 0, 1):
            for column_delta in (-1, 0, 1):
                if not row_delta and not column_delta:
                    continue
                neighbor_row = row + row_delta
                neighbor_column = column + column_delta
                if 0 <= neighbor_row < self.HEIGHT and 0 <= neighbor_column < self.WIDTH:
                    yield neighbor_row * self.WIDTH + neighbor_column

    def reset(self):
        self.cursor = 0
        self.mines = set()
        self.numbers = [0] * self.CELL_COUNT
        self.revealed = set()
        self.flagged = set()
        self.mines_ready = False
        self.alive = True
        self.won = False

    def _place_mines(self, safe_index):
        protected = {safe_index}
        protected.update(self._neighbors(safe_index))
        candidates = [index for index in range(self.CELL_COUNT) if index not in protected]
        if len(candidates) < self.MINE_COUNT:
            candidates = [index for index in range(self.CELL_COUNT) if index != safe_index]
        for index in range(len(candidates) - 1, 0, -1):
            swap = self._random(index + 1)
            candidates[index], candidates[swap] = candidates[swap], candidates[index]
        self.mines = set(candidates[: self.MINE_COUNT])
        self.numbers = [0] * self.CELL_COUNT
        for mine in self.mines:
            for neighbor in self._neighbors(mine):
                self.numbers[neighbor] += 1
        self.mines_ready = True

    def move(self, direction):
        if not self.alive or self.won:
            return
        row, column = divmod(self.cursor, self.WIDTH)
        if direction == "up":
            row = (row - 1) % self.HEIGHT
        elif direction == "down":
            row = (row + 1) % self.HEIGHT
        elif direction == "left":
            column = (column - 1) % self.WIDTH
        elif direction == "right":
            column = (column + 1) % self.WIDTH
        self.cursor = row * self.WIDTH + column

    def toggle_flag(self, index=None):
        if index is None:
            index = self.cursor
        if not self.alive or self.won or index in self.revealed:
            return None
        if index in self.flagged:
            self.flagged.remove(index)
            return "unflag"
        if len(self.flagged) >= self.MINE_COUNT:
            return None
        self.flagged.add(index)
        return "flag"

    def reveal(self, index=None):
        if index is None:
            index = self.cursor
        if not self.alive or self.won or index in self.revealed or index in self.flagged:
            return None
        if not self.mines_ready:
            self._place_mines(index)
        if index in self.mines:
            self.revealed.update(self.mines)
            self.alive = False
            return "mine"

        pending = [index]
        while pending:
            current = pending.pop()
            if current in self.revealed or current in self.flagged or current in self.mines:
                continue
            self.revealed.add(current)
            if self.numbers[current] == 0:
                pending.extend(self._neighbors(current))

        if len(self.revealed) >= self.CELL_COUNT - self.MINE_COUNT:
            self.won = True
            return "win"
        return "reveal"

    @property
    def remaining_mines(self):
        return self.MINE_COUNT - len(self.flagged)

    @property
    def cleared(self):
        return self.won
