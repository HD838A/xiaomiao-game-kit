class TextQuestGame:
    """小型分支文字冒险；所有路线都可回到星石神殿完成冒险。"""

    MAX_HP = 1
    SCENES = {
        0: (
            "MOON FOREST",
            ("Moon trees block", "the way to a star."),
            (("TAKE THE TRAIL", 1, 0), ("ENTER THE CAVE", 2, -1)),
        ),
        1: (
            "OLD BRIDGE",
            ("A broken bridge", "hangs over mist."),
            (("CROSS QUIETLY", 3, 0), ("SEARCH ROCKS", 3, 0)),
        ),
        2: (
            "DARK CAVE",
            ("Cold wind hides", "a narrow passage."),
            (("LIGHT A TORCH", 3, 0), ("RUN THROUGH", 3, -1)),
        ),
        3: (
            "STAR SHRINE",
            ("The Star Stone", "waits on an altar."),
            (("TAKE STAR STONE", "clear", 0), ("REST A WHILE", 3, 0)),
        ),
    }

    def __init__(self):
        self.reset()

    @property
    def title(self):
        return self.SCENES[self.scene][0]

    @property
    def lines(self):
        return self.SCENES[self.scene][1]

    @property
    def choices(self):
        return self.SCENES[self.scene][2]

    def reset(self):
        self.scene = 0
        self.selection = 0
        self.hp = self.MAX_HP
        self.cleared = False
        self.over = False

    def move_selection(self, delta):
        self.selection = (self.selection + delta) % len(self.choices)

    def choose(self):
        if self.cleared or self.over:
            return None
        _label, destination, hp_change = self.choices[self.selection]
        self.hp = max(0, min(self.MAX_HP, self.hp + hp_change))
        if self.hp == 0:
            self.over = True
            return "over"
        if destination == "clear":
            self.cleared = True
            return "clear"
        self.scene = destination
        self.selection = 0
        if hp_change < 0:
            return "hurt"
        if hp_change > 0:
            return "heal"
        return "next"
