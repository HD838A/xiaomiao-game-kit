class SudokuGame:
    """适合小屏幕的固定 9×9 数独题目。"""

    SOLUTION = (
        (5, 3, 4, 6, 7, 8, 9, 1, 2),
        (6, 7, 2, 1, 9, 5, 3, 4, 8),
        (1, 9, 8, 3, 4, 2, 5, 6, 7),
        (8, 5, 9, 7, 6, 1, 4, 2, 3),
        (4, 2, 6, 8, 5, 3, 7, 9, 1),
        (7, 1, 3, 9, 2, 4, 8, 5, 6),
        (9, 6, 1, 5, 3, 7, 2, 8, 4),
        (2, 8, 7, 4, 1, 9, 6, 3, 5),
        (3, 4, 5, 2, 8, 6, 1, 7, 9),
    )
    BLANKS = (
        (0, 2), (0, 5), (0, 8),
        (1, 1), (1, 4), (1, 7),
        (2, 0), (2, 3), (2, 6),
        (3, 2), (3, 5), (3, 8),
        (4, 1), (4, 4), (4, 7),
        (5, 0), (5, 3), (5, 6),
        (6, 2), (6, 5), (6, 8),
        (7, 1), (7, 4), (7, 7),
        (8, 0), (8, 3), (8, 6),
    )

    def __init__(self):
        self.reset()

    def reset(self):
        self.grid = [list(row) for row in self.SOLUTION]
        for row, column in self.BLANKS:
            self.grid[row][column] = 0
        self.row = 0
        self.column = 2
        self.completed = False

    def is_given(self, row=None, column=None):
        if row is None:
            row = self.row
        if column is None:
            column = self.column
        return (row, column) not in self.BLANKS

    def move(self, row_delta, column_delta):
        self.row = (self.row + row_delta) % 9
        self.column = (self.column + column_delta) % 9

    def is_valid_at(self, row, column):
        value = self.grid[row][column]
        if value == 0:
            return True
        for index in range(9):
            if index != column and self.grid[row][index] == value:
                return False
            if index != row and self.grid[index][column] == value:
                return False
        top = row // 3 * 3
        left = column // 3 * 3
        for check_row in range(top, top + 3):
            for check_column in range(left, left + 3):
                if (check_row, check_column) != (row, column):
                    if self.grid[check_row][check_column] == value:
                        return False
        return True

    def is_valid(self):
        for row in range(9):
            for column in range(9):
                if not self.is_valid_at(row, column):
                    return False
        return True

    def cycle_current(self):
        """当前空格循环 0→1…9→0，并返回填写结果。"""
        if self.completed or self.is_given():
            return "given"
        self.grid[self.row][self.column] = (self.grid[self.row][self.column] + 1) % 10
        if self.grid[self.row][self.column] == 0:
            return "clear"
        if self.is_complete():
            self.completed = True
            return "complete"
        if self.is_valid_at(self.row, self.column):
            return "correct"
        return "wrong"

    def is_complete(self):
        return all(
            self.grid[row][column] == self.SOLUTION[row][column]
            for row in range(9)
            for column in range(9)
        )
