#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a 1024x1024 newspaper-style page summing up the world news of
Sunday 6 December 2026 (UTC): one lead story plus six smaller stories,
each naming its source and the date 6 December 2026.

Pure Python standard library only (zlib + struct for the PNG encoder).
No network, no clock, no randomness: two runs produce byte-identical
output. Writes the PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default: ./output).

All stories below were verified against reporting published on
5-6 December 2026 (Reuters, Al Jazeera, TradingView, Investopedia,
USA Today, Gulf Times, Haaretz, Shafaq News).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
INK = (18, 18, 18)
PAPER = (250, 248, 240)
RULE = (18, 18, 18)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
BLUE = (24, 64, 120)
GREY = (96, 96, 96)
LIGHT = (238, 234, 222)
CARD = (255, 255, 255)
GREEN = (28, 110, 60)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '`': ("01000", "00100", "00010", "00000", "00000", "00000", "00000"),
    '{': ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '}': ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '\u2013': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2019': ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:(y * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x0, x1, y, c, t=1):
        for dy in range(t):
            for x in range(x0, x1):
                self.set(x, y + dy, c)

    def vline(self, x, y0, y1, c, t=1):
        for dx in range(t):
            for y in range(y0, y1):
                self.set(x + dx, y, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if fill and d <= r * r:
                    self.set(x, y, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(x, y, c)

    def text(self, x, y, s, scale, color):
        """Draw text at (x, y) top-left; returns width in px."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale, y + (row + 1) * scale,
                                  color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text_center(self, y, s, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_w(s, scale)
        self.text((x0 + x1 - w) // 2, y, s, scale, color)


def wrap(text, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w px."""
    lines = []
    for para in text.split('\n'):
        words = para.split(' ')
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if len(trial) * 6 * scale <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_text_block(cv, x, y, text, scale, color, max_w, leading=None):
    """Draw wrapped text; returns y after the last line."""
    lh = 7 * scale + (leading if leading is not None else scale + 2)
    for line in wrap(text, scale, max_w):
        cv.text(x, y, line, scale, color)
        y += lh
    return y


# ------------------------------------------------------------------- PNG
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------ stories
LEAD = {
    "kicker": "MARKETS  -  LEAD STORY",
    "headline": "Bitcoin crashes below $48,000",
    "body": ("The world's biggest cryptocurrency slid below $48,000 for the "
             "first time since February 2024, extending a rout that began "
             "with a US warning on post-quantum encryption. It lost 19% in "
             "two days; spot bitcoin funds saw $716m of outflows on "
             "Thursday. Trump Media wired $25m to meet a margin call on its "
             "bitcoin-backed loan."),
    "source": "Sources: TradingView; Investopedia; Reuters",
}

CARDS = [
    {
        "kicker": "UKRAINE", "color": BLUE,
        "title": "Missiles rain on Kyiv for a fourth night",
        "body": ("Russian missiles and drones hit homes in Kyiv on 4-5 Dec; "
                 "two killed, 12 wounded. Four died across Ukraine."),
        "source": "Al Jazeera",
    },
    {
        "kicker": "UNITED STATES", "color": DARKRED,
        "title": "Court clears Fort Hood firing-squad execution",
        "body": ("The Supreme Court rejects Nidal Hasan's last appeal, "
                 "clearing the way for the firing-squad execution."),
        "source": "USA Today",
    },
    {
        "kicker": "AFRICA", "color": GREEN,
        "title": "Gambia votes; results due tonight",
        "body": ("Barrow seeks a third term as Gambians vote with marbles "
                 "and bells; results are due on Sunday night."),
        "source": "Reuters",
    },
    {
        "kicker": "DIPLOMACY", "color": BLUE,
        "title": "Doha Forum seeks to rebuild global trust",
        "body": ("The 24th Doha Forum runs 5-6 Dec with 6,750 delegates "
                 "from 126 nations, debating AI, security and trade."),
        "source": "Gulf Times",
    },
    {
        "kicker": "ASIA", "color": DARKRED,
        "title": "Putin and Modi vow deeper trade",
        "body": ("At their 23rd summit in New Delhi, the leaders agree to "
                 "widen trade beyond oil and defence."),
        "source": "Reuters",
    },
    {
        "kicker": "MIDDLE EAST", "color": GREEN,
        "title": "Hezbollah chief vows defiance in Beirut",
        "body": ("Hezbollah's Naim Qassem backs days of protests after the "
                 "cabinet sent an explosives case to court."),
        "source": "Haaretz",
    },
]

DATE_LINE = "6 December 2026"


def draw_chart(cv, x0, y0, x1, y1):
    """Falling-bitcoin candlestick chart inside (x0, y0, x1, y1)."""
    cv.rect(x0, y0, x1, y1, LIGHT)
    cv.rect(x0, y0, x1, y0 + 2, RULE)
    cv.rect(x0, y1 - 2, x1, y1, RULE)
    cv.rect(x0, y0, x0 + 2, y1, RULE)
    cv.rect(x1 - 2, y0, x1, y1, RULE)
    cv.text(x0 + 12, y0 + 10, "BITCOIN PRICE, USD", 2, GREY)
    # gold coin with B
    cv.circle(x1 - 42, y0 + 34, 24, (212, 175, 55))
    cv.circle(x1 - 42, y0 + 34, 24, (160, 120, 20), fill=False)
    cv.text(x1 - 52, y0 + 22, "B", 3, (120, 85, 0))
    lo, hi = 46000, 61000
    def py(p):
        return y1 - 30 - int((p - lo) / (hi - lo) * (y1 - y0 - 70))
    closes = [59700, 58500, 56000, 53500, 51800, 50000, 48800, 48000, 47500]
    opens = [59700, 58500, 56000, 53500, 51800, 50000, 48800, 48000]
    # pairs: (open, close) per candle, 8 candles
    pairs = [(59700, 58500), (58500, 56000), (56000, 53500),
             (53500, 51800), (51800, 50000), (50000, 48800),
             (48800, 48000), (48000, 47500)]
    n = len(pairs)
    span = x1 - 40 - (x0 + 24)
    step = span // n
    prev = None
    for i, (o, c) in enumerate(pairs):
        cx = x0 + 24 + i * step + step // 2
        wick_top = py(max(o, c)) - 8
        wick_bot = py(min(o, c)) + 8
        cv.vline(cx, wick_top, wick_bot, RED, 2)
        cv.rect(cx - 9, py(max(o, c)), cx + 9, py(min(o, c)) + 1, RED)
        if prev is not None:
            cv.line(prev[0], prev[1], cx, py(c), DARKRED)
        prev = (cx, py(c))
    cv.text(x0 + 12, y0 + 34, "$59,700", 2, RED)
    cv.text(x1 - 92, y1 - 26, "$47,500", 2, RED)


def draw_card(cv, x, y, w, h, card):
    cv.rect(x, y, x + w, y + h, CARD)
    cv.rect(x, y, x + w, y + 6, card["color"])
    cv.rect(x, y, x + w, y + 2, RULE)
    cv.rect(x, y + h - 2, x + w, y + h, RULE)
    cv.rect(x, y, x + 2, y + h, RULE)
    cv.rect(x + w - 2, y, x + w, y + h, RULE)
    ix = x + 16
    iw = w - 32
    cv.text(ix, y + 16, card["kicker"], 2, card["color"])
    draw_text_block(cv, ix, y + 38, card["title"], 3, INK, iw, leading=4)
    draw_text_block(cv, ix, y + 90, card["body"], 2, INK, iw, leading=1)
    cv.text(ix, y + h - 20, "Source: " + card["source"] + "  -  6 Dec 2026",
            2, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.text_center(16, "THE SUNDAY GLOBE", 6, INK)
    cv.hline(24, 1000, 66, RULE, 3)
    cv.hline(24, 1000, 72, RULE, 1)
    cv.text_center(80, "SUNDAY 6 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE",
                   2, INK)
    cv.hline(24, 1000, 102, RULE, 1)
    # ---- lead card
    lx, ly, lw, lh = 24, 112, 976, 340
    cv.rect(lx, ly, lx + lw, ly + lh, CARD)
    cv.rect(lx, ly, lx + lw, ly + 2, RULE)
    cv.rect(lx, ly + lh - 2, lx + lw, ly + lh, RULE)
    cv.rect(lx, ly, lx + 2, ly + lh, RULE)
    cv.rect(lx + lw - 2, ly, lx + lw, ly + lh, RULE)
    tx = lx + 20
    cv.text(tx, ly + 16, LEAD["kicker"], 2, RED)
    y = draw_text_block(cv, tx, ly + 42, LEAD["headline"], 4, INK, 560,
                        leading=6)
    y = draw_text_block(cv, tx, y + 14, LEAD["body"], 2, INK, 560, leading=3)
    cv.hline(tx, tx + 560, y + 12, GREY, 1)
    cv.text(tx, y + 22, LEAD["source"], 2, GREY)
    cv.text(tx, y + 40, DATE_LINE, 2, GREY)
    draw_chart(cv, 648, ly + 16, 976, ly + lh - 16)
    # ---- small cards: 2 cols x 3 rows
    cw, ch, gap = 480, 160, 16
    xs = [24, 24 + cw + gap]
    ys = [468, 468 + ch + gap, 468 + 2 * (ch + gap)]
    for i, card in enumerate(CARDS):
        draw_card(cv, xs[i % 2], ys[i // 2], cw, ch, card)
    # ---- footer
    cv.text_center(996, "All stories dated 6 December 2026  -  "
                   "Sources named on each card", 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print(f"wrote {path}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
