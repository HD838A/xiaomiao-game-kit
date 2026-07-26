"""Minimal ST7735S framebuffer driver for the XiaoMiao handheld."""

import framebuf
import time
from machine import Pin
from struct import pack


class ST7735(framebuf.FrameBuffer):
    WIDTH = 160
    HEIGHT = 128

    def __init__(self, spi, cs, dc):
        self.spi = spi
        self.cs = Pin(cs, Pin.OUT, value=1)
        self.dc = Pin(dc, Pin.OUT, value=1)
        self.reset = Pin(19, Pin.OUT, value=1)
        self.width = self.WIDTH
        self.height = self.HEIGHT
        self.buffer = bytearray(self.width * self.height * 2)
        super().__init__(
            self.buffer,
            self.width,
            self.height,
            framebuf.RGB565,
        )
        self._init_panel()
        self.fill(0)
        self.show()

    def _write(self, command, data=None):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytes((command,)))
        if data is not None:
            self.dc(1)
            self.spi.write(data)
        self.cs(1)

    def _init_panel(self):
        self.cs(0)
        self.reset(1)
        time.sleep_ms(50)
        self.reset(0)
        time.sleep_ms(50)
        self.reset(1)
        time.sleep_ms(150)
        self.cs(1)

        self._write(0x01)
        time.sleep_ms(150)
        self._write(0x11)
        time.sleep_ms(120)

        self._write(0xB1, b"\x01\x2c\x2d")
        self._write(0xB2, b"\x01\x2c\x2d")
        self._write(0xB3, b"\x01\x2c\x2d\x01\x2c\x2d")
        self._write(0xB4, b"\x07")
        self._write(0xC0, b"\xa2\x02\x84")
        self._write(0xC1, b"\xc5")
        self._write(0xC2, b"\x0a\x00")
        self._write(0xC3, b"\x8a\x2a")
        self._write(0xC4, b"\x8a\xee")
        self._write(0xC5, b"\x0e")
        self._write(0x3A, b"\x05")

        # Landscape orientation: MX | MV, RGB order.
        self._write(0x36, b"\x60")
        self._write(0x20)
        self._write(0x13)
        time.sleep_ms(10)
        self._write(0x29)
        time.sleep_ms(100)

    def _window(self, x0, y0, x1, y1):
        self._write(0x2A, pack(">HH", x0, x1))
        self._write(0x2B, pack(">HH", y0, y1))
        self._write(0x2C)

    def show(self):
        self._window(0, 0, self.width - 1, self.height - 1)
        self.cs(0)
        self.dc(1)
        self.spi.write(self.buffer)
        self.cs(1)
