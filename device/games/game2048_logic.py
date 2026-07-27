class Game2048:
    SIZE = 4
    GOAL = 2048
    DIRECTIONS = ("up", "down", "left", "right")

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def _next_random(self):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed

    def reset(self):
        self.board = [[0] * self.SIZE for _ in range(self.SIZE)]
        self.score = 0
        self.won = False
        self.over = False
        self._spawn()
        self._spawn()

    def empty_cells(self):
        return [
            (x, y)
            for y in range(self.SIZE)
            for x in range(self.SIZE)
            if self.board[y][x] == 0
        ]

    def _spawn(self):
        cells = self.empty_cells()
        if not cells:
            return False
        x, y = cells[self._next_random() % len(cells)]
        self.board[y][x] = 4 if self._next_random() % 10 == 0 else 2
        return True

    @staticmethod
    def _merge_line(line):
        values = [value for value in line if value]
        merged = []
        gained = 0
        index = 0
        while index < len(values):
            if index + 1 < len(values) and values[index] == values[index + 1]:
                value = values[index] * 2
                merged.append(value)
                gained += value
                index += 2
            else:
                merged.append(values[index])
                index += 1
        merged.extend([0] * (len(line) - len(merged)))
        return merged, gained

    def _line_points(self, direction, index):
        if direction in ("left", "right"):
            points = [(x, index) for x in range(self.SIZE)]
        else:
            points = [(index, y) for y in range(self.SIZE)]
        if direction in ("right", "down"):
            points.reverse()
        return points

    def can_move(self):
        if self.empty_cells():
            return True
        for y in range(self.SIZE):
            for x in range(self.SIZE):
                value = self.board[y][x]
                if x + 1 < self.SIZE and value == self.board[y][x + 1]:
                    return True
                if y + 1 < self.SIZE and value == self.board[y + 1][x]:
                    return True
        return False

    def move(self, direction):
        if direction not in self.DIRECTIONS:
            raise ValueError("Unknown direction")
        if self.won or self.over:
            return "finished"

        changed = False
        gained = 0
        for index in range(self.SIZE):
            points = self._line_points(direction, index)
            before = [self.board[y][x] for x, y in points]
            after, line_score = self._merge_line(before)
            if after != before:
                changed = True
                for point, value in zip(points, after):
                    self.board[point[1]][point[0]] = value
            gained += line_score

        if not changed:
            if not self.can_move():
                self.over = True
                return "over"
            return "blocked"

        self.score += gained
        if any(value >= self.GOAL for row in self.board for value in row):
            self.won = True
            return "win"
        self._spawn()
        if not self.can_move():
            self.over = True
            return "over"
        return "move"
