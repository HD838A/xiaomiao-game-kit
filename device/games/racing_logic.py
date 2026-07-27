"""Pure rules for the endless road-racing survival game."""


LANE_COUNT = 3


class RoadRacingGame:
    """A fixed-position car that survives a continuously scrolling road."""

    LANE_X = (45, 80, 115)
    PLAYER_Y = 94
    SPEED = 4
    ROW_SPACING = 82
    COLLISION_HALF_HEIGHT = 12
    MAX_HITS = 3
    _ROW_PATTERNS = (
        (0,), (2,), (1,), (0, 1), (2,), (1, 2), (0,), (0, 2),
        (1,), (2,), (0, 1), (1, 2), (0,), (0, 2),
    )

    def __init__(self):
        self.reset()

    def reset(self):
        self.lane = 1
        self.progress = 0
        self.hits = 0
        self.over = False
        self._last_hit_row = -1

    def move_left(self):
        self.lane = max(0, self.lane - 1)

    def move_right(self):
        self.lane = min(LANE_COUNT - 1, self.lane + 1)

    def obstacle_lanes(self, row_index):
        """Return the blocked lanes for a deterministic, always-passable row."""
        return self._ROW_PATTERNS[row_index % len(self._ROW_PATTERNS)]

    def obstacle_y(self, row_index):
        return -70 - row_index * self.ROW_SPACING + self.progress

    def _collision_row(self):
        first_row = max(0, (self.progress - self.PLAYER_Y - 82) // self.ROW_SPACING)
        last_row = (self.progress - self.PLAYER_Y + 82) // self.ROW_SPACING + 1
        for row_index in range(first_row, max(first_row, last_row) + 1):
            y = self.obstacle_y(row_index)
            if (
                self.PLAYER_Y - self.COLLISION_HALF_HEIGHT <= y
                <= self.PLAYER_Y + self.COLLISION_HALF_HEIGHT
                and self.lane in self.obstacle_lanes(row_index)
                and row_index != self._last_hit_row
            ):
                return row_index
        return None

    def _move_to_open_lane(self, row_index):
        blocked = self.obstacle_lanes(row_index)
        open_lanes = [lane for lane in range(LANE_COUNT) if lane not in blocked]
        self.lane = min(open_lanes, key=lambda lane: abs(lane - self.lane))

    def step(self):
        """Advance the road and return drive, hit, or game_over."""
        if self.over:
            return "game_over"
        self.progress += self.SPEED
        row_index = self._collision_row()
        if row_index is None:
            return "drive"

        self._last_hit_row = row_index
        self._move_to_open_lane(row_index)
        self.hits += 1
        if self.hits >= self.MAX_HITS:
            self.over = True
            return "game_over"
        return "hit"
