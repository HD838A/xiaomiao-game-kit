class PongGame:
    """适合小喵掌机的单人乒乓球逻辑。"""

    # 游戏区域避开顶部标题栏和底部操作提示，所有坐标均使用屏幕像素。
    WIDTH = 160
    FIELD_TOP = 20
    FIELD_BOTTOM = 112
    PADDLE_HEIGHT = 20
    PADDLE_LIMIT_TOP = FIELD_TOP + 2
    PADDLE_LIMIT_BOTTOM = FIELD_BOTTOM - PADDLE_HEIGHT - 2
    PADDLE_SPEED = 4
    AI_SPEED = 2
    BALL_SIZE = 4
    BALL_START_X = WIDTH // 2 - BALL_SIZE // 2
    BALL_START_Y = (FIELD_TOP + FIELD_BOTTOM) // 2
    WIN_SCORE = 5

    def __init__(self):
        self.reset()

    def reset(self):
        # started 表示已经开球，over 表示一方先拿到 WIN_SCORE 分。
        # 每次得分后只重置球的位置，不清零比分；整局结束后再由 A 键重开。
        self.player_y = (self.FIELD_TOP + self.FIELD_BOTTOM - self.PADDLE_HEIGHT) // 2
        self.ai_y = self.player_y
        self.player_score = 0
        self.ai_score = 0
        self.ball_x = self.BALL_START_X
        self.ball_y = self.BALL_START_Y
        self.ball_dx = 2
        self.ball_dy = 1
        self.started = False
        self.over = False
        self.winner = None
        self.rally = 0

    def start(self):
        if self.over:
            self.reset()
        self.started = True
        return "start"

    def move_player(self, delta):
        # 挡板只能在球场上下边界内移动，避免绘制时越出屏幕。
        self.player_y = max(
            self.PADDLE_LIMIT_TOP,
            min(self.PADDLE_LIMIT_BOTTOM, self.player_y + delta),
        )

    def _serve(self, direction):
        # direction 为 1 时球向右飞，为 -1 时球向左飞。
        # 发球方向始终朝向对手，让得分方发球后继续承受回球压力。
        self.ball_x = self.BALL_START_X
        self.ball_y = self.BALL_START_Y
        self.ball_dx = 2 if direction >= 0 else -2
        self.ball_dy = 1 if self.rally % 2 == 0 else -1

    def _point(self, side):
        if side == "player":
            self.player_score += 1
            event = "player_point"
        else:
            self.ai_score += 1
            event = "ai_point"

        self.rally += 1
        if self.player_score >= self.WIN_SCORE or self.ai_score >= self.WIN_SCORE:
            self.over = True
            self.started = False
            self.winner = "player" if self.player_score > self.ai_score else "ai"
            return "win" if self.winner == "player" else "lose"

        # 得分方发球，球朝向对手。
        self._serve(1 if side == "player" else -1)
        return event

    def _move_ai(self):
        # AI 只追踪球的中心，并限制每帧移动距离，保留可玩的反应空间。
        target = self.ball_y + self.BALL_SIZE // 2 - self.PADDLE_HEIGHT // 2
        if self.ai_y < target:
            self.ai_y = min(self.ai_y + self.AI_SPEED, target)
        elif self.ai_y > target:
            self.ai_y = max(self.ai_y - self.AI_SPEED, target)
        self.ai_y = max(self.PADDLE_LIMIT_TOP, min(self.PADDLE_LIMIT_BOTTOM, self.ai_y))

    def _bounce_from_paddle(self, paddle_y, direction):
        # 球击中挡板的不同高度会改变垂直速度，打在边缘会产生更大的斜角。
        center = paddle_y + self.PADDLE_HEIGHT // 2
        offset = self.ball_y + self.BALL_SIZE // 2 - center
        self.ball_dx = direction * 2
        if offset < -5:
            self.ball_dy = -2
        elif offset > 5:
            self.ball_dy = 2
        elif self.ball_dy == 0:
            self.ball_dy = 1

    def step(self):
        """推进一帧，返回得分或胜负事件；未开球时返回 None。"""
        if not self.started or self.over:
            return None

        self._move_ai()
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy

        # 先处理上下墙反弹，再判断是否越过左右底线；这样漏接球不会被挡板误判为反弹。
        if self.ball_y <= self.FIELD_TOP:
            self.ball_y = self.FIELD_TOP
            self.ball_dy = abs(self.ball_dy)
        elif self.ball_y + self.BALL_SIZE >= self.FIELD_BOTTOM:
            self.ball_y = self.FIELD_BOTTOM - self.BALL_SIZE
            self.ball_dy = -abs(self.ball_dy)

        if self.ball_x + self.BALL_SIZE < 0:
            return self._point("ai")
        if self.ball_x > self.WIDTH:
            return self._point("player")

        left_x = 8
        right_x = self.WIDTH - 12
        # 左挡板属于玩家，右挡板属于 AI。只有球正朝向挡板时才检测碰撞。
        if self.ball_dx < 0 and self.ball_x <= left_x + 4:
            if self.player_y - self.BALL_SIZE < self.ball_y + self.BALL_SIZE and self.player_y + self.PADDLE_HEIGHT > self.ball_y:
                self.ball_x = left_x + 4
                self._bounce_from_paddle(self.player_y, 1)
        elif self.ball_dx > 0 and self.ball_x + self.BALL_SIZE >= right_x:
            if self.ai_y - self.BALL_SIZE < self.ball_y + self.BALL_SIZE and self.ai_y + self.PADDLE_HEIGHT > self.ball_y:
                self.ball_x = right_x - self.BALL_SIZE
                self._bounce_from_paddle(self.ai_y, -1)

        return "move"
