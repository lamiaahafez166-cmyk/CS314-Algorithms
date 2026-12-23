"""Tiny pure-stdlib PNG chart renderer.

No third-party packages: the raster is a bytearray, the PNG container is written
with zlib + struct, and the labels use a built-in 5x7 bitmap font.
Used by projects 01 and 02 to produce their figures.
"""

import struct
import zlib

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (120, 120, 120)
LIGHT = (205, 205, 205)

_FONT_ROWS = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.###.",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "#####|...#.|..#..|...#.|....#|#...#|.###.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": "..##.|.#...|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.##..|.##..|.#...",
    "-": ".....|.....|.....|#####|.....|.....|.....",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    "%": "#...#|#..#.|...#.|..#..|.#...|#..#.|#...#",
    ">": ".#...|..#..|...#.|....#|...#.|..#..|.#...",
    "<": "...#.|..#..|.#...|#....|.#...|..#..|...#.",
    "'": "..#..|..#..|.....|.....|.....|.....|.....",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
    "*": ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "²": ".##..|#..#.|.#.#.|#..#.|.##..|.....|.....",
}
FONT = {k: [r for r in v.split("|")] for k, v in _FONT_ROWS.items()}

GLYPH_W = 5
GLYPH_H = 7


def text_width(s, scale=2):
    if not s:
        return 0
    return len(s) * (GLYPH_W + 1) * scale - scale


