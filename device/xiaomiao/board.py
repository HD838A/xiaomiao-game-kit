import time
from machine import Pin, PWM, SPI

from xiaomiao.drivers.st7735 import ST7735
from xiaomiao.input import Input


class Board:
    WIDTH = 160
    HEIGHT = 128

    BLACK = 0x0000
    WHITE = 0xFFFF
    RED = 0xF800
    GREEN = 0x07E0
    BLUE = 0x001F
    YELLOW = 0xFFE0
    CYAN = 0x07FF
    MAGENTA = 0xF81F

    def __init__(self):
        spi = SPI(
            2,
            baudrate=20_000_000,
            polarity=0,
            phase=0,
            sck=Pin(18),
            mosi=Pin(23),
        )
        self.display = ST7735(spi=spi, cs=5, dc=4)

        pins = {
            "up": Pin(2, Pin.IN, Pin.PULL_UP),
            "down": Pin(13, Pin.IN, Pin.PULL_UP),
            "left": Pin(27, Pin.IN, Pin.PULL_UP),
            "right": Pin(35, Pin.IN),
            "a": Pin(34, Pin.IN),
            "b": Pin(12, Pin.IN, Pin.PULL_UP),
        }
        self.input = Input(pins)
        self._buzzer = PWM(Pin(14))
        self.silence()

    def update(self):
        self.input.update()

    def tone(self, frequency=880, duration_ms=35, volume=7000):
        self._buzzer.freq(frequency)
        if hasattr(self._buzzer, "duty_u16"):
            self._buzzer.duty_u16(volume)
        else:
            self._buzzer.duty(max(1, min(1023, volume >> 6)))
        time.sleep_ms(duration_ms)
        self.silence()

    def silence(self):
        if hasattr(self._buzzer, "duty_u16"):
            self._buzzer.duty_u16(0)
        else:
            self._buzzer.duty(0)

    @staticmethod
    def sleep_ms(duration_ms):
        time.sleep_ms(duration_ms)

    @staticmethod
    def ticks_ms():
        return time.ticks_ms()

    @staticmethod
    def ticks_diff(a, b):
        return time.ticks_diff(a, b)
