"""News Front Page 3 December - "THE DAILY GLOBE".

Renders a one-page newspaper front page (1024x1024 PNG) using ONLY the
Python standard library: os, struct, zlib. No Pillow, no other imports.
Own pixel buffer, own 5x7 bitmap font, own PNG encoder.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (244, 239, 224)
INK = (18, 18, 18)
RED = (178, 34, 34)
SKY = (176, 212, 232)
SEA = (31, 68, 110)
SAND = (222, 200, 150)
SUN = (245, 200, 60)
NAVY = (30, 52, 96)
WHITE = (255, 255, 255)
GRAY_D = (70, 70, 70)
GRAY_L = (110, 110, 110)
ORANGE = (232, 120, 30)
FIRE = (214, 48, 28)
HULL = (165, 30, 25)
WAVE = (120, 170, 210)
DARK = (15, 15, 15)
WIN = (20, 40, 70)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def frame(x, y, w, h, c, t=1):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def _isqrt(n):
    if n <= 0:
        return 0
    x = n
    y = (x + 1) // 2
    while y < x:
        x = y
        y = (x + n // x) // 2
    return x


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = _isqrt(r * r - dy * dy)
        rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)


# 5x7 bitmap font, hand-written. Each glyph is 7 rows; bit 4 is the
# leftmost column, bit 0 the rightmost.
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
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
}


def text_w(s, sc):
    s = s.upper()
    return len(s) * 6 * sc - sc if s else 0


def draw_text(x, y, s, sc, c):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * sc, y + row * sc, sc, sc, c)
        cx += 6 * sc
    return cx


def draw_center(x, y, w, s, sc, c):
    tw = text_w(s, sc)
    draw_text(x + (w - tw) // 2, y, s, sc, c)


def wrap(text, max_w, sc):
    words = text.upper().split(" ")
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, sc) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(x, y, text, sc, c, max_w, lh):
    for ln in wrap(text, max_w, sc):
        draw_text(x, y, ln, sc, c)
        y += lh
    return y


def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += buf[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


def draw_photo():
    # Frame and sky.
    frame(28, 144, 452, 288, INK, 2)
    rect(30, 146, 448, 112, SKY)
    # Sun.
    disc(400, 192, 24, SUN)
    # Smoke and fire, top left.
    disc(140, 180, 20, GRAY_D)
    disc(168, 164, 22, GRAY_L)
    disc(122, 198, 16, GRAY_D)
    disc(142, 206, 15, ORANGE)
    disc(166, 214, 12, ORANGE)
    disc(186, 220, 11, FIRE)
    # Horizon sand strip, then sea.
    rect(30, 258, 448, 14, SAND)
    rect(30, 272, 448, 158, SEA)
    # Wave dashes.
    for wy in (292, 312, 332, 352, 372, 392, 412):
        off = (wy % 3) * 30
        for wx in range(40 + off, 470, 90):
            rect(wx, wy, 34, 3, WAVE)
    # Tanker: hull, black base, bridge, funnel, container, mast.
    rect(55, 348, 370, 34, HULL)
    rect(55, 382, 370, 16, DARK)
    rect(330, 308, 70, 40, WHITE)
    rect(340, 318, 18, 16, WIN)
    rect(368, 318, 18, 16, WIN)
    rect(95, 322, 30, 26, (180, 35, 30))
    rect(200, 328, 55, 20, (40, 50, 90))
    rect(300, 326, 4, 22, INK)
    # Sea mines, bottom corners.
    for mx, my in ((58, 414), (442, 414)):
        disc(mx, my, 9, DARK)
        rect(mx - 1, my - 13, 2, 4, DARK)
        rect(mx - 1, my + 9, 2, 4, DARK)
        rect(mx - 13, my - 1, 4, 2, DARK)
        rect(mx + 9, my - 1, 4, 2, DARK)


def story(x, ky, hy, by, kicker, head, body):
    draw_text(x, ky, kicker, 2, RED)
    para(x, hy, head, 3, INK, 304, 26)
    para(x, by, body, 2, INK, 304, 17)


def main():
    rect(0, 0, W, H, PAPER)
    frame(8, 8, W - 16, H - 16, INK, 2)
    frame(16, 16, W - 32, H - 32, INK, 1)

    # Masthead.
    draw_center(0, 24, W, "THE DAILY GLOBE", 9, INK)
    hline(28, 100, W - 56, INK, 2)
    draw_text(28, 110, "THURSDAY, 3 DECEMBER 2026", 2, INK)
    right = "ONE PAGE, ALL THE NEWS"
    draw_text(W - 28 - text_w(right, 2), 110, right, 2, INK)
    hline(28, 132, W - 56, INK, 2)

    # Lead photo + caption.
    draw_photo()
    para(28, 442, "A TANKER BURNS IN THE STRAIT OF HORMUZ "
         "AFTER STRIKING A MINE.", 2, INK, 452, 18)

    # Lead story, right column.
    draw_text(496, 144, "HORMUZ", 2, RED)
    para(496, 166, "TANKER HITS MINE OFF HORMUZ", 4, INK, 500, 34)
    para(496, 242, "A TANKER STRUCK A SEA MINE IN THE STRAIT OF "
         "HORMUZ AND BURST INTO FLAMES, SENDING BRENT CRUDE TO "
         "$92.11 A BARREL AS TRAFFIC THROUGH THE WORLD'S BUSIEST "
         "OIL CHOKEPOINT SLOWED TO A TRICKLE.", 2, INK, 500, 18)
    draw_text(496, 344, "BRENT $92.11 AS SHIPPING SLOWS", 2, RED)
    frame(496, 372, 500, 106, INK, 2)
    draw_center(496, 392, 500, "THE WORLD'S BUSIEST", 3, INK)
    draw_center(496, 424, 500, "OIL CHOKEPOINT", 3, INK)

    hline(28, 490, 968, INK, 2)

    # Stories, row 1.
    story(28, 502, 524, 582, "UKRAINE",
          "STRIKES KILL 25 ACROSS UKRAINE",
          "RUSSIAN STRIKES KILL AT LEAST 25 ACROSS UKRAINE. A "
          "SHOPPING CENTRE IN KYIV IS HIT AND FOUR DIE. THE GERMAN "
          "EMBASSY IS DAMAGED, AND BERLIN SUMMONS MOSCOW'S ENVOY.")
    story(360, 502, 524, 582, "ISRAEL",
          "EISENKOT BID BACK ON TRACK",
          "THE PRIME MINISTER-ELECT'S COALITION BID REVIVES AS "
          "ALLIED LAWMAKERS BREAK WITH THEIR LEADER'S REFUSAL TO "
          "RELY ON ARAB FACTIONS.")
    story(692, 502, 524, 582, "WASHINGTON",
          "SENATE PASSES EPSTEIN FILES ACT",
          "THE SENATE VOTES UNANIMOUSLY FOR THE EPSTEIN FILES "
          "TRANSPARENCY ACT II, A DAY AFTER THE HOUSE PASSED IT "
          "419-4. THE BILL NOW GOES TO TRUMP.")

    hline(28, 710, 968, INK, 2)

    # Stories, row 2.
    story(28, 722, 744, 802, "NEPAL",
          "FLOOD TOLL NEARLY DOUBLES",
          "NEARLY 4,000 PEOPLE MISSING SINCE AUGUST'S FLOODS ARE "
          "DECLARED DEAD, LIFTING THE TOLL TO 5,366.")
    story(360, 722, 744, 802, "TECH",
          "NVIDIA CHIEF FACES SENATE",
          "JENSEN HUANG TESTIFIES BEFORE THE SENATE BANKING "
          "COMMITTEE ON HOW ADVANCED AI CHIPS REACHED CHINA.")
    story(692, 722, 744, 802, "RIYADH",
          "MISSILE DEBRIS HITS RIYADH TOWER",
          "DEBRIS FROM AN INTERCEPTED HOUTHI MISSILE STRIKES AN "
          "OFFICE TOWER IN RIYADH, INJURING FOUR PEOPLE.")

    hline(28, 896, 968, INK, 2)

    # Also today strip.
    para(28, 908, "ALSO TODAY: MIGRANT BOAT SINKS OFF MAURITANIA, "
         "100+ FEARED DEAD -- NOBEL CHAIR OUSTED -- CANADA EXPORT "
         "SYSTEM OFFLINE -- BAD BUNNY TOPS SPOTIFY WRAPPED AGAIN.",
         2, INK, 968, 17)

    # Markets band.
    rect(28, 952, 968, 46, NAVY)
    draw_center(28, 968, 968,
                "MARKETS: BRENT $92.11 - WTI $86.60 - BITCOIN 2-YEAR LOW",
                2, WHITE)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out:
        out = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


main()
