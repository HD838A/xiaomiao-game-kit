"""纯 Python 的极简方块世界逻辑。"""


class BlockWorldGame:
    WIDTH = 20
    HEIGHT = 12

    AIR = 0
    GRASS = 1
    DIRT = 2
    STONE = 3
    ORE = 4

    SOLID_BLOCKS = (GRASS, DIRT, STONE, ORE)
    BLOCK_NAMES = {
        GRASS: "GRASS",
        DIRT: "DIRT",
        STONE: "STONE",
        ORE: "ORE",
    }
    DIRECTIONS = {
        "up": (0, -1),
        "down": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }

    def __init__(self):
        self.reset()

    def reset(self):
        self.world = self._make_world()
        # 开局站在泥土块左边，按 A 就能马上体验“挖掘→再放置”。
        self.player_x = 3
        self.player_y = 4
        self.facing = "right"
        self.inventory = {
            self.GRASS: 0,
            self.DIRT: 0,
            self.STONE: 0,
            self.ORE: 0,
        }
        self.mined = 0
        self.placed = 0

    @classmethod
    def _make_world(cls):
        world = [[cls.AIR for _ in range(cls.WIDTH)] for _ in range(cls.HEIGHT)]
        for x in range(cls.WIDTH):
            world[0][x] = cls.STONE
            world[cls.HEIGHT - 1][x] = cls.STONE
        for y in range(cls.HEIGHT):
            world[y][0] = cls.STONE
            world[y][cls.WIDTH - 1] = cls.STONE

        # 固定的小地图让规则测试和掌机体验都可重复。
        for x, y in (
            (5, 2), (8, 2), (12, 2), (16, 2),
            (4, 4), (7, 4), (10, 4), (14, 4), (17, 4),
            (3, 7), (6, 7), (9, 7), (13, 7), (16, 7),
            (5, 9), (8, 9), (12, 9), (15, 9),
        ):
            world[y][x] = cls.DIRT
        for x, y in ((8, 3), (11, 5), (14, 6), (4, 8), (17, 9)):
            world[y][x] = cls.STONE
        for x, y in ((12, 3), (6, 5), (15, 8)):
            world[y][x] = cls.ORE
        world[3][2] = cls.GRASS
        return world

    def block_at(self, x, y):
        if not 0 <= x < self.WIDTH or not 0 <= y < self.HEIGHT:
            return self.STONE
        return self.world[y][x]

    def move(self, direction):
        if direction not in self.DIRECTIONS:
            return False
        self.facing = direction
        dx, dy = self.DIRECTIONS[direction]
        target_x = self.player_x + dx
        target_y = self.player_y + dy
        if self.block_at(target_x, target_y) != self.AIR:
            return False
        self.player_x = target_x
        self.player_y = target_y
        return True

    def target(self):
        dx, dy = self.DIRECTIONS[self.facing]
        return self.player_x + dx, self.player_y + dy

    def action(self):
        """挖掉面前方块，或把一块泥土放到面前空格；没有通关状态。"""
        target_x, target_y = self.target()
        current = self.block_at(target_x, target_y)
        inside_world = 0 < target_x < self.WIDTH - 1 and 0 < target_y < self.HEIGHT - 1
        if current in self.SOLID_BLOCKS and inside_world:
            self.world[target_y][target_x] = self.AIR
            self.inventory[current] = self.inventory.get(current, 0) + 1
            self.mined += 1
            return "mine"
        if current == self.AIR and self.inventory.get(self.DIRT, 0) > 0:
            self.world[target_y][target_x] = self.DIRT
            self.inventory[self.DIRT] -= 1
            self.placed += 1
            return "place"
        return "blocked"
