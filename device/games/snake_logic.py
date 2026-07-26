class SnakeGame:
    WIDTH = 20
    HEIGHT = 14

    DIRECTIONS = {
        "up": (0, -1),
        "down": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.reset()

    def reset(self):
        self.snake = [(10, 7), (9, 7), (8, 7)]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.score = 0
        self.alive = True
        self.food = None
        self._place_food()

    def _random(self, limit):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed % limit

    def _place_food(self):
        free = []
        occupied = set(self.snake)
        for y in range(self.HEIGHT):
            for x in range(self.WIDTH):
                if (x, y) not in occupied:
                    free.append((x, y))
        self.food = free[self._random(len(free))] if free else None

    def turn(self, name):
        candidate = self.DIRECTIONS[name]
        if candidate[0] == -self.direction[0] and candidate[1] == -self.direction[1]:
            return
        self.pending_direction = candidate

    def step(self):
        if not self.alive:
            return "dead"

        self.direction = self.pending_direction
        head_x, head_y = self.snake[0]
        next_head = (
            head_x + self.direction[0],
            head_y + self.direction[1],
        )

        if not (0 <= next_head[0] < self.WIDTH and 0 <= next_head[1] < self.HEIGHT):
            self.alive = False
            return "dead"

        growing = next_head == self.food
        body_to_check = self.snake if growing else self.snake[:-1]
        if next_head in body_to_check:
            self.alive = False
            return "dead"

        self.snake.insert(0, next_head)
        if growing:
            self.score += 1
            self._place_food()
            return "food"

        self.snake.pop()
        return "move"
