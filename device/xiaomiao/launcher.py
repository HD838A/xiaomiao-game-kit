import gc
import sys

from games.catalog import GAMES


class Launcher:
    def __init__(self, board):
        self.board = board
        self.selected = 0

    def _draw(self):
        display = self.board.display
        display.fill(self.board.BLACK)
        display.fill_rect(0, 0, self.board.WIDTH, 18, self.board.BLUE)
        display.text("XIAOMIAO GAMES", 22, 5, self.board.WHITE)

        for index, game in enumerate(GAMES):
            y = 28 + index * 18
            selected = index == self.selected
            if selected:
                display.fill_rect(8, y - 3, 144, 15, self.board.YELLOW)
            color = self.board.BLACK if selected else self.board.WHITE
            prefix = ">" if selected else " "
            display.text(prefix + " " + game[0], 14, y, color)

        display.text("A:PLAY", 8, 116, self.board.CYAN)
        display.text("UP/DOWN", 88, 116, self.board.CYAN)
        display.show()

    def _launch(self):
        module_name = GAMES[self.selected][1]
        module = __import__(module_name, None, None, ("run",))
        module.run(self.board)

        if module_name in sys.modules:
            del sys.modules[module_name]
        del module
        gc.collect()

    def run(self):
        self._draw()
        while True:
            self.board.update()

            if self.board.input.was_pressed("up"):
                self.selected = (self.selected - 1) % len(GAMES)
                self.board.tone(700, 18)
                self._draw()
            elif self.board.input.was_pressed("down"):
                self.selected = (self.selected + 1) % len(GAMES)
                self.board.tone(820, 18)
                self._draw()
            elif self.board.input.was_pressed("a"):
                self.board.tone(1050, 35)
                self._launch()
                self._draw()

            self.board.sleep_ms(8)
