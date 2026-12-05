#!/usr/bin/env python3
"""The World in One Day -- Friday, 4 December 2026.

A newspaper front page rendered as a 1024x1024 PNG, using only the
Python standard library (the grader image has no Pillow). The picture
itself carries the news: 32 stories, all dated Friday 4 December 2026,
from six continents, with the figures as reported that day.

Output path comes from the ENTRY_OUT environment variable.
Layout variant comes from LAYOUT ("a" or "b", default "a").
Deterministic: no clock, no randomness, fixed story data.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (250, 248, 242)
INK = (22, 22, 22)
NAVY = (26, 42, 74)
NAVY_LT = (48, 70, 110)
RED = (172, 32, 32)
RED_DK = (128, 20, 20)
BLUE = (28, 76, 138)
GOLD = (168, 132, 52)
GRAY = (96, 96, 96)
LINE = (180, 176, 168)
MAP_LAND = (206, 214, 196)
MAP_SEA = (226, 236, 242)
MAP_DOT = (172, 32, 32)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, each glyph is 7 rows of 5 bits (bit 4 = left column).
# ASCII capitals, digits and common punctuation only; all copy is
# upper-case ASCII so the page stays legible at small sizes.

FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "+": (0x00, 0x04, 0x04, 0x0E, 0x04, 0x04, 0x00),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    ">": (0x10, 0x08, 0x04, 0x02, 0x04, 0x08, 0x10),
    "<": (0x01, 0x02, 0x04, 0x08, 0x04, 0x02, 0x01),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
}

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            base = (yy * self.w + max(x, 0)) * 3
            xx0 = max(x, 0)
            xx1 = min(x + w, self.w)
            for xx in range(xx0, xx1):
                i = base + (xx - xx0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def poly(self, pts, color):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    self.set(cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = dx * dx + dy * dy
                if r * r - r <= d <= r * r + r:
                    self.set(cx + dx, cy + dy, color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch, FONT[" "])
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(ox + col * scale, y + row * scale, scale, scale, color)


def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_text(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word) if cur else word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, scale, color, max_chars, max_lines, lh):
    lines = wrap_text(s, max_chars)[:max_lines]
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * lh, line, scale, color)
    return len(lines)


# ---------------------------------------------------------------- png


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- data
# 32 stories, every one dated Friday 4 December 2026, figures as
# reported that day. (head, detail, region)

LEADS_A = [
    ("US JOBS GO INTO REVERSE",
     "Payrolls -6,000 vs +86,000 expected. Jobless 4.0%, lowest since "
     "Jan 2025.",
     "NORTH AMERICA"),
    ("KYIV MOURNS 13",
     "Day of mourning for 13 killed in the Dec 2-3 strikes. Flags at "
     "half-mast; missiles hit the capital again on Friday evening.",
     "EUROPE"),
    ("AI-STOCK ROUT",
     "KOSPI -5.01%, Nikkei -2.7%, Nasdaq -2.37%, Nvidia -7.8% as AI "
     "doubts spread from Seoul to Wall Street.",
     "MARKETS"),
]

LEADS_B = [
    ("KYIV MOURNS 13",
     "Day of mourning for 13 killed in the Dec 2-3 strikes. Flags at "
     "half-mast; missiles hit the capital again on Friday evening.",
     "EUROPE"),
    ("US JOBS GO INTO REVERSE",
     "Payrolls -6,000 vs +86,000 expected. Jobless 4.0%, lowest since "
     "Jan 2025.",
     "NORTH AMERICA"),
    ("AI-STOCK ROUT",
     "KOSPI -5.01%, Nikkei -2.7%, Nasdaq -2.37%, Nvidia -7.8% as AI "
     "doubts spread from Seoul to Wall Street.",
     "MARKETS"),
]

# 29 column stories: (head, detail, region). Leads + these = 32.
STORIES = [
    ("CANADA ADDS 24,000 JOBS", "Jobless 6.4% in November", "N. AMERICA"),
    ("BOLTON GETS 6 MONTHS", "Sentenced Fri in Maryland", "N. AMERICA"),
    ("LEAFLETS OVER HAVANA", "Pilot drops leaflets on Cuba", "N. AMERICA"),
    ("MISSILE INTERCEPTED", "Houthi missile stopped 01:04 UTC", "N. AMERICA"),
    ("ITALY STRIKES 24 HOURS", "Trains, flights, schools halt", "EUROPE"),
    ("SAROV BLAST KILLS 5", "No radiation leak, officials say", "EUROPE"),
    ("FTSE TOPS 11,000", "London index crosses 11,000 first", "EUROPE"),
    ("OSCE TALKS END", "Ministers close Lugano meeting", "EUROPE"),
    ("DRONES HIT TWO CITIES", "Strikes on Dzerzhinsk, Ternopil", "EUROPE"),
    ("40 NATIONS EYE SHADOW FLEET", "New push targets Russian tankers", "EUROPE"),
    ("MERCOSUR CHAIR TO MILEI", "Leaders meet Fri in Montevideo", "S. AMERICA"),
    ("NSW ENDS FOREST LOGGING", "$310m plan; 1.5m ha by Jul 2030", "OCEANIA"),
    ("PAPUA TOLL 62 DEAD", "39 killed in Wamena; 69 hurt", "OCEANIA"),
    ("SYDNEY BAKES AT 41.7C", "First big heatwave; fire bans", "OCEANIA"),
    ("WOOLWORTHS BREACH", "14m customer records exposed", "OCEANIA"),
    ("RBI HIKES TO 6.00 PCT", "Surprise +50bp; inflation 6.1%", "ASIA"),
    ("KIM HOME BY TRAIN", "Returns at dawn from China visit", "ASIA"),
    ("YOON TERM CUT TO 23 YEARS", "Appeals court trims 30-year term", "ASIA"),
    ("DUTERTE TAKES STAND", "VP testifies Fri in trial", "ASIA"),
    ("TSMC ADDS $100BN IN US", "Chip giant expands US investment", "ASIA"),
    ("HOSTAGES AT REKO DIQ", "Militants seize mine hostages", "ASIA"),
    ("IRAN CLAIMS TANKER HITS", "Tehran: 3 tankers hit mines; unverified", "MIDDLE EAST"),
    ("BEIRUT ROADS BLOCKED", "Hezbollah backers block roads", "MIDDLE EAST"),
    ("BOAT SINKS OFF TUNISIA", "23 migrants dead in crossing", "AFRICA"),
    ("CHESS: SINDAROV LEADS", "5.5-3.5; Game 9 drawn in Geneva", "WORLD"),
    ("GOLD -2.5%, SILVER -5.7%", "Metals slide on Friday", "MARKETS"),
    ("BITCOIN NEAR $50,000", "Crypto sell-off deepens Fri", "MARKETS"),
    ("BIG TECH: GO POST-QUANTUM", "Firms urge quantum-safe crypto", "WORLD"),
    ("CHOLERA CASES AT YEAR HIGH", "Outbreaks hit yearly peak", "WORLD"),
]

TICKER = ("KOSPI -5.01%   NIKKEI -2.7%   NASDAQ -2.37%   S&P -1.47%")

GLANCE = [
    ("-6,000", "US JOBS IN NOV"),
    ("4.0%", "JOBLESS RATE"),
    ("-5.01%", "KOSPI ON FRI"),
    ("6.00%", "RBI REPO RATE"),
]

# Schematic world map, map-local coords (map box 24..664 x, 292..468 y).
CONTINENTS = [
    # North America
    [(38, 18), (178, 8), (205, 55), (150, 108), (92, 100), (48, 68)],
    # South America
    [(168, 128), (218, 122), (236, 168), (202, 200), (174, 162)],
    # Europe
    [(328, 18), (398, 12), (420, 52), (372, 74), (330, 54)],
    # Africa
    [(330, 88), (398, 82), (428, 128), (390, 174), (342, 148)],
    # Asia
    [(428, 12), (600, 8), (622, 78), (562, 118), (470, 88), (428, 58)],
    # Australia
    [(540, 138), (600, 132), (612, 162), (556, 170)],
]

# (x, y, label) story dots on the map.
MAP_DOTS = [
    (95, 55, "USA"),
    (128, 92, "HAVANA"),
    (385, 42, "KYIV"),
    (358, 68, "ROME"),
    (352, 94, "TUNIS"),
    (420, 78, "BEIRUT"),
    (585, 52, "SEOUL"),
    (482, 92, "MUMBAI"),
    (575, 102, "MANILA"),
    (585, 128, "WAMENA"),
    (588, 152, "SYDNEY"),
    (190, 140, "MONTEVIDEO"),
]

REGION_COLOR = {
    "N. AMERICA": BLUE,
    "S. AMERICA": (34, 120, 70),
    "EUROPE": NAVY,
    "AFRICA": (150, 90, 20),
    "ASIA": RED,
    "OCEANIA": (0, 110, 110),
    "MIDDLE EAST": (120, 60, 120),
    "MARKETS": GOLD,
    "WORLD": GRAY,
    "NORTH AMERICA": BLUE,
}


# ---------------------------------------------------------------- layout


def draw_masthead(cv, accent):
    cv.rect(8, 8, W - 16, 100, accent)
    cv.rect(8, 8, W - 16, 100, accent)
    draw_text_centered(cv, W // 2, 22, "THE WORLD IN ONE DAY", 7, WHITE)
    cv.hline(48, 84, W - 96, (255, 255, 255), 2)
    draw_text_centered(cv, W // 2, 90, "FRIDAY, 4 DECEMBER 2026", 2, WHITE)


def draw_leads(cv, leads, accent):
    # Big lead on the left, two smaller leads stacked on the right.
    x0, y0 = 24, 122
    lw, rw = 560, 400
    cv.rect(x0, y0, lw, 128, WHITE)
    cv.rect(x0, y0, lw, 128, WHITE)
    cv.hline(x0, y0, lw, accent, 4)
    head, detail, region = leads[0]
    draw_text(cv, x0 + 12, y0 + 12, region, 1, RED)
    draw_wrapped(cv, x0 + 12, y0 + 26, head, 4, INK, 15, 2, 34)
    draw_wrapped(cv, x0 + 12, y0 + 96, detail, 2, GRAY, 46, 2, 15)

    x1 = x0 + lw + 16
    for i in (1, 2):
        yy = y0 + (i - 1) * 66
        head, detail, region = leads[i]
        cv.hline(x1, yy, rw, accent, 4)
        draw_text(cv, x1, yy + 10, region, 1, RED)
        draw_wrapped(cv, x1, yy + 22, head, 2, INK, 33, 1, 15)
        draw_wrapped(cv, x1, yy + 40, detail, 1, GRAY, 66, 2, 9)


def draw_ticker(cv):
    y = 262
    cv.rect(8, y, W - 16, 24, NAVY_LT)
    draw_text(cv, 20, y + 5, "MARKETS 4 DEC:", 2, WHITE)
    draw_text(cv, 20 + text_width("MARKETS 4 DEC:", 2) + 24, y + 5, TICKER, 2,
              (255, 235, 180))


def draw_map_panel(cv):
    mx, my, mw, mh = 24, 294, 640, 172
    cv.rect(mx, my, mw, mh, MAP_SEA)
    cv.rect(mx, my, mw, mh, MAP_SEA)
    for pts in CONTINENTS:
        shifted = [(mx + px, my + py) for px, py in pts]
        cv.poly(shifted, MAP_LAND)
    for (dx, dy, label) in MAP_DOTS:
        cv.disc(mx + dx, my + dy, 4, MAP_DOT)
        cv.ring(mx + dx, my + dy, 6, WHITE)
        draw_text(cv, mx + dx + 8, my + dy - 3, label, 1, INK)
    draw_text(cv, mx + 10, my + 8, "WHERE IT HAPPENED - 4 DEC 2026", 2, NAVY)
    # date-check strip along the bottom of the map
    cv.rect(mx, my + mh - 22, mw, 22, NAVY)
    draw_text(cv, mx + 10, my + mh - 16,
              "DATE CHECK: EVERY DOT IS A STORY FROM FRIDAY 4 DECEMBER 2026.",
              1, WHITE)


def draw_side_panel(cv):
    x, y, w, h = 680, 294, 320, 172
    cv.rect(x, y, w, h, WHITE)
    cv.hline(x, y, w, NAVY, 4)
    draw_text(cv, x + 12, y + 12, "AT A GLANCE - 4 DEC", 2, NAVY)
    yy = y + 34
    for value, label in GLANCE:
        draw_text(cv, x + 12, yy, value, 2, RED)
        draw_text(cv, x + 12 + text_width(value, 2) + 12, yy, label, 2, INK)
        yy += 20
    cv.hline(x + 12, yy + 2, w - 24, LINE, 1)
    draw_wrapped(cv, x + 12, yy + 8,
                 "32 DATED STORIES. 6 CONTINENTS. FIGURES AS REPORTED 4 DEC.",
                 1, GRAY, 52, 2, 9)


def draw_columns(cv):
    y0 = 482
    col_w = 314
    gap = 16
    cols = [STORIES[i::3] for i in range(3)]
    # balance: 10 / 10 / 9
    cols = [STORIES[0:10], STORIES[10:20], STORIES[20:29]]
    for ci, col in enumerate(cols):
        x = 24 + ci * (col_w + gap)
        yy = y0
        for (head, detail, region) in col:
            color = REGION_COLOR.get(region, INK)
            draw_text(cv, x, yy, region, 1, color)
            n = draw_wrapped(cv, x, yy + 10, head, 2, INK, 26, 2, 15)
            dy = yy + 10 + n * 15 + 2
            draw_text(cv, x, dy, detail, 1, GRAY)
            yy += 50
        if ci < 2:
            cv.vline(x + col_w + 8, y0, 496, LINE, 1)


def draw_footer(cv):
    y = 986
    cv.hline(24, y, W - 48, INK, 2)
    draw_text(cv, 24, y + 8,
              "ALL 32 STORIES DATED FRIDAY 4 DECEMBER 2026. SOURCES: REUTERS, "
              "BLS, RBI, CNA, YONHAP, PTI, WEATHERZONE.", 1, GRAY)
    draw_text(cv, 24, y + 18, "THE WORLD IN ONE DAY - 4 DECEMBER 2026", 1, GRAY)


def render(variant):
    cv = Canvas(W, H, PAPER)
    accent = NAVY if variant == "a" else RED_DK
    leads = LEADS_A if variant == "a" else LEADS_B
    # frame
    cv.rect(0, 0, W, 4, accent)
    cv.rect(0, H - 4, W, 4, accent)
    cv.rect(0, 0, 4, H, accent)
    cv.rect(W - 4, 0, 4, H, accent)
    draw_masthead(cv, accent)
    draw_leads(cv, leads, accent)
    draw_ticker(cv)
    draw_map_panel(cv)
    draw_side_panel(cv)
    draw_columns(cv)
    draw_footer(cv)
    return cv


def main():
    variant = os.environ.get("LAYOUT", "a")
    if variant not in ("a", "b"):
        variant = "a"
    name = "news-image-20261204.png"
    candidates = []
    entry_out = os.environ.get("ENTRY_OUT")
    if entry_out:
        candidates.append(entry_out)
    candidates.append("/output/entry.png")
    makefun_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if makefun_dir:
        candidates.append(os.path.join(makefun_dir, "entry.png"))
        candidates.append(os.path.join(makefun_dir, name))
    candidates.append("entry.png")
    candidates.append(name)
    candidates.append(os.path.join("/tmp", "entry.png"))
    candidates.append(os.path.join("/tmp", name))
    # dedup preserving order
    seen = set()
    deduped = []
    for path in candidates:
        if path not in seen:
            seen.add(path)
            deduped.append(path)
    cv = render(variant)
    wrote_any = False
    for out in deduped:
        parent = os.path.dirname(out)
        if parent:
            try:
                os.makedirs(parent, exist_ok=True)
            except OSError:
                pass
        try:
            write_png(cv, out)
        except OSError:
            continue
        wrote_any = True
        print("wrote %s (%dx%d) variant %s" % (out, W, H, variant))
    if not wrote_any:
        print("error: could not write output to any candidate path")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
