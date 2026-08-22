class MemoryMatchGame:
    """四列三行的记忆翻牌游戏。"""

    COLUMNS = 4
    ROWS = 3
    PAIR_COUNT = COLUMNS * ROWS // 2

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def _random(self, limit):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed % limit

    def _new_deck(self):
        deck = [value for value in range(self.PAIR_COUNT) for _ in range(2)]
        for index in range(len(deck) - 1, 0, -1):
            swap = self._random(index + 1)
            deck[index], deck[swap] = deck[swap], deck[index]
        return deck

    def reset(self):
        self.deck = self._new_deck()
        self.cursor = 0
        self.revealed = set()
        self.first_card = None
        self.mismatch = None
        self.matched_pairs = 0
        self.moves = 0
        self.cleared = False

    @property
    def locked(self):
        return self.mismatch is not None

    @property
    def selection(self):
        return self.cursor

    def move(self, direction):
        if self.locked or self.cleared:
            return
        row, column = divmod(self.cursor, self.COLUMNS)
        if direction == "up":
            row = (row - 1) % self.ROWS
        elif direction == "down":
            row = (row + 1) % self.ROWS
        elif direction == "left":
            column = (column - 1) % self.COLUMNS
        elif direction == "right":
            column = (column + 1) % self.COLUMNS
        self.cursor = row * self.COLUMNS + column

    def flip(self):
        """翻开当前牌，返回 first/match/mismatch/clear 等事件。"""
        if self.locked or self.cleared or self.cursor in self.revealed:
            return None

        self.moves += 1
        if self.first_card is None:
            self.first_card = self.cursor
            self.revealed.add(self.cursor)
            return "first"

        second = self.cursor
        self.revealed.add(second)
        first = self.first_card
        self.first_card = None
        if self.deck[first] == self.deck[second]:
            self.matched_pairs += 1
            if self.matched_pairs == self.PAIR_COUNT:
                self.cleared = True
                return "clear"
            return "match"

        self.mismatch = (first, second)
        return "mismatch"

    def resolve_mismatch(self):
        if self.mismatch is None:
            return False
        first, second = self.mismatch
        self.revealed.discard(first)
        self.revealed.discard(second)
        self.mismatch = None
        return True