class Canvas(object):
    def __init__(self, width, height, background=WHITE):
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(background) * (width * height))
        self.clip = None  # (x0, y0, x1, y1) in pixels, or None

    def pixel(self, x, y, color):
        x = int(x)
        y = int(y)
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x <= cx1 and cy0 <= y <= cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0 = max(x0, cx0)
            y0 = max(y0, cy0)
            x1 = min(x1, cx1)
            y1 = min(y1, cy1)
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        y0 = max(0, int(y0))
        y1 = min(self.h - 1, int(y1))
        if x1 < x0 or y1 < y0:
            return
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x0, y0, x1, y1, color):
        self.rect(x0, y0, x1, y0, color)
        self.rect(x0, y1, x1, y1, color)
        self.rect(x0, y0, x0, y1, color)
        self.rect(x1, y0, x1, y1, color)

    def line(self, x0, y0, x1, y1, color, thickness=1, dashed=False):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        step = 0
        while True:
            if not dashed or (step // 3) % 2 == 0:
                if thickness <= 1:
                    self.pixel(x0, y0, color)
                else:
                    r = thickness // 2
                    self.rect(x0 - r, y0 - r, x0 - r + thickness - 1, y0 - r + thickness - 1, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
            step += 1

    def text(self, x, y, s, scale=2, color=BLACK):
        cx = int(x)
        for ch in s:
            rows = FONT.get(ch.upper(), FONT["?"])
            for ry, row in enumerate(rows):
                for rx, cell in enumerate(row):
                    if cell == "#":
                        px = cx + rx * scale
                        py = int(y) + ry * scale
                        self.rect(px, py, px + scale - 1, py + scale - 1, color)
            cx += (GLYPH_W + 1) * scale

    def text_centered(self, cx, y, s, scale=2, color=BLACK):
        self.text(int(cx - text_width(s, scale) / 2), y, s, scale, color)

    def text_right(self, x, y, s, scale=2, color=BLACK):
        self.text(int(x - text_width(s, scale)), y, s, scale, color)

    def save(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        png = b"\x89PNG\r\n\x1a\n"
        png += _chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += _chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)


def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def _nice_ticks(lo, hi, target=5):
    if hi <= lo:
        hi = lo + 1
    span = hi - lo
    raw = span / float(target)
    mag = 10 ** _floor_log10(raw)
    for mult in (1, 2, 2.5, 5, 10):
        step = mult * mag
        if span / step <= target:
            break
    start = _ceil(lo / step) * step
    ticks = []
    v = start
    while v <= hi + step * 1e-9:
        ticks.append(round(v, 10))
        v += step
    return ticks


def _floor_log10(x):
    import math
    return int(math.floor(math.log10(x)))


def _ceil(x):
    import math
    return int(math.ceil(x - 1e-9))


def _log_ticks(lo, hi):
    """Ticks at 1, 2, 5 x 10^k inside [lo, hi], labelled at the decades."""
    import math
    ticks = []
    k = int(math.floor(math.log10(lo)))
    while 10 ** k <= hi * 1.0001:
        for mult in (1, 2, 5):
            v = mult * (10 ** k)
            if lo * 0.9999 <= v <= hi * 1.0001:
                ticks.append((v, mult == 1))
        k += 1
    return ticks


def _fmt(value, log=False):
    if log:
        if value >= 1:
            return ("%g" % value)
        return ("%g" % value)
    av = abs(value)
    if av >= 1000:
        return "{:,}".format(int(round(value)))
    if av >= 10:
        return "%d" % int(round(value))
    if av >= 1:
        return "%g" % round(value, 2)
    return "%g" % round(value, 3)


class Panel(object):
    """One plot area with its own axes and series."""

    def __init__(self, canvas, box, xlim, ylim, logx=False, logy=False, title="",
                 xlabel="", ylabel="", title_scale=2):
        self.c = canvas
        self.x0, self.y0, self.x1, self.y1 = box
        self.xlim = xlim
        self.ylim = ylim
        self.logx = logx
        self.logy = logy
        self.title = title
        self.xlabel = xlabel
        self.ylabel = ylabel
        self.title_scale = title_scale
        self._legend = []

    def _tx(self, x):
        import math
        lo, hi = self.xlim
        if self.logx:
            f = (math.log10(x) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
        else:
            f = (x - lo) / float(hi - lo)
        return self.x0 + f * (self.x1 - self.x0)

    def _ty(self, y):
        import math
        lo, hi = self.ylim
        if self.logy:
            f = (math.log10(y) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
        else:
            f = (y - lo) / float(hi - lo)
        return self.y1 - f * (self.y1 - self.y0)

    def series(self, xs, ys, color, label="", thickness=2, dashed=False, markers=True):
        pts = [(self._tx(x), self._ty(y)) for x, y in zip(xs, ys)
               if (not self.logx or x > 0) and (not self.logy or y > 0)]
        self.c.clip = (self.x0, self.y0, self.x1, self.y1)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            self.c.line(ax, ay, bx, by, color, thickness=thickness, dashed=dashed)
        if markers:
            for px, py in pts:
                self.c.rect(px - 2, py - 2, px + 2, py + 2, color)
        self.c.clip = None
        if label:
            self._legend.append((label, color, dashed))

    def draw(self):
        c = self.c
        c.rect(self.x0, self.y0, self.x1, self.y1, WHITE)
        # grid + ticks
        c.clip = None
        if self.logx:
            for v, major in _log_ticks(self.xlim[0], self.xlim[1]):
                px = self._tx(v)
                if self.x0 <= px <= self.x1:
                    c.line(px, self.y0, px, self.y1, LIGHT)
                    if major:
                        c.text_centered(px, self.y1 + 10, _fmt(v), 2)
        else:
            for v in _nice_ticks(self.xlim[0], self.xlim[1]):
                px = self._tx(v)
                if self.x0 <= px <= self.x1:
                    c.line(px, self.y0, px, self.y1, LIGHT)
                    c.text_centered(px, self.y1 + 10, _fmt(v), 2)
        if self.logy:
            for v, major in _log_ticks(self.ylim[0], self.ylim[1]):
                py = self._ty(v)
                if self.y0 <= py <= self.y1:
                    c.line(self.x0, py, self.x1, py, LIGHT)
                    if major:
                        c.text_right(self.x0 - 10, py - 7, _fmt(v), 2)
        else:
            for v in _nice_ticks(self.ylim[0], self.ylim[1]):
                py = self._ty(v)
                if self.y0 <= py <= self.y1:
                    c.line(self.x0, py, self.x1, py, LIGHT)
                    c.text_right(self.x0 - 10, py - 7, _fmt(v), 2)
        if self.title:
            c.text_centered((self.x0 + self.x1) / 2, self.y0 - 34, self.title, self.title_scale)
        if self.xlabel:
            c.text_centered((self.x0 + self.x1) / 2, self.y1 + 32, self.xlabel, 2)
        if self.ylabel:
            self._vertical_label(8)

    def _vertical_label(self, x):
        # draw ylabel rotated 90 degrees: render to a scratch canvas then transpose
        c = self.c
        s = self.ylabel
        tmp = Canvas(text_width(s, 2) + 4, GLYPH_H * 2 + 4)
        tmp.text(0, 0, s, 2)
        tw, th = tmp.w, tmp.h
        ox = x
        oy = int((self.y0 + self.y1) / 2 - tw / 2)
        for yy in range(th):
            for xx in range(tw):
                i = (yy * tw + xx) * 3
                if bytes(tmp.buf[i:i + 3]) != b"\xff\xff\xff":
                    c.pixel(ox + (th - 1 - yy), oy + xx, BLACK)

    def draw_frame(self):
        self.c.clip = None
        self.c.frame(self.x0, self.y0, self.x1, self.y1, GREY)

    def legend(self, corner="upper left"):
        c = self.c
        if not self._legend:
            return
        pad = 8
        lh = 22
        wmax = max(text_width(lab, 2) for lab, _, _ in self._legend) + 46
        hbox = lh * len(self._legend) + pad
        if "right" in corner:
            lx = self.x1 - wmax - pad
        else:
            lx = self.x0 + pad
        if "lower" in corner:
            ly = self.y1 - hbox - pad
        else:
            ly = self.y0 + pad
        c.rect(lx, ly, lx + wmax, ly + hbox, WHITE)
        c.frame(lx, ly, lx + wmax, ly + hbox, GREY)
        for i, (lab, color, dashed) in enumerate(self._legend):
            yy = ly + pad // 2 + i * lh + 6
            c.line(lx + 8, yy, lx + 34, yy, color, thickness=3, dashed=dashed)
            c.text(lx + 40, yy - 7, lab, 2)


def save_figure(path, width, height, panels, suptitle=""):
    """panels: list of dicts with keys box, xlim, ylim, logx, logy, title, xlabel,
    ylabel, series=[{xs, ys, color, label, thickness, dashed, markers}]."""
    canvas = Canvas(width, height)
    if suptitle:
        canvas.text_centered(width / 2, 14, suptitle, 3)
    for spec in panels:
        panel = Panel(canvas, spec["box"], spec["xlim"], spec["ylim"],
                      logx=spec.get("logx", False), logy=spec.get("logy", False),
                      title=spec.get("title", ""), xlabel=spec.get("xlabel", ""),
                      ylabel=spec.get("ylabel", ""), title_scale=spec.get("title_scale", 2))
        panel.draw()
        for s in spec["series"]:
            panel.series(s["xs"], s["ys"], s["color"], label=s.get("label", ""),
                         thickness=s.get("thickness", 2), dashed=s.get("dashed", False),
                         markers=s.get("markers", True))
        panel.draw_frame()
        panel.legend(spec.get("legend", "upper left"))
    canvas.save(path)
    return path
