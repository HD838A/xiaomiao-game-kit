class AirBattleGame:
    WIDTH = 160
    HEIGHT = 128
    PLAYER_Y = 103
    WIN_SCORE = 50
    SPAWN_EVERY = 12
    POWERUP_DURATION_MS = 10000
    AOE_RADIUS = 18
    NORMAL_SHOT_MS = 110
    RAPID_SHOT_MS = 55

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def reset(self):
        self.player_x = self.WIDTH // 2
        self.bullets = []
        self.enemies = []
        self.enemy_bullets = []
        self.powerups = []
        self.powerup_type = None
        self.powerup_remaining_ms = 0
        self.score = 0
        self.lives = 10
        self.frame = 0
        self.won = False
        self.over = False

    def _random(self, limit):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed % limit

    def move_player(self, delta):
        if not self.won and not self.over:
            self.player_x = max(5, min(self.WIDTH - 6, self.player_x + delta))

    def shoot(self):
        if self.won or self.over:
            return False
        self.bullets.append((self.player_x, self.PLAYER_Y - 5))
        return True

    @property
    def shot_interval_ms(self):
        return self.RAPID_SHOT_MS if self.powerup_type == "rapid" else self.NORMAL_SHOT_MS

    @property
    def powerup_seconds(self):
        return (self.powerup_remaining_ms + 999) // 1000

    def drop_powerup(self):
        if self.won or self.over:
            return False
        x = 8 + self._random(self.WIDTH - 16)
        kind = "aoe" if self._random(2) == 0 else "rapid"
        self.powerups.append((x, 18, kind))
        return True

    def activate_powerup(self, kind):
        if kind not in ("aoe", "rapid"):
            return False
        self.powerup_type = kind
        self.powerup_remaining_ms = self.POWERUP_DURATION_MS
        return True

    def _spawn_enemy(self):
        x = 8 + self._random(self.WIDTH - 16)
        speed = 1 + self.score // 20
        self.enemies.append((x, 17, speed))

    def fire_enemy_bullet(self):
        if not self.enemies or self.won or self.over:
            return False
        enemy_x, enemy_y, _speed = self.enemies[self._random(len(self.enemies))]
        self.enemy_bullets.append((enemy_x, enemy_y + 5))
        return True

    def step(self, elapsed_ms=35):
        if self.won or self.over:
            return "finished"

        if self.powerup_remaining_ms:
            self.powerup_remaining_ms = max(0, self.powerup_remaining_ms - elapsed_ms)
            if self.powerup_remaining_ms == 0:
                self.powerup_type = None

        self.frame += 1
        if self.frame % self.SPAWN_EVERY == 0:
            self._spawn_enemy()

        self.bullets = [(x, y - 5) for x, y in self.bullets if y > 5]
        moved_enemies = []
        for x, y, speed in self.enemies:
            if x < self.player_x:
                x += 1
            elif x > self.player_x:
                x -= 1
            moved_enemies.append((x, y + speed, speed))
        self.enemies = moved_enemies
        self.enemy_bullets = [(x, y + 3) for x, y in self.enemy_bullets if y < self.HEIGHT]
        self.powerups = [(x, y + 1, kind) for x, y, kind in self.powerups if y < self.HEIGHT]

        remaining_bullets = []
        remaining_enemies = list(self.enemies)
        hits = 0
        for bullet_x, bullet_y in self.bullets:
            hit_index = None
            for index, (enemy_x, enemy_y, _speed) in enumerate(remaining_enemies):
                if abs(bullet_x - enemy_x) <= 5 and abs(bullet_y - enemy_y) <= 7:
                    hit_index = index
                    break
            if hit_index is None:
                remaining_bullets.append((bullet_x, bullet_y))
            else:
                hit_x, hit_y, _speed = remaining_enemies[hit_index]
                if self.powerup_type == "aoe":
                    safe_enemies = []
                    for enemy_x, enemy_y, speed in remaining_enemies:
                        if abs(enemy_x - hit_x) <= self.AOE_RADIUS and abs(enemy_y - hit_y) <= self.AOE_RADIUS:
                            hits += 1
                        else:
                            safe_enemies.append((enemy_x, enemy_y, speed))
                    remaining_enemies = safe_enemies
                else:
                    del remaining_enemies[hit_index]
                    hits += 1
        self.bullets = remaining_bullets
        self.enemies = remaining_enemies
        if hits:
            self.score += hits
            if self.score >= self.WIN_SCORE:
                self.won = True
                return "win"

        damage = 0
        safe_enemies = []
        for enemy_x, enemy_y, speed in self.enemies:
            if enemy_y >= self.PLAYER_Y - 7 and abs(enemy_x - self.player_x) <= 8:
                damage += 1
            else:
                safe_enemies.append((enemy_x, enemy_y, speed))
        self.enemies = safe_enemies

        collected_powerup = False
        safe_powerups = []
        for powerup_x, powerup_y, kind in self.powerups:
            if powerup_y >= self.PLAYER_Y - 7 and abs(powerup_x - self.player_x) <= 8:
                self.activate_powerup(kind)
                collected_powerup = True
            else:
                safe_powerups.append((powerup_x, powerup_y, kind))
        self.powerups = safe_powerups

        safe_enemy_bullets = []
        for bullet_x, bullet_y in self.enemy_bullets:
            if bullet_y >= self.PLAYER_Y - 7 and abs(bullet_x - self.player_x) <= 6:
                damage += 1
            else:
                safe_enemy_bullets.append((bullet_x, bullet_y))
        self.enemy_bullets = safe_enemy_bullets
        if damage:
            self.lives = max(0, self.lives - damage)
            if self.lives == 0:
                self.over = True
                return "game_over"
            if hits:
                return "hit_hurt_powerup" if collected_powerup else "hit_hurt"
            return "hurt_powerup" if collected_powerup else "hurt"
        if hits:
            return "hit_powerup" if collected_powerup else "hit"
        return "powerup" if collected_powerup else "move"
