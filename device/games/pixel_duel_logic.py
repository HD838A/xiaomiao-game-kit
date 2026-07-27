class PixelDuelGame:
    """一个不依赖硬件的三战回合制小战役。"""

    MAX_HP = 30
    MAX_MP = 6
    ENEMIES = (
        ("SLIME", 16, 3),
        ("GOBLIN", 24, 5),
        ("DRAGON", 34, 6),
    )
    ACTIONS = ("ATTACK", "MAGIC", "HEAL")

    def __init__(self):
        self.battle = 1
        self.selection = 0
        self.player_hp = self.MAX_HP
        self.player_mp = self.MAX_MP
        self.turn = 0
        self.cleared = False
        self.over = False
        self._load_enemy()

    @property
    def enemy_name(self):
        return self.ENEMIES[self.battle - 1][0]

    @property
    def enemy_max_hp(self):
        return self.ENEMIES[self.battle - 1][1]

    @property
    def enemy_power(self):
        return self.ENEMIES[self.battle - 1][2]

    def _load_enemy(self):
        self.enemy_hp = self.enemy_max_hp

    def move_selection(self, delta):
        self.selection = (self.selection + delta) % len(self.ACTIONS)

    def _enemy_turn(self):
        # 固定但有轻微起伏的伤害，既可预测又不会每回合完全相同。
        damage = self.enemy_power + self.turn % 3
        self.player_hp = max(0, self.player_hp - damage)
        if self.player_hp == 0:
            self.over = True
            return "defeat"
        return "enemy"

    def take_turn(self, action=None):
        """执行一次玩家行动，返回行动、获胜或失败事件。"""
        if self.cleared or self.over:
            return None
        if action is None:
            action = self.ACTIONS[self.selection]
        if action not in self.ACTIONS:
            raise ValueError("Unknown action")

        if action == "ATTACK":
            damage = 6 + self.turn % 3
            event = "attack"
        elif action == "MAGIC":
            if self.player_mp < 2:
                return "no_mp"
            self.player_mp -= 2
            damage = 11 + self.turn % 2
            event = "magic"
        else:
            if self.player_mp < 1:
                return "no_mp"
            self.player_mp -= 1
            self.player_hp = min(self.MAX_HP, self.player_hp + 9)
            damage = 0
            event = "heal"

        self.turn += 1
        self.enemy_hp = max(0, self.enemy_hp - damage)
        if self.enemy_hp == 0:
            if self.battle == len(self.ENEMIES):
                self.cleared = True
                return "complete"
            return "victory"

        result = self._enemy_turn()
        if result == "defeat":
            return result
        return event

    def next_battle(self):
        if self.over or self.cleared or self.enemy_hp != 0:
            return None
        self.battle += 1
        # 每场战斗之间在营地完全恢复魔力，确保玩家能规划技能并通关。
        self.player_mp = self.MAX_MP
        self._load_enemy()
        return "next"

    def reset(self):
        self.__init__()
