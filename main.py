import binascii
import os
import struct
import zlib

W = 1024
H = 1024

NAVY = (7, 20, 38)
PANEL = (13, 34, 56)
PANEL_EDGE = (38, 74, 110)
INK = (242, 246, 250)
MUTED = (178, 196, 214)
RED = (231, 76, 60)
GOLD = (245, 183, 49)
TEAL = (45, 196, 182)
BLUE = (84, 160, 255)
GREEN = (98, 205, 120)
VIOLET = (168, 132, 255)
ORANGE = (255, 145, 77)

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".#...", "#...."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}


class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def set_px(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, thick=2):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=3):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - thick // 2, y - thick // 2, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill and d <= r * r:
                    self.set_px(xx, yy, color)
                if not fill and r * r - 2 * r <= d <= r * r:
                    self.set_px(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        min_x = min(x0, x1, x2)
        max_x = max(x0, x1, x2)
        min_y = min(y0, y1, y2)
        max_y = max(y0, y1, y2)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set_px(xx, yy, color)

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def text(self, x, y, text, scale, color):
        cursor = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(cursor + gx * scale, y + gy * scale, scale, scale, color)
            cursor += 6 * scale
        return cursor - scale

    def text_center(self, cx, y, text, scale, color):
        x = cx - self.text_width(text, scale) // 2
        return self.text(x, y, text, scale, color)


def draw_icon(c, kind, x, y, color):
    if kind == "ballot":
        c.rect(x, y + 22, 64, 38, color, 4)
        c.fill_rect(x + 24, y + 32, 16, 5, color)
        c.rect(x + 22, y + 2, 20, 24, color, 3)
    elif kind == "drone":
        c.line(x + 8, y + 8, x + 56, y + 56, color, 5)
        c.line(x + 56, y + 8, x + 8, y + 56, color, 5)
        c.circle(x + 32, y + 32, 9, color, True)
        for cx, cy in ((8, 8), (56, 8), (8, 56), (56, 56)):
            c.circle(x + cx, y + cy, 7, color, False)
    elif kind == "shield":
        c.line(x + 6, y + 58, x + 44, y + 20, color, 5)
        c.line(x + 44, y + 20, x + 58, y + 8, color, 5)
        c.circle(x + 50, y + 16, 9, color, False)
        c.line(x + 50, y + 2, x + 50, y + 30, color, 3)
        c.line(x + 36, y + 16, x + 64, y + 16, color, 3)
    elif kind == "book":
        c.rect(x + 8, y + 10, 48, 48, color, 4)
        c.line(x + 32, y + 10, x + 32, y + 58, color, 4)
        c.line(x + 16, y + 24, x + 26, y + 24, color, 3)
        c.line(x + 38, y + 24, x + 48, y + 24, color, 3)
        c.line(x + 16, y + 36, x + 26, y + 36, color, 3)
        c.line(x + 38, y + 36, x + 48, y + 36, color, 3)
    elif kind == "flag":
        c.line(x + 10, y + 4, x + 10, y + 62, color, 5)
        c.fill_rect(x + 10, y + 6, 46, 24, color)
        c.circle(x + 33, y + 18, 6, NAVY, True)
    elif kind == "bars":
        c.fill_rect(x + 6, y + 38, 12, 22, color)
        c.fill_rect(x + 26, y + 24, 12, 36, color)
        c.fill_rect(x + 46, y + 8, 12, 52, color)
        c.line(x + 2, y + 62, x + 62, y + 62, color, 4)


def draw_panel(c, x, y, w, h, accent, tag, headline, body, icon):
    c.fill_rect(x, y, w, h, PANEL)
    c.rect(x, y, w, h, PANEL_EDGE, 2)
    c.fill_rect(x, y, w, 10, accent)
    c.fill_rect(x, y, 10, h, accent)
    c.text(x + 24, y + 24, tag, 3, accent)
    yy = y + 62
    for line in headline:
        c.text(x + 24, yy, line, 4, INK)
        yy += 40
    yy += 8
    for line in body:
        c.text(x + 24, yy, line, 3, MUTED)
        yy += 28
    draw_icon(c, icon, x + w - 78, y + h - 78, accent)


def build_canvas():
    c = Canvas(W, H, NAVY)
    for i in range(0, W, 64):
        c.fill_rect(i, 0, 1, H, (10, 28, 48))
    for i in range(0, H, 64):
        c.fill_rect(0, i, W, 1, (10, 28, 48))

    c.text_center(512, 34, "28 NOVEMBER 2026", 8, INK)
    c.text_center(512, 108, "SATURDAY - THE WORLD ON ONE PAGE", 4, GOLD)
    c.fill_rect(36, 158, 952, 6, RED)

    panels = [
        (TEAL, "ASIA - TAIWAN VOTE", ["DPP GAINS, KMT", "HOLDS TAIPEI"],
         ["22 LOCAL RACES", "33 CHINA WARPLANES", "8 WARSHIPS NEARBY"], "ballot"),
        (RED, "EUROPE WAR - DRONES", ["1,246 DRONES", "CLAIMED DOWN"],
         ["NEAR-RECORD CLAIM", "10 CIVILIANS KILLED", "KYIV POWER HIT"], "drone"),
        (GOLD, "MIDDLE EAST - RIYADH", ["MISSILES", "INTERCEPTED"],
         ["CRUISE TO RIYADH", "TO AL-SHUQAIQ", "AIRPORT CLAIMED"], "shield"),
        (ORANGE, "AFGHANISTAN - KUNAR", ["SCHOOL BLAST", "KILLS 7"],
         ["UP TO 99 INJURED", "BLAST NEAR SCHOOL", "STUDENTS HIT"], "book"),
        (VIOLET, "EUROPE - TIRANA", ["INDEPENDENCE DAY", "CLASHES"],
         ["DEMAND: RAMA QUIT", "WATER CANNON USED", "TEAR GAS IN CAPITAL"], "flag"),
        (GREEN, "AUSTRALIA - VICTORIA", ["LABOR OUSTED", "AFTER 12 YEARS"],
         ["49+ OF 88 SEATS", "CARROLL CONCEDES", "ONE NATION HELD"], "bars"),
    ]
    x0 = 36
    y0 = 186
    pw = 467
    ph = 238
    gap_x = 18
    gap_y = 16
    for idx, panel in enumerate(panels):
        col = idx % 2
        row = idx // 2
        draw_panel(c, x0 + col * (pw + gap_x), y0 + row * (ph + gap_y), pw, ph, *panel)

    c.fill_rect(36, 958, 952, 42, (16, 42, 68))
    c.rect(36, 958, 952, 42, PANEL_EDGE, 2)
    c.text_center(512, 970, "ALSO: M6.7 QUAKE - UK CYBER ATTACK - HORMUZ DENIAL", 3, INK)
    return c


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for yy in range(canvas.height):
        raw.append(0)
        start = yy * stride
        raw.extend(canvas.pixels[start:start + stride])

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


def main():
    os.umask(0o022)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or ("/output" if os.path.isdir("/output") else ".")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(build_canvas()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
