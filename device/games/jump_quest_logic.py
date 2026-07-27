class JumpQuestGame:
    WIDTH = 160
    HEIGHT = 128
    PLAYER_W = 9
    PLAYER_H = 11
    LIVES = 3
    GRAVITY = 1
    JUMP_SPEED = -8
    LEVELS = (
        (
            360, 330,
            ((0, 100, 108), (110, 55, 94), (175, 55, 80), (245, 115, 108)),
            (),
        ),
        (
            440, 410,
            ((0, 75, 108), (95, 50, 92), (160, 50, 76), (225, 60, 92), (300, 140, 108)),
            ((330, 97, 305, 380),),
        ),
        (
            475, 445,
            ((0, 70, 108), (90, 45, 90), (150, 45, 72), (215, 45, 90), (280, 50, 72), (345, 130, 108)),
            ((225, 79, 218, 250), (375, 97, 355, 420)),
        ),
        (
            520, 490,
            ((0, 65, 108), (85, 45, 90), (145, 45, 72), (210, 45, 90), (275, 45, 72), (340, 50, 90), (405, 115, 108)),
            ((218, 81, 214, 246), (350, 81, 345, 375), (440, 97, 420, 485)),
        ),
        (
            570, 540,
            ((0, 60, 108), (80, 40, 90), (135, 40, 72), (190, 40, 90), (245, 45, 72), (305, 45, 90), (365, 45, 72), (425, 145, 108)),
            ((140, 63, 138, 165), (250, 63, 248, 280), (370, 63, 368, 400), (460, 97, 440, 520)),
        ),
    )

    def __init__(self):
        self.level_index = 0
        self.reset_level()

    @property
    def level_number(self):
        return self.level_index + 1

    @property
    def level_count(self):
        return len(self.LEVELS)

    def _level_data(self):
        return self.LEVELS[self.level_index]

    def _reset_attempt(self):
        _width, _goal, platforms, enemies = self._level_data()
        self.player_x = 12
        self.player_y = platforms[0][2] - self.PLAYER_H
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.enemies = [[x, y, low, high, 1] for x, y, low, high in enemies]

    def reset_level(self):
        self.world_width, self.goal_x, self.platforms, _enemies = self._level_data()
        self.lives = self.LIVES
        self.cleared = False
        self.over = False
        self._reset_attempt()

    def jump(self):
        if not self.on_ground or self.cleared or self.over:
            return False
        self.vy = self.JUMP_SPEED
        self.on_ground = False
        return True

    def _lose_life(self):
        self.lives -= 1
        if self.lives == 0:
            self.over = True
            return "over"
        self._reset_attempt()
        return "lost_life"

    def _move_enemies(self):
        for enemy in self.enemies:
            enemy[0] += enemy[4]
            if enemy[0] <= enemy[2] or enemy[0] >= enemy[3]:
                enemy[4] = -enemy[4]
                enemy[0] = max(enemy[2], min(enemy[3], enemy[0]))

    def step(self, move=0):
        """Move one frame and return move, stomp, lost_life, clear, or over."""
        if self.cleared:
            return "clear"
        if self.over:
            return "over"

        self.vx = max(-3, min(3, move))
        self.player_x = max(0, min(self.world_width - self.PLAYER_W, self.player_x + self.vx))
        old_bottom = self.player_y + self.PLAYER_H
        self.vy = min(7, self.vy + self.GRAVITY)
        self.player_y += self.vy
        self.on_ground = False
        if self.vy >= 0:
            new_bottom = self.player_y + self.PLAYER_H
            for platform_x, platform_width, platform_y in self.platforms:
                overlaps = (
                    self.player_x + self.PLAYER_W > platform_x
                    and self.player_x < platform_x + platform_width
                )
                if overlaps and old_bottom <= platform_y <= new_bottom:
                    self.player_y = platform_y - self.PLAYER_H
                    self.vy = 0
                    self.on_ground = True
                    break

        self._move_enemies()
        player_bottom = self.player_y + self.PLAYER_H
        for index in range(len(self.enemies) - 1, -1, -1):
            enemy_x, enemy_y, _low, _high, _direction = self.enemies[index]
            overlaps = (
                self.player_x + self.PLAYER_W > enemy_x
                and self.player_x < enemy_x + 9
                and self.player_y + self.PLAYER_H > enemy_y
                and self.player_y < enemy_y + 9
            )
            if overlaps:
                if self.vy > 0 and old_bottom <= enemy_y + 3:
                    del self.enemies[index]
                    self.vy = -5
                    self.on_ground = False
                    return "stomp"
                return self._lose_life()

        if self.player_y > self.HEIGHT:
            return self._lose_life()
        if self.player_x + self.PLAYER_W >= self.goal_x:
            self.cleared = True
            return "clear"
        return "move"

    def next_level(self):
        if not self.cleared:
            return None
        if self.level_index + 1 == self.level_count:
            return "complete"
        self.level_index += 1
        self.reset_level()
        return "next"
