class DiceDuelGame:
    """双人猜大小：每局 1 元，先让对方资金归零者获胜。"""

    START_MONEY = 5
    WAGER = 1
    ROLL_FRAMES = 16
    SMALL = 0
    BIG = 1

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def reset(self):
        self.money = [self.START_MONEY, self.START_MONEY]
        self.guesses = [self.SMALL, self.SMALL]
        self.phase = "p1"
        self.dice = [1, 1]
        self.roll_frame = 0
        self.total = 2
        self.is_big = False
        self.winner = None
        self.game_winner = None

    def _next_random(self):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed

    @staticmethod
    def guess_text(guess):
        return "BIG" if guess else "SMALL"

    def toggle_guess(self):
        if self.phase == "p1":
            self.guesses[0] = 1 - self.guesses[0]
            return "p1"
        if self.phase == "p2":
            self.guesses[1] = 1 - self.guesses[1]
            return "p2"
        return None

    def confirm_guess(self):
        if self.phase == "p1":
            self.phase = "p2"
            return "p2"
        if self.phase == "p2":
            self.phase = "ready"
            return "ready"
        return None

    def start_roll(self):
        if self.phase != "ready":
            return None
        self.phase = "rolling"
        self.roll_frame = 0
        return "rolling"

    def roll_step(self):
        if self.phase != "rolling":
            return None
        self.dice[0] = self._next_random() % 6 + 1
        self.dice[1] = self._next_random() % 6 + 1
        self.roll_frame += 1
        if self.roll_frame < self.ROLL_FRAMES:
            return "rolling"
        self.total = self.dice[0] + self.dice[1]
        self.is_big = self.total >= 7
        correct = [guess == self.is_big for guess in self.guesses]
        self.winner = None
        if correct[0] != correct[1]:
            self.winner = 0 if correct[0] else 1
            loser = 1 - self.winner
            self.money[loser] -= self.WAGER
            self.money[self.winner] += self.WAGER
        if self.money[0] == 0:
            self.game_winner = 1
        elif self.money[1] == 0:
            self.game_winner = 0
        self.phase = "result"
        return "game_over" if self.game_winner is not None else "result"

    def next_round(self):
        if self.phase != "result" or self.game_winner is not None:
            return None
        self.guesses = [self.SMALL, self.SMALL]
        self.phase = "p1"
        self.winner = None
        return "p1"
