class PinballGame:
    WIDTH = 160
    TOP = 16
    BOTTOM = 114
    BALLS = 3
    TARGET_SCORE = 150
    BUMPERS = (
        (34, 35), (80, 31), (105, 35), (50, 57),
        (110, 57), (35, 78), (80, 78), (125, 78),
    )

    def __init__(self):
        self.reset()

    def reset(self):
        self.score = 0
        self.balls = self.BALLS
        self.left_flipper = False
        self.right_flipper = False
        self.won = False
        self.game_over = False
        self._gravity_ticks = 0
        self._last_bumper = -1
        self._hold_ball()

    def _hold_ball(self):
        self.held = True
        self.ball_x = 140
        self.ball_y = 96
        self.vx = 0
        self.vy = 0

    def launch(self):
        if not self.held or self.game_over:
            return False
        self.held = False
        # Fast, almost vertical launch: it reaches the top field quickly
        # without sending the ball straight into a side wall.
        self.vx = -1
        self.vy = -8
        return True

    def set_flippers(self, left, right):
        self.left_flipper = left
        self.right_flipper = right

    def _bounce_bumpers(self):
        touching = -1
        for index, (bumper_x, bumper_y) in enumerate(self.BUMPERS):
            dx = self.ball_x - bumper_x
            dy = self.ball_y - bumper_y
            if dx * dx + dy * dy <= 100:
                touching = index
                if index == self._last_bumper:
                    return False
                # Keep a bumper collision in play.  The old down-and-sideways
                # impulse could launch a ball from the first bumper straight
                # through the drain before the player could use a flipper.
                self.vx = 1 if dx >= 0 else -1
                self.vy = -5
                self.score += 10
                self._last_bumper = index
                return True
        self._last_bumper = touching
        return False

    def _bounce_flippers(self):
        if self.vy <= 0:
            return False
        left_y = 96 if self.left_flipper else 103
        right_y = 96 if self.right_flipper else 103
        if 22 <= self.ball_x <= 78 and left_y - 3 <= self.ball_y <= left_y + 3:
            self.ball_y = left_y - 4
            self.vx = -4 if self.left_flipper else -2
            self.vy = -5 if self.left_flipper else -3
            return True
        if 80 <= self.ball_x <= 154 and right_y - 3 <= self.ball_y <= right_y + 3:
            self.ball_y = right_y - 4
            self.vx = 4 if self.right_flipper else 2
            self.vy = -5 if self.right_flipper else -3
            return True
        return False

    def step(self):
        """Advance one frame and return idle, hit, lost_ball, or game_over."""
        if self.won:
            return "win"
        if self.game_over:
            return "game_over"
        if self.held:
            return "idle"

        self.ball_x += self.vx
        self.ball_y += self.vy
        self._gravity_ticks += 1
        if self._gravity_ticks == 4:
            self.vy = min(5, self.vy + 1)
            self._gravity_ticks = 0

        if self.ball_x <= 3 or self.ball_x >= self.WIDTH - 4:
            self.vx = -self.vx
            self.ball_x = max(3, min(self.WIDTH - 4, self.ball_x))
        if self.ball_y <= self.TOP + 3:
            self.vy = max(3, abs(self.vy) - 3)
            self.ball_y = self.TOP + 3

        if self._bounce_bumpers():
            if self.score >= self.TARGET_SCORE:
                self.won = True
                return "win"
            return "hit"
        if self._bounce_flippers():
            return "hit"
        if self.ball_y > self.BOTTOM + 5:
            self.balls -= 1
            if self.balls == 0:
                self.game_over = True
                return "game_over"
            self._hold_ball()
            return "lost_ball"
        return "move"
