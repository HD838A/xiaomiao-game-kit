GRID_WIDTH = 9
GRID_HEIGHT = 6
GRID_DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))


class _Random:
    """A small deterministic generator, identical on CPython and MicroPython."""

    def __init__(self, seed):
        self.state = seed

    def next(self):
        self.state = (1103515245 * self.state + 12345) & 0x7FFFFFFF
        return self.state


def _shuffled_directions(random):
    directions = list(GRID_DIRECTIONS)
    for index in range(len(directions) - 1, 0, -1):
        other = random.next() % (index + 1)
        directions[index], directions[other] = directions[other], directions[index]
    return directions


def _path_from_start(edges, start, goal=None):
    parents = {start: None}
    pending = [start]
    for point in pending:
        if point == goal:
            break
        for neighbor in edges[point]:
            if neighbor not in parents:
                parents[neighbor] = point
                pending.append(neighbor)

    if goal is None:
        return parents
    path = []
    point = goal
    while point is not None:
        path.append(point)
        point = parents[point]
    path.reverse()
    return path


def _distance_from_start(parents, point):
    distance = 0
    while parents[point] is not None:
        distance += 1
        point = parents[point]
    return distance


def _generate_level(seed, target_distance, decoy_lengths):
    """Build a winding, single-solution maze with tempting side branches."""
    random = _Random(seed)
    start = (0, 0)
    visited = {start}
    stack = [start]
    edges = {start: set()}

    # A depth-first maze is a tree: it has one route to every square, but its
    # unused branches can still extend for several turns before ending.
    while stack:
        x, y = stack[-1]
        for dx, dy in _shuffled_directions(random):
            neighbor = (x + dx, y + dy)
            nx, ny = neighbor
            if (
                0 <= nx < GRID_WIDTH
                and 0 <= ny < GRID_HEIGHT
                and neighbor not in visited
            ):
                visited.add(neighbor)
                edges.setdefault(neighbor, set())
                edges[(x, y)].add(neighbor)
                edges[neighbor].add((x, y))
                stack.append(neighbor)
                break
        else:
            stack.pop()

    parents = _path_from_start(edges, start)
    goal = None
    goal_error = None
    for point in parents:
        if point == start or len(edges[point]) != 1:
            continue
        distance = _distance_from_start(parents, point)
        error = abs(distance - target_distance)
        if goal is None or error < goal_error:
            goal = point
            goal_error = error

    main_nodes = set(_path_from_start(edges, start, goal))
    branches = []
    visited = set()
    for route_point in _path_from_start(edges, start, goal):
        for neighbor in edges[route_point]:
            if neighbor in main_nodes or neighbor in visited:
                continue
            branch = []
            pending = [neighbor]
            visited.add(neighbor)
            for point in pending:
                branch.append(point)
                for next_point in edges[point]:
                    if next_point not in main_nodes and next_point not in visited:
                        visited.add(next_point)
                        pending.append(next_point)
            branches.append(branch)

    kept_nodes = set(main_nodes)
    branches.sort(key=len, reverse=True)
    for length, branch in zip(decoy_lengths, branches):
        kept_nodes.update(branch[:length])

    rows = [["#"] * (GRID_WIDTH * 2 + 1) for _ in range(GRID_HEIGHT * 2 + 1)]
    for x, y in kept_nodes:
        rows[y * 2 + 1][x * 2 + 1] = " "
    for (x, y), neighbors in edges.items():
        if (x, y) not in kept_nodes:
            continue
        for nx, ny in neighbors:
            if (nx, ny) in kept_nodes:
                rows[y + ny + 1][x + nx + 1] = " "

    rows[start[1] * 2 + 1][start[0] * 2 + 1] = "S"
    rows[goal[1] * 2 + 1][goal[0] * 2 + 1] = "G"
    return tuple("".join(row) for row in rows)


# Main-route distance and decoy lengths increase strictly from level 1 to 5.
LEVELS = (
    _generate_level(39, 15, (3, 2)),
    _generate_level(4, 20, (6, 4)),
    _generate_level(761, 25, (10,)),
    _generate_level(20, 30, (14,)),
    _generate_level(231, 35, (16,)),
)


class MazeGame:
    DIRECTIONS = {
        "up": (0, -1),
        "down": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }

    def __init__(self, levels=LEVELS):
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
        self.route_positions = {
            point: index for index, point in enumerate(self.main_route)
        }
        self.wrong_path = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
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
        """Return the next main-route direction; one hint covers all five levels."""
        if not self.hint_available or self.cleared or self.game_over:
            return None
        exits = 0
        for dx, dy in self.DIRECTIONS.values():
            if (self.player[0] + dx, self.player[1] + dy) not in self.walls:
                exits += 1
        if exits < 3 and not (self.player == self.start and exits >= 2):
            return None
        position = self.route_positions.get(self.player)
        if position is None or position + 1 == len(self.main_route):
            return None

        next_point = self.main_route[position + 1]
        dx = next_point[0] - self.player[0]
        dy = next_point[1] - self.player[1]
        for name, delta in self.DIRECTIONS.items():
            if delta == (dx, dy):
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
        target = (self.player[0] + dx, self.player[1] + dy)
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
