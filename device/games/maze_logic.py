"""Small, CPython-compatible rules and generator for the maze campaign."""


GRID_WIDTH = 9
GRID_HEIGHT = 6
GRID_DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))
CAMPAIGN_SPECS = (
    (15, (3, 2)),
    (20, (6, 4)),
    (25, (10,)),
    (30, (14,)),
    (35, (16,)),
)

# These seeds were checked off-device for the design rules: one winding main
# path, long branches from its middle, and a leaf-only goal.  Selecting a seed
# is far cheaper on the ESP32 than searching hundreds of random mazes at play.
LEVEL_SEEDS = (
    (39, 73, 81, 120, 165, 196, 305, 331),
    (4, 10, 22, 27, 38, 138, 221, 270),
    (4, 6, 9, 14, 29, 46, 52, 55),
    (17, 18, 20, 21, 56, 58, 70, 72),
    (231, 534, 704, 929, 990, 1062, 1146, 1329),
)


class _Random:
    """Small deterministic generator that behaves the same on MicroPython."""

    def __init__(self, seed):
        self.state = seed & 0x7FFFFFFF

    def next(self):
        self.state = (1103515245 * self.state + 12345) & 0x7FFFFFFF
        return self.state


def _shuffled_directions(random):
    directions = list(GRID_DIRECTIONS)
    for index in range(3, 0, -1):
        other = random.next() % (index + 1)
        directions[index], directions[other] = directions[other], directions[index]
    return directions


def _path_from_start(edges, start, goal):
    parents = {start: None}
    pending = [start]
    for point in pending:
        if point == goal:
            break
        for neighbor in edges[point]:
            if neighbor not in parents:
                parents[neighbor] = point
                pending.append(neighbor)
    path = []
    while goal is not None:
        path.append(goal)
        goal = parents[goal]
    path.reverse()
    return path


def _generate_level(seed, target_distance, decoy_lengths):
    """Build a tree maze: every tempting branch has one dead end."""
    random = _Random(seed)
    start = (0, 0)
    visited = {start}
    stack = [start]
    edges = {start: set()}
    while stack:
        x, y = stack[-1]
        for dx, dy in _shuffled_directions(random):
            neighbor = (x + dx, y + dy)
            nx, ny = neighbor
            if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and neighbor not in visited:
                visited.add(neighbor)
                edges.setdefault(neighbor, set())
                edges[(x, y)].add(neighbor)
                edges[neighbor].add((x, y))
                stack.append(neighbor)
                break
        else:
            stack.pop()

    parents = {start: None}
    pending = [start]
    for point in pending:
        for neighbor in edges[point]:
            if neighbor not in parents:
                parents[neighbor] = point
                pending.append(neighbor)
    goal = start
    goal_error = GRID_WIDTH * GRID_HEIGHT
    for point in parents:
        if point != start and len(edges[point]) == 1:
            distance = 0
            cursor = point
            while parents[cursor] is not None:
                distance += 1
                cursor = parents[cursor]
            error = abs(distance - target_distance)
            if error < goal_error:
                goal = point
                goal_error = error

    route = _path_from_start(edges, start, goal)
    route_nodes = set(route)
    branches = []
    branch_seen = set()
    for point in route:
        for neighbor in edges[point]:
            if neighbor in route_nodes or neighbor in branch_seen:
                continue
            branch = []
            pending = [neighbor]
            branch_seen.add(neighbor)
            for branch_point in pending:
                branch.append(branch_point)
                for next_point in edges[branch_point]:
                    if next_point not in route_nodes and next_point not in branch_seen:
                        branch_seen.add(next_point)
                        pending.append(next_point)
            branches.append(branch)

    kept_nodes = set(route_nodes)
    branches.sort(key=len, reverse=True)
    for length, branch in zip(decoy_lengths, branches):
        kept_nodes.update(branch[:length])

    rows = [["#"] * (GRID_WIDTH * 2 + 1) for _ in range(GRID_HEIGHT * 2 + 1)]
    for x, y in kept_nodes:
        rows[y * 2 + 1][x * 2 + 1] = " "
    for (x, y), neighbors in edges.items():
        if (x, y) in kept_nodes:
            for nx, ny in neighbors:
                if (nx, ny) in kept_nodes:
                    rows[y + ny + 1][x + nx + 1] = " "
    rows[1][1] = "S"
    rows[goal[1] * 2 + 1][goal[0] * 2 + 1] = "G"
    return tuple("".join(row) for row in rows)


