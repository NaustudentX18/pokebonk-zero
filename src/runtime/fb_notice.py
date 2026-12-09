#!/usr/bin/env python3
"""Stay on the Cardputer panel when cog is missing.

APPLaunch returns to the menu the instant this process exits. A missing
browser must be a screen, not a silent exit 1.
"""

import os
import signal
import struct
import time

WIDTH = 320
HEIGHT = 170
BPP = 2

# 5x7 glyphs, column-major, bit 0 = top row.
FONT = {
    " ": [0x00, 0x00, 0x00, 0x00, 0x00],
    "-": [0x08, 0x08, 0x08, 0x08, 0x08],
    ".": [0x00, 0x60, 0x60, 0x00, 0x00],
    "/": [0x20, 0x10, 0x08, 0x04, 0x02],
    ":": [0x00, 0x36, 0x36, 0x00, 0x00],
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E],
    "B": [0x7F, 0x49, 0x49, 0x49, 0x36],
    "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "D": [0x7F, 0x41, 0x41, 0x22, 0x1C],
    "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
    "G": [0x3E, 0x41, 0x49, 0x49, 0x3A],
    "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
    "I": [0x00, 0x41, 0x7F, 0x41, 0x00],
    "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
    "L": [0x7F, 0x40, 0x40, 0x40, 0x40],
    "N": [0x7F, 0x04, 0x08, 0x10, 0x7F],
    "O": [0x3E, 0x41, 0x41, 0x41, 0x3E],
    "P": [0x7F, 0x09, 0x09, 0x09, 0x06],
    "R": [0x7F, 0x09, 0x19, 0x29, 0x46],
    "S": [0x26, 0x49, 0x49, 0x49, 0x32],
    "T": [0x01, 0x01, 0x7F, 0x01, 0x01],
    "W": [0x7F, 0x20, 0x18, 0x20, 0x7F],
    "X": [0x63, 0x14, 0x08, 0x14, 0x63],
    "Z": [0x61, 0x51, 0x49, 0x45, 0x43],
    "a": [0x20, 0x54, 0x54, 0x54, 0x78],
    "b": [0x7F, 0x48, 0x44, 0x44, 0x38],
    "c": [0x38, 0x44, 0x44, 0x44, 0x28],
    "d": [0x38, 0x44, 0x44, 0x48, 0x7F],
    "e": [0x38, 0x54, 0x54, 0x54, 0x18],
    "g": [0x08, 0x54, 0x54, 0x54, 0x3C],
    "h": [0x7F, 0x08, 0x04, 0x04, 0x78],
    "i": [0x00, 0x44, 0x7D, 0x40, 0x00],
    "k": [0x7F, 0x10, 0x28, 0x44, 0x00],
    "l": [0x00, 0x41, 0x7F, 0x40, 0x00],
    "m": [0x7C, 0x04, 0x18, 0x04, 0x78],
    "n": [0x7C, 0x08, 0x04, 0x04, 0x78],
    "o": [0x38, 0x44, 0x44, 0x44, 0x38],
    "p": [0x7C, 0x14, 0x14, 0x14, 0x08],
    "r": [0x7C, 0x08, 0x04, 0x04, 0x08],
    "s": [0x48, 0x54, 0x54, 0x54, 0x24],
    "t": [0x04, 0x3F, 0x44, 0x40, 0x20],
    "u": [0x3C, 0x40, 0x40, 0x20, 0x7C],
    "w": [0x3C, 0x40, 0x30, 0x40, 0x3C],
    "x": [0x44, 0x28, 0x10, 0x28, 0x44],
    "z": [0x44, 0x64, 0x54, 0x4C, 0x44],
    "0": [0x3E, 0x51, 0x49, 0x45, 0x3E],
    "1": [0x00, 0x42, 0x7F, 0x40, 0x00],
    "2": [0x42, 0x61, 0x51, 0x49, 0x46],
    "3": [0x21, 0x41, 0x45, 0x4B, 0x31],
}


def rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def panel_node():
    override = os.environ.get("POKEBONK_FB")
    if override:
        return override
    try:
        lines = open("/proc/fb", encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        lines = []
    for line in lines:
        parts = line.split(None, 1)
        if len(parts) != 2 or not parts[0].isdigit():
            continue
        name = parts[1].lower()
        if "hdmi" in name:
            continue
        if any(token in name for token in ("mipi", "panel", "lcd", "st7789")):
            return f"/dev/fb{parts[0]}"
    return "/dev/fb0"


def draw_text(frame, stride, text, x, y, color, scale=2):
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for col, bits in enumerate(glyph):
            for row in range(7):
                if bits & (1 << row):
                    for sy in range(scale):
                        for sx in range(scale):
                            px = x + col * scale + sx
                            py = y + row * scale + sy
                            if 0 <= px < WIDTH and 0 <= py < HEIGHT:
                                off = py * stride + px * BPP
                                frame[off:off + 2] = color
        x += 6 * scale
    return x


def render(message):
    stride = WIDTH * BPP
    frame = bytearray(HEIGHT * stride)
    bg = struct.pack("<H", rgb565(12, 16, 32))
    fg = struct.pack("<H", rgb565(255, 214, 64))
    for i in range(0, len(frame), 2):
        frame[i:i + 2] = bg
    y = 16
    for line in message.splitlines():
        draw_text(frame, stride, line, 8, y, fg, scale=2)
        y += 20
    return frame


def write_frame(node, frame):
    flags = os.O_RDWR | os.O_CREAT
    fd = os.open(node, flags, 0o644)
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, frame)
    finally:
        os.close(fd)


def wait_for_exit(seconds):
    if seconds == 0:
        return
    deadline = None if seconds is None else time.monotonic() + seconds

    def stop(signum, frame):
        raise SystemExit(0)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    while deadline is None or time.monotonic() < deadline:
        time.sleep(0.2)


def main():
    raw = os.environ.get("POKEBONK_NOTICE_SECONDS")
    seconds = None if raw is None or raw == "" else float(raw)
    message = (
        "Pokebonk Zero\n"
        "cog is not installed\n"
        "https://pokebonk.com/\n"
        "Esc or Home exits"
    )
    frame = render(message)
    write_frame(panel_node(), frame)
    wait_for_exit(0 if seconds == 0 else seconds)


if __name__ == "__main__":
    main()
