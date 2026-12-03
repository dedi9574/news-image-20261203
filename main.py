#!/usr/bin/env python3
"""THE DAILY GLOBE -- front page summing up Thursday 3 December 2026.

Draws a 1024x1024 newspaper front page with a hand-written 5x7 bitmap
font, using only the Python 3.13 standard library (no Pillow, no network).
Writes entry.png to $MAKEFUN_OUTPUT_DIR first; a local copy next to this
script is best-effort only and can never fail the run (the grader mounts
the repository read-only). Output is deterministic: two runs are
byte-identical.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (166, 43, 31)
BLUE = (31, 58, 95)
GREY = (110, 108, 100)
RULE = (201, 194, 176)
WHITE = (255, 255, 255)
SEA = (38, 84, 120)
SEA2 = (58, 110, 148)
SKY = (186, 210, 226)
SKY2 = (214, 228, 238)
SUN = (242, 208, 107)
FIRE = (224, 122, 40)
FIRE2 = (198, 60, 48)
SMOKE = (90, 88, 84)
HULL = (52, 52, 58)
GROUND = (201, 184, 150)

# ---------------------------------------------------------------- font
# 5x7 bitmap font: 7 rows of 5 cells each, '#' = ink.
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####.", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".###.", "#...#", "#...#", ".###.", "..##."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ';': (".....", ".##..", ".....", ".##..", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".....", ".....", ".##..", ".....", ".##.."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        base = (yy * W + x) * 3
        for xx in range(w):
            i = base + xx * 3
            px[i], px[i + 1], px[i + 2] = c


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                set_px(cx + dx, cy + dy, c)


def text(x, y, s, c, scale=2):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '#':
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def text_w(s, scale=2):
    return len(s) * 6 * scale


def wrap(s, width, scale=2):
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if text_w(t, scale) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, c, scale=2, width=300, leading=18):
    yy = y
    for line in wrap(s, width, scale):
        text(x, yy, line, c, scale)
        yy += leading
    return yy


# ---------------------------------------------------------------- png
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        return out + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

# ---------------------------------------------------------------- page
def draw_page():
    rect(0, 0, W, H, PAPER)
    # masthead
    hline(0, 10, W, INK, 3)
    title = "THE DAILY GLOBE"
    text((W - text_w(title, 6)) // 2, 24, title, INK, 6)
    hline(0, 76, W, INK, 2)
    text(24, 86, "THURSDAY, 3 DECEMBER 2026", INK, 2)
    right = "ONE PAGE, ALL THE NEWS"
    text(W - 24 - text_w(right, 2), 86, right, INK, 2)
    hline(0, 106, W, INK, 3)

    # ---- lead illustration: tanker ablaze in the Strait of Hormuz
    bx, by, bw, bh = 24, 118, 470, 268
    rect(bx, by, bw, 132, SKY2)
    rect(bx, by + 132, bw, 136, SEA)
    circle(bx + 400, by + 42, 26, SUN)
    # distant shore
    rect(bx, by + 118, bw, 14, GROUND)
    # sea waves
    for i in range(5):
        hline(bx + 12 + i * 90, by + 150 + i * 22, 70, SEA2, 3)
    # tanker hull and deck
    rect(bx + 70, by + 196, 320, 42, HULL)
    rect(bx + 330, by + 196, 60, 42, HULL)
    rect(bx + 70, by + 188, 320, 8, RED)
    rect(bx + 300, by + 150, 52, 38, WHITE)
    rect(bx + 308, by + 158, 12, 12, BLUE)
    rect(bx + 326, by + 158, 12, 12, BLUE)
    rect(bx + 96, by + 168, 34, 20, FIRE2)
    # containers
    rect(bx + 180, by + 172, 40, 16, BLUE)
    rect(bx + 226, by + 172, 40, 16, RED)
    # explosion burst above the midship
    for (dx, dy, r, c) in ((150, 150, 26, FIRE), (168, 132, 20, FIRE2),
                           (134, 134, 16, FIRE), (158, 112, 22, FIRE),
                           (182, 148, 14, FIRE2), (142, 158, 18, FIRE)):
        circle(bx + dx, by + dy, r, c)
    # smoke column
    for (dx, dy, r) in ((150, 96, 16), (166, 76, 20), (146, 58, 14),
                        (180, 60, 12), (128, 78, 10)):
        circle(bx + dx, by + dy, r, SMOKE)
    # mines in the water
    for (mx, my) in ((bx + 40, by + 252), (bx + 420, by + 248)):
        circle(mx, my, 9, INK)
        for (sx, sy) in ((-11, 0), (11, 0), (0, -11), (0, 11),
                         (-8, -8), (8, -8), (-8, 8), (8, 8)):
            set_px(mx + sx, my + sy, INK)
            set_px(mx + sx + 1, my + sy, INK)
    # frame
    hline(bx, by, bw, INK, 2)
    hline(bx, by + bh - 2, bw, INK, 2)
    vline(bx, by, bh, INK, 2)
    vline(bx + bw - 2, by, bh, INK, 2)
    para(24, 394, "A tanker burns in the Strait of Hormuz after striking a mine.",
         GREY, 2, 470, 16)

    # ---- lead text
    lx = 518
    text(lx, 118, "HORMUZ", RED, 2)
    yy = 142
    for line in wrap("TANKER HITS MINE OFF HORMUZ", 486, 4):
        text(lx, yy, line, INK, 4)
        yy += 34
    yy += 6
    yy = para(lx, yy,
              "Iran says a tanker exploded and caught fire after hitting a sea "
              "mine while leaving the Strait of Hormuz through what its navy "
              "calls an unauthorised southern route. Brent crude jumped to "
              "$92.11 a barrel as shipping through the strait slowed to a "
              "trickle.",
              INK, 2, 486, 18)
    yy += 10
    for line in wrap("ONLY 3 SHIPS A DAY NOW CROSS THE STRAIT, AGAINST 78 BEFORE THE WAR",
                     486, 2):
        text(lx, yy, line, RED, 2)
        yy += 16
    hline(0, 448, W, INK, 3)

    # ---- story grid, 3 columns x 2 rows
    cols = [24, 352, 680]
    cw = 312
    rows = [462, 700]
    stories = [
        ("UKRAINE", "STRIKES KILL 25 ACROSS UKRAINE",
         "Russian strikes kill at least 25 across Ukraine. A shopping "
         "centre in Kyiv is hit and four die, the German embassy is "
         "damaged, and Berlin summons Moscow's envoy."),
        ("ISRAEL", "EISENKOT BID BACK ON TRACK",
         "The prime minister-elect's coalition bid revives as allied "
         "lawmakers break with their leader's refusal to rely on Arab "
         "factions."),
        ("WASHINGTON", "SENATE PASSES EPSTEIN FILES ACT",
         "The Senate votes unanimously for the Epstein Files Transparency "
         "Act II, a day after the House passed it 419-4. The bill now "
         "goes to President Trump."),
        ("NEPAL", "FLOOD TOLL NEARLY DOUBLES",
         "Nearly 4,000 people missing since August's floods are declared "
         "dead, lifting the toll to 5,366."),
        ("TECH", "NVIDIA CHIEF FACES SENATE",
         "Jensen Huang testifies before the Senate Banking Committee on "
         "how advanced AI chips reached China."),
        ("RIYADH", "MISSILE DEBRIS HITS RIYADH TOWER",
         "Debris from an intercepted Houthi missile strikes an office "
         "tower in Riyadh, injuring four people."),
    ]
    for idx, (kick, head, body) in enumerate(stories):
        x = cols[idx % 3]
        y = rows[idx // 3]
        text(x, y, kick, RED, 2)
        hy = y + 22
        for line in wrap(head, cw, 3):
            text(x, hy, line, INK, 3)
            hy += 26
        para(x, hy + 4, body, INK, 2, cw, 18)
    hline(0, 690, W, RULE, 1)

    # ---- also today + markets
    para(24, 940,
         "ALSO TODAY: Migrant boat sinks off Mauritania, 100+ feared dead "
         "-- Nobel chair ousted -- Canada export system offline -- Bad Bunny "
         "tops Spotify Wrapped again.",
         GREY, 2, 976, 16)
    rect(0, 972, W, 34, BLUE)
    strip = "MARKETS: BRENT $92.11  -  WTI $86.60  -  BITCOIN 2-YEAR LOW"
    text((W - text_w(strip, 2)) // 2, 981, strip, WHITE, 2)
    hline(0, 1012, W, INK, 2)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    draw_page()
    data = png_bytes()
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.png"), "wb") as f:
            f.write(data)
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png"), "wb") as f:
            f.write(data)
    except OSError:
        pass
    print("wrote entry.png", len(data), "bytes")


if __name__ == "__main__":
    main()
