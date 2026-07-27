class StarRunGame:
    WIDTH = 160
    PLAYER_Y = 103
    PLAYER_SPEED = 5
    LIVES = 1
    GOALS = (4, 5, 6, 7, 8)
    TIME_LIMITS = (18, 20, 22, 24, 26)

    def __init__(self, level=1, seed=1):
        if not 1 <= level <= len(self.GOALS):
            raise ValueError("Unknown level")
        self.seed = seed & 0x7FFFFFFF
        self.level = level
        self.reset_level()

    def _next_random(self):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed

    @property
    def goal(self):
        return self.GOALS[self.level - 1]

    @property
    def seconds_left(self):
        return max(0, (self.time_left_ms + 999) // 1000)

    def reset_level(self):
        self.player_x = self.WIDTH // 2
        self.lives = self.LIVES
        self.stars = 0
        self.items = []
        self.ticks = 0
        self.time_left_ms = self.TIME_LIMITS[self.level - 1] * 1000
        self.cleared = False
        self.over = False
        self.timed_out = False

    def move(self, delta):
        self.player_x = max(8, min(self.WIDTH - 9, self.player_x + delta))

    def _spawn_item(self):
        x = 12 + self._next_random() % (self.WIDTH - 24)
        # Higher levels introduce bombs more often, while stars always remain
        # plentiful enough for a careful player to clear the stage.
        bomb = self._next_random() % (9 - self.level) == 0
        self.items.append([x, 18, bomb])

    def step(self, elapsed_ms=0):
        """Advance falling items and return move, star, hit, clear, or over."""
        if self.cleared:
            return "clear"
        if self.over:
            return "over"
        self.time_left_ms -= elapsed_ms
        if self.time_left_ms <= 0:
            self.time_left_ms = 0
            self.timed_out = True
            self.over = True
            return "timeout"
        self.ticks += 1
        if self.ticks % max(9, 18 - self.level * 2) == 0:
            self._spawn_item()

        event = "move"
        remaining = []
        speed = 2 + self.level // 2
        for x, y, bomb in self.items:
            y += speed
            if y >= self.PLAYER_Y - 5 and abs(x - self.player_x) <= 11:
                if bomb:
                    self.lives -= 1
                    event = "hit"
                    if self.lives == 0:
                        self.over = True
                        return "over"
                else:
                    self.stars += 1
                    event = "star"
                    if self.stars >= self.goal:
                        self.cleared = True
                        return "clear"
            elif y < 116:
                remaining.append([x, y, bomb])
        self.items = remaining
        return event

    def next_level(self):
        if not self.cleared:
            return None
        if self.level == len(self.GOALS):
            return "complete"
        self.level += 1
        self.reset_level()
        return "next"
