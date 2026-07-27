class CatchItGame:
    """五关水果接取游戏：只接苹果，其他水果会扣一条命。"""

    WIDTH = 160
    PLAYER_Y = 103
    PLAYER_SPEED = 5
    LIVES = 3
    GOALS = (4, 5, 6, 7, 8)
    APPLE = 0
    ORANGE = 1
    BANANA = 2
    GRAPE = 3
    FRUITS = ("APPLE", "ORANGE", "BANANA", "GRAPE")

    def __init__(self, level=1, seed=1):
        if not 1 <= level <= len(self.GOALS):
            raise ValueError("Unknown level")
        self.level = level
        self.seed = seed & 0x7FFFFFFF
        self.reset_level()

    @property
    def goal(self):
        return self.GOALS[self.level - 1]

    def _next_random(self):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed

    def reset_level(self):
        self.player_x = self.WIDTH // 2
        self.lives = self.LIVES
        self.caught = 0
        self.items = []
        self.ticks = 0
        self.cleared = False
        self.over = False

    def move(self, delta):
        self.player_x = max(11, min(self.WIDTH - 12, self.player_x + delta))

    def _spawn_item(self):
        x = 10 + self._next_random() % (self.WIDTH - 20)
        # 高关卡苹果更稀少，非苹果水果更多，难度随关卡提高。
        apple_chance = max(3, 8 - self.level)
        fruit = self.APPLE if self._next_random() % 10 < apple_chance else (
            1 + self._next_random() % 3
        )
        self.items.append([x, 18, fruit])

    def step(self):
        if self.cleared:
            return "clear"
        if self.over:
            return "over"
        self.ticks += 1
        if self.ticks % max(8, 18 - self.level * 2) == 0:
            self._spawn_item()

        event = "move"
        remaining = []
        speed = 2 + self.level // 2
        for x, y, fruit in self.items:
            y += speed
            if y >= self.PLAYER_Y - 4 and abs(x - self.player_x) <= 13:
                if fruit != self.APPLE:
                    self.lives -= 1
                    event = "bad_fruit"
                    if self.lives == 0:
                        self.over = True
                        return "over"
                else:
                    self.caught += 1
                    event = "apple"
                    if self.caught >= self.goal:
                        self.cleared = True
                        return "clear"
            elif y < 115:
                remaining.append([x, y, fruit])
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
