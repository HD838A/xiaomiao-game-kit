try:
    import time
except ImportError:
    time = None


class Input:
    def __init__(self, pins, debounce_ms=30):
        self._pins = pins
        self._debounce_ms = debounce_ms
        self._stable = {}
        self._raw = {}
        self._changed_at = {}
        self._pressed_edges = set()
        self._released_edges = set()

        now = self._ticks_ms()
        for name, pin in pins.items():
            value = pin.value() == 0
            self._stable[name] = value
            self._raw[name] = value
            self._changed_at[name] = now

    @staticmethod
    def _ticks_ms():
        if hasattr(time, "ticks_ms"):
            return time.ticks_ms()
        return int(time.time() * 1000)

    @staticmethod
    def _ticks_diff(a, b):
        if hasattr(time, "ticks_diff"):
            return time.ticks_diff(a, b)
        return a - b

    def update(self):
        now = self._ticks_ms()
        self._pressed_edges.clear()
        self._released_edges.clear()

        for name, pin in self._pins.items():
            raw = pin.value() == 0
            if raw != self._raw[name]:
                self._raw[name] = raw
                self._changed_at[name] = now
                continue

            if raw != self._stable[name]:
                elapsed = self._ticks_diff(now, self._changed_at[name])
                if elapsed >= self._debounce_ms:
                    self._stable[name] = raw
                    if raw:
                        self._pressed_edges.add(name)
                    else:
                        self._released_edges.add(name)

    def is_down(self, name):
        return self._stable.get(name, False)

    def was_pressed(self, name):
        return name in self._pressed_edges

    def was_released(self, name):
        return name in self._released_edges
