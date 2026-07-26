class GomokuGame:
    SIZE = 15
    EMPTY = 0
    BLACK = 1
    WHITE = 2

    MODE_AI = "ai"
    MODE_TWO_PLAYER = "two_player"

    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"
    DIFFICULTIES = (EASY, NORMAL, HARD)

    DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))

    def __init__(self, mode=MODE_AI, difficulty=NORMAL):
        if mode not in (self.MODE_AI, self.MODE_TWO_PLAYER):
            raise ValueError("Unknown game mode")
        if difficulty not in self.DIFFICULTIES:
            raise ValueError("Unknown AI difficulty")
        self.mode = mode
        self.difficulty = difficulty
        self.reset()

    def reset(self):
        self.board = [
            [self.EMPTY for _ in range(self.SIZE)]
            for _ in range(self.SIZE)
        ]
        self.current = self.BLACK
        self.winner = self.EMPTY
        self.draw = False
        self.moves = 0

    def in_bounds(self, x, y):
        return 0 <= x < self.SIZE and 0 <= y < self.SIZE

    def _count(self, x, y, dx, dy, player):
        count = 0
        x += dx
        y += dy
        while self.in_bounds(x, y) and self.board[y][x] == player:
            count += 1
            x += dx
            y += dy
        return count

    def _has_five_from(self, x, y, player):
        for dx, dy in self.DIRECTIONS:
            total = 1
            total += self._count(x, y, dx, dy, player)
            total += self._count(x, y, -dx, -dy, player)
            if total >= 5:
                return True
        return False

    def place(self, x, y):
        if self.winner or self.draw or not self.in_bounds(x, y):
            return "invalid"
        if self.board[y][x] != self.EMPTY:
            return "invalid"

        player = self.current
        self.board[y][x] = player
        self.moves += 1
        if self._has_five_from(x, y, player):
            self.winner = player
            return "win"
        if self.moves == self.SIZE * self.SIZE:
            self.draw = True
            return "draw"

        self.current = self.WHITE if player == self.BLACK else self.BLACK
        return "move"

    def _would_win(self, x, y, player):
        self.board[y][x] = player
        result = self._has_five_from(x, y, player)
        self.board[y][x] = self.EMPTY
        return result

    def _line_shape(self, x, y, dx, dy, player):
        count = 1
        open_ends = 0
        for step in (1, -1):
            nx = x + dx * step
            ny = y + dy * step
            while self.in_bounds(nx, ny) and self.board[ny][nx] == player:
                count += 1
                nx += dx * step
                ny += dy * step
            if self.in_bounds(nx, ny) and self.board[ny][nx] == self.EMPTY:
                open_ends += 1
        return count, open_ends

    def _line_score(self, x, y, dx, dy, player):
        count, open_ends = self._line_shape(x, y, dx, dy, player)

        if count >= 5:
            return 100000
        if count == 4:
            return 12000 if open_ends == 2 else 3500
        if count == 3:
            return 1800 if open_ends == 2 else 350
        if count == 2:
            return 180 if open_ends == 2 else 40
        return 12 if open_ends == 2 else 2

    def _move_score(self, x, y, player):
        return sum(
            self._line_score(x, y, dx, dy, player)
            for dx, dy in self.DIRECTIONS
        )

    def _fork_score(self, x, y, player):
        threats = 0
        for dx, dy in self.DIRECTIONS:
            count, open_ends = self._line_shape(x, y, dx, dy, player)
            if count >= 4 and open_ends:
                threats += 2
            elif count == 3 and open_ends == 2:
                threats += 1
        return threats * threats * 900

    def choose_ai_move(self):
        """Return and play a white move: win first, then block, then score."""
        if self.mode != self.MODE_AI or self.current != self.WHITE:
            return None

        empty = []
        for y in range(self.SIZE):
            for x in range(self.SIZE):
                if self.board[y][x] == self.EMPTY:
                    empty.append((x, y))

        for player in (self.WHITE, self.BLACK):
            for x, y in empty:
                if self._would_win(x, y, player):
                    result = self.place(x, y)
                    return (x, y, result)

        center = self.SIZE // 2
        ranked = []
        for x, y in empty:
            attack = self._move_score(x, y, self.WHITE)
            defense = self._move_score(x, y, self.BLACK)
            if self.difficulty == self.HARD:
                score = attack * 3 // 2 + defense * 3 // 2
                score += self._fork_score(x, y, self.WHITE)
                score += self._fork_score(x, y, self.BLACK)
            else:
                score = attack * 11 // 10 + defense
            distance = abs(x - center) + abs(y - center)
            ranked.append((score, distance, x, y))

        ranked.sort(key=lambda item: (-item[0], item[1], item[3], item[2]))
        if self.difficulty == self.EASY:
            # Keep simple mode varied without a random-number dependency.
            choice = ranked[self.moves % min(5, len(ranked))]
        else:
            choice = ranked[0]

        result = self.place(choice[2], choice[3])
        return (choice[2], choice[3], result)