def generate_campaign(seed):
    """Return five different-looking, pre-validated difficulty levels."""
    random = _Random(seed)
    levels = []
    for index, spec in enumerate(CAMPAIGN_SPECS):
        choices = LEVEL_SEEDS[index]
        level_seed = choices[random.next() % len(choices)]
        levels.append(_generate_level(level_seed, spec[0], spec[1]))
    return tuple(levels)


LEVELS = tuple(
    _generate_level(seeds[0], spec[0], spec[1])
    for seeds, spec in zip(LEVEL_SEEDS, CAMPAIGN_SPECS)
)


class MazeGame:
    _session_seed = 0x13579B
    _last_generated_levels = None
    DIRECTIONS = {
        "up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0),
    }

    @classmethod
    def _next_session_seed(cls):
        cls._session_seed = (1103515245 * cls._session_seed + 12345) & 0x7FFFFFFF
        return cls._session_seed

    def __init__(self, levels=None, seed=None):
        if levels is None:
            campaign_seed = self._next_session_seed()
            if seed is not None:
                campaign_seed = (campaign_seed + seed) & 0x7FFFFFFF
            levels = generate_campaign(campaign_seed)
            while levels == self._last_generated_levels:
                levels = generate_campaign(self._next_session_seed())
            self.__class__._last_generated_levels = levels
        self.levels = levels
        self.level_index = 0
        self.lives = 3
        self.hint_available = True
        self._load_level()

    @property
    def level_number(self):
        return self.level_index + 1

    def _load_level(self):
        level = self.levels[self.level_index]
        self.width = len(level[0])
        self.height = len(level)
        self.walls = set()
        self.start = None
        self.goal = None
        for y, row in enumerate(level):
            if len(row) != self.width:
                raise ValueError("All level rows must have the same width")
            for x, tile in enumerate(row):
                point = (x, y)
                if tile == "#":
                    self.walls.add(point)
                elif tile == "S":
                    self.start = point
                elif tile == "G":
                    self.goal = point
        if self.start is None or self.goal is None:
            raise ValueError("Each level needs a start and goal")
        self.main_route = self._find_main_route()
        self.main_path = set(self.main_route)
        self.route_positions = {point: index for index, point in enumerate(self.main_route)}
        self.wrong_path = {
            (x, y) for y in range(self.height) for x in range(self.width)
            if (x, y) not in self.walls and (x, y) not in self.main_path
        }
        self.player = self.start
        self.cleared = False
        self.game_over = False

    def _find_main_route(self):
        parents = {self.start: None}
        pending = [self.start]
        for point in pending:
            if point == self.goal:
                break
            x, y = point
            for dx, dy in self.DIRECTIONS.values():
                neighbor = (x + dx, y + dy)
                if neighbor not in self.walls and neighbor not in parents:
                    parents[neighbor] = point
                    pending.append(neighbor)
        if self.goal not in parents:
            raise ValueError("Goal must be reachable from start")
        path = []
        point = self.goal
        while point is not None:
            path.append(point)
            point = parents[point]
        path.reverse()
        return path

    def use_hint(self):
        if not self.hint_available or self.cleared or self.game_over:
            return None
        exits = sum(
            (self.player[0] + dx, self.player[1] + dy) not in self.walls
            for dx, dy in self.DIRECTIONS.values()
        )
        if exits < 3 and not (self.player == self.start and exits >= 2):
            return None
        position = self.route_positions.get(self.player)
        if position is None or position + 1 == len(self.main_route):
            return None
        next_point = self.main_route[position + 1]
        delta = next_point[0] - self.player[0], next_point[1] - self.player[1]
        for name, direction in self.DIRECTIONS.items():
            if direction == delta:
                self.hint_available = False
                return name
        return None

    def _lose_life(self):
        self.lives -= 1
        self.player = self.start
        if self.lives == 0:
            self.game_over = True
            return "game_over"
        return "lost_life"

    def move(self, direction):
        if self.cleared or self.game_over:
            return "finished"
        dx, dy = self.DIRECTIONS[direction]
        target = self.player[0] + dx, self.player[1] + dy
        if target in self.walls:
            return "wall"
        self.player = target
        if self.player == self.goal:
            self.cleared = True
            return "clear"
        if self.player in self.wrong_path:
            return self._lose_life()
        return "move"

    def next_level(self):
        if not self.cleared:
            return None
        if self.level_index + 1 == len(self.levels):
            return "complete"
        self.level_index += 1
        self.lives = 3
        self._load_level()
        return "next"
