class BreakoutGame:
    WIDTH = 160
    HEIGHT = 128
    PADDLE_Y = 119
    PADDLE_W = 30
    PADDLE_H = 4
    BALL_SIZE = 4
    BRICK_W = 20
    BRICK_H = 7
    BRICK_TOP = 18
    BRICK_ROWS = 4
    BRICK_COLS = 8

    def __init__(self):
        self.reset()

    def reset(self):
        self.paddle_x = (self.WIDTH - self.PADDLE_W) // 2
        self.ball_x = self.WIDTH // 2
        self.ball_y = self.PADDLE_Y - 7
        self.ball_dx = 2
        self.ball_dy = -2
        self.launched = False
        self.alive = True
        self.won = False
        self.score = 0
        self.bricks = set()
        for row in range(self.BRICK_ROWS):
            for col in range(self.BRICK_COLS):
                self.bricks.add((col, row))

    def move_paddle(self, delta):
        self.paddle_x = max(
            0,
            min(self.WIDTH - self.PADDLE_W, self.paddle_x + delta),
        )
        if not self.launched:
            self.ball_x = self.paddle_x + self.PADDLE_W // 2

    def launch(self):
        if self.alive:
            self.launched = True

    @staticmethod
    def _overlap(ax, ay, aw, ah, bx, by, bw, bh):
        return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by

    def _bounce_off_brick(self, bx, by, bw, bh):
        """Reverse the velocity axis for the brick face the ball entered."""
        if self.ball_dx > 0 and self.ball_x + self.BALL_SIZE <= bx:
            self.ball_dx = -abs(self.ball_dx)
        elif self.ball_dx < 0 and self.ball_x >= bx + bw:
            self.ball_dx = abs(self.ball_dx)
        elif self.ball_dy > 0 and self.ball_y + self.BALL_SIZE <= by:
            self.ball_dy = -abs(self.ball_dy)
        elif self.ball_dy < 0 and self.ball_y >= by + bh:
            self.ball_dy = abs(self.ball_dy)
        else:
            # A corner or already-overlapping hit: prefer the dominant motion.
            if abs(self.ball_dx) > abs(self.ball_dy):
                self.ball_dx = -self.ball_dx
            else:
                self.ball_dy = -self.ball_dy

    def step(self):
        if not self.alive or not self.launched:
            return "idle"

        next_x = self.ball_x + self.ball_dx
        next_y = self.ball_y + self.ball_dy

        if next_x <= 0 or next_x + self.BALL_SIZE >= self.WIDTH:
            self.ball_dx = -self.ball_dx
            next_x = self.ball_x + self.ball_dx

        if next_y <= 0:
            self.ball_dy = abs(self.ball_dy)
            next_y = self.ball_y + self.ball_dy

        if self._overlap(
            next_x,
            next_y,
            self.BALL_SIZE,
            self.BALL_SIZE,
            self.paddle_x,
            self.PADDLE_Y,
            self.PADDLE_W,
            self.PADDLE_H,
        ) and self.ball_dy > 0:
            hit = next_x + self.BALL_SIZE // 2 - self.paddle_x
            self.ball_dx = -2 if hit < self.PADDLE_W // 2 else 2
            self.ball_dy = -abs(self.ball_dy)
            return "paddle"

        hit_brick = None
        for brick in self.bricks:
            bx = brick[0] * self.BRICK_W
            by = self.BRICK_TOP + brick[1] * self.BRICK_H
            if self._overlap(
                next_x,
                next_y,
                self.BALL_SIZE,
                self.BALL_SIZE,
                bx,
                by,
                self.BRICK_W - 1,
                self.BRICK_H - 1,
            ):
                hit_brick = brick
                break

        if hit_brick is not None:
            self.bricks.remove(hit_brick)
            bx = hit_brick[0] * self.BRICK_W
            by = self.BRICK_TOP + hit_brick[1] * self.BRICK_H
            self._bounce_off_brick(bx, by, self.BRICK_W - 1, self.BRICK_H - 1)
            self.score += 10
            if not self.bricks:
                self.alive = False
                self.won = True
                return "won"
            return "brick"

        self.ball_x = next_x
        self.ball_y = next_y

        if self.ball_y > self.HEIGHT:
            self.alive = False
            return "dead"

        return "move"
