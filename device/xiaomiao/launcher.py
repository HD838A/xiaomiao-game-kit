import gc
import sys

from games.catalog import GAMES


class Launcher:
    PAGE_SIZE = 5
    PAGE_COUNT = 10

    def __init__(self, board):
        self.board = board
        self.page = 0
        self.selected = 0

    def _page_count(self):
        return self.PAGE_COUNT

    def _page_bounds(self, page=None):
        if page is None:
            page = self.page
        start = page * self.PAGE_SIZE
        end = min(start + self.PAGE_SIZE, len(GAMES))
        return start, max(start, end)

    def _move_selection(self, delta):
        start, end = self._page_bounds()
        if start == end:
            return
        if not start <= self.selected < end:
            self.selected = start
            return
        self.selected = start + (self.selected - start + delta) % (end - start)

    def _change_page(self, delta):
        target_page = (self.page + delta) % self._page_count()
        offset = self.selected % self.PAGE_SIZE
        start, end = self._page_bounds(target_page)
        self.page = target_page
        if start < end:
            self.selected = min(start + offset, end - 1)

    def _return_to_first_page(self):
        self.page = 0
        self.selected = 0

    @staticmethod
    def _label(index):
        title = GAMES[index][0]
        return title if index == 0 else "%d %s" % (index, title)

    def _draw(self):
        display = self.board.display
        display.fill(self.board.BLACK)
        display.fill_rect(0, 0, self.board.WIDTH, 18, self.board.BLUE)
        display.text("XIAOMIAO GAMES", 2, 5, self.board.WHITE)
        display.text("P%d/%d" % (self.page + 1, self._page_count()), 120, 5, self.board.WHITE)

        start, end = self._page_bounds()
        for index in range(start, end):
            y = 28 + (index - start) * 16
            selected = index == self.selected
            if selected:
                display.fill_rect(8, y - 3, 144, 15, self.board.YELLOW)
            color = self.board.BLACK if selected else self.board.WHITE
            prefix = ">" if selected else " "
            display.text(prefix + " " + self._label(index), 14, y, color)

        if start == end:
            display.text("NO GAMES", 48, 61, self.board.WHITE)
            display.text("L/R:PAGE", 44, 116, self.board.CYAN)
        else:
            display.text("A:PLAY L/R:PAGE", 12, 116, self.board.CYAN)
        display.show()

    def _launch(self):
        start, end = self._page_bounds()
        if not start <= self.selected < end:
            return False
        module_name = GAMES[self.selected][1]
        module = __import__(module_name, None, None, ("run",))
        result = module.run(self.board)

        if module_name in sys.modules:
            del sys.modules[module_name]
        del module
        gc.collect()
        if result == "home":
            self._return_to_first_page()
        return True

    def run(self):
        self._draw()
        while True:
            self.board.update()

            if self.board.input.was_pressed("up"):
                self._move_selection(-1)
                self.board.tone(700, 18)
                self._draw()
            elif self.board.input.was_pressed("down"):
                self._move_selection(1)
                self.board.tone(820, 18)
                self._draw()
            elif self.board.input.was_pressed("left"):
                self._change_page(-1)
                self.board.tone(620, 18)
                self._draw()
            elif self.board.input.was_pressed("right"):
                self._change_page(1)
                self.board.tone(900, 18)
                self._draw()
            elif self.board.input.was_pressed("a"):
                start, end = self._page_bounds()
                if start <= self.selected < end:
                    self.board.tone(1050, 35)
                    self._launch()
                else:
                    self.board.tone(180, 18)
                self._draw()

            self.board.sleep_ms(8)
