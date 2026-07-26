LEVELS = (
    (
        "##################",
        "#           #    #",
        "#        $@      #",
        "#    .        #  #",
        "#                #",
        "#                #",
        "#         # #    #",
        "#        # #     #",
        "#  #             #",
        "#   #       #    #",
        "##################",
    ),
    (
        "##################",
        "##            #  #",
        "#  #    #       ##",
        "# .              #",
        "#                #",
        "#   $       .    #",
        "#   @    #     # #",
        "# #         $ #  #",
        "#                #",
        "#     #          #",
        "##################",
    ),
    (
        "##################",
        "#           #  # #",
        "#  #         #   #",
        "#                #",
        "#   #   #      # #",
        "#  $         #   #",
        "#  $@ .          #",
        "# .   #  #       #",
        "#             #  #",
        "#            #   #",
        "##################",
    ),
    (
        "##################",
        "#          #     #",
        "#        .@$     #",
        "#       $        #",
        "#      #     . # #",
        "#           #    #",
        "#              # #",
        "#    # *         #",
        "#    #           #",
        "#                #",
        "##################",
    ),
    (
        "##################",
        "##               #",
        "# #  $       ##  #",
        "#   .#      #  # #",
        "# @      #       #",
        "# $      #       #",
        "#   #         #  #",
        "#                #",
        "#   .*  #        #",
        "#     #    #     #",
        "##################",
    ),
    (
        "##################",
        "# #      # #     #",
        "#    #$#         #",
        "## #  .        # #",
        "# ## # ###     # #",
        "#   ## #   #   # #",
        "#   .    # .    ##",
        "#     $@     #   #",
        "# #   # #$#      #",
        "#    #     #     #",
        "##################",
    ),
    (
        "##################",
        "#  #    #        #",
        "# .              #",
        "# * ##         # #",
        "#  $          $  #",
        "#           #  . #",
        "#  #  #       #  #",
        "#     # $@  #    #",
        "#    #  .      # #",
        "#    #           #",
        "##################",
    ),
    (
        "##################",
        "#        #   #   #",
        "#  $ .#    #     #",
        "#            #   #",
        "# #        #  $ ##",
        "#    #   ###   . #",
        "#    .  #      .##",
        "#                #",
        "# # $  #    @$   #",
        "#                #",
        "##################",
    ),
    (
        "##################",
        "#             #  #",
        "##       #       #",
        "#     .  #       #",
        "#  #$    @$.     #",
        "#                #",
        "#   $ .    # #   #",
        "#     #        . #",
        "#             $  #",
        "#           #    #",
        "##################",
    ),
    (
        "##################",
        "#                #",
        "#    .       # $ #",
        "#    #  #      . #",
        "#     $       .$ #",
        "###      #       #",
        "#         # @  # #",
        "#          .$    #",
        "#     $ .        #",
        "#              # #",
        "##################",
    ),
)


class SokobanGame:
    DIRECTIONS = {
        "up": (0, -1),
        "down": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }

    def __init__(self, levels=LEVELS):
        self.levels = levels
        self.level_index = 0
        self._load_level()

    @property
    def level_number(self):
        return self.level_index + 1

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def _load_level(self):
        level = self.levels[self.level_index]
        self.width = len(level[0])
        self.height = len(level)
        self.walls = set()
        self.targets = set()
        self.boxes = set()
        self.player = None
        self.moves = 0

        for y, row in enumerate(level):
            if len(row) != self.width:
                raise ValueError("All level rows must have the same width")
            for x, tile in enumerate(row):
                point = (x, y)
                if tile == "#":
                    self.walls.add(point)
                elif tile == ".":
                    self.targets.add(point)
                elif tile == "$":
                    self.boxes.add(point)
                elif tile == "*":
                    self.boxes.add(point)
                    self.targets.add(point)
                elif tile == "@":
                    self.player = point
                elif tile == "+":
                    self.player = point
                    self.targets.add(point)

        if self.player is None or len(self.targets) != len(self.boxes):
            raise ValueError("Each level needs one player and matching boxes and targets")
        self.completed = self.boxes == self.targets

    def reset(self):
        self._load_level()

    def serialize_progress(self):
        boxes = ";".join(
            "%d,%d" % (x, y) for x, y in sorted(self.boxes)
        )
        return "%d|%d|%d,%d|%s" % (
            self.level_index,
            self.moves,
            self.player[0],
            self.player[1],
            boxes,
        )

    def restore_progress(self, data):
        try:
            level, moves, player, boxes = data.strip().split("|")
            level_index = int(level)
            saved_moves = int(moves)
            if not 0 <= level_index < len(self.levels):
                return False
            player_x, player_y = (int(value) for value in player.split(","))
            saved_boxes = set()
            for box in boxes.split(";"):
                x, y = (int(value) for value in box.split(","))
                saved_boxes.add((x, y))
            if not saved_boxes:
                return False
        except (ValueError, IndexError):
            return False

        self.level_index = level_index
        self._load_level()
        player_point = (player_x, player_y)
        valid_points = all(
            self.in_bounds(x, y) and (x, y) not in self.walls
            for x, y in saved_boxes
        )
        if (
            not self.in_bounds(player_x, player_y)
            or player_point in self.walls
            or player_point in saved_boxes
            or len(saved_boxes) != len(self.targets)
            or not valid_points
        ):
            self._load_level()
            return False

        self.player = player_point
        self.boxes = saved_boxes
        self.moves = max(0, saved_moves)
        self.completed = self.boxes == self.targets
        return True

    def move(self, direction):
        if self.completed:
            return "complete"

        dx, dy = self.DIRECTIONS[direction]
        next_player = (self.player[0] + dx, self.player[1] + dy)
        if next_player in self.walls:
            return "blocked"

        if next_player in self.boxes:
            next_box = (next_player[0] + dx, next_player[1] + dy)
            if next_box in self.walls or next_box in self.boxes:
                return "blocked"
            self.boxes.remove(next_player)
            self.boxes.add(next_box)
            event = "push"
        else:
            event = "move"

        self.player = next_player
        self.moves += 1
        self.completed = self.boxes == self.targets
        return "complete" if self.completed else event

    def next_level(self):
        if not self.completed:
            return None
        if self.level_index + 1 == len(self.levels):
            self.level_index = 0
            result = "restart"
        else:
            self.level_index += 1
            result = "next"
        self._load_level()
        return result
