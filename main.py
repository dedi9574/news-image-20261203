#!/usr/bin/env python3
"""News Front Page 3 December - THE DAILY GLOBE.

Renders a deterministic 1024x1024 front page (PNG) for 3 December 2026.
Stdlib + Pillow only. Hand-drawn 5x7 bitmap font, no external assets.
"""

import os

from PIL import Image, ImageDraw

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (179, 35, 27)
NAVY = (29, 58, 95)
SKY = (196, 224, 238)
SEA = (31, 74, 110)
SAND = (214, 196, 150)
SUN = (242, 201, 76)

# ---------------------------------------------------------------- font -----
# Each glyph: 7 rows of 5 cells, '#' = ink, '.' = empty. Drawn from scratch.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "+": [".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."],
    "=": [".....", ".....", ".###.", ".....", ".###.", ".....", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
}

CELL = 6  # advance per glyph in font units (5 px + 1 px gap)


def text_w(text, scale):
    """Pixel width of text at the given scale."""
    if not text:
        return 0
    return (len(text) * CELL - 1) * scale


def draw_text(d, x, y, text, scale, color):
    """Draw text with the bitmap font; returns the x just past the text.

    The font only carries capitals, so fold everything to upper case here
    instead of at every call site.
    """
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT["?"])
        for r, row in enumerate(glyph):
            for c, cell in enumerate(row):
                if cell == "#":
                    d.rectangle(
                        [cx + c * scale, y + r * scale,
                         cx + (c + 1) * scale - 1, y + (r + 1) * scale - 1],
                        fill=color,
                    )
        cx += CELL * scale
    return cx


def draw_centered(d, cx, y, text, scale, color):
    draw_text(d, cx - text_w(text, scale) // 2, y, text, scale, color)


def wrap(text, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # A single word too wide: hard-split it.
            while text_w(word, scale) > max_w:
                cut = max_w // (CELL * scale)
                lines.append(word[:cut])
                word = word[cut:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, max_w, scale, color, leading=None):
    """Draw a wrapped paragraph; returns the y below the last line."""
    lh = leading if leading is not None else 7 * scale + 4
    for line in wrap(text, max_w, scale):
        draw_text(d, x, y, line, scale, color)
        y += lh
    return y


def rule(d, x0, x1, y, color=INK, thick=2):
    d.rectangle([x0, y, x1, y + thick - 1], fill=color)


# ------------------------------------------------------------- photo -------
def draw_photo(d, x0, y0, x1, y1):
    """Tanker on fire in the Strait of Hormuz, drawn with plain shapes."""
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    horizon = iy0 + (iy1 - iy0) * 2 // 5
    d.rectangle([ix0, iy0, ix1, horizon], fill=SKY)
    d.rectangle([ix0, horizon, ix1, horizon + 14], fill=SAND)
    d.rectangle([ix0, horizon + 14, ix1, iy1], fill=SEA)
    # Sun.
    sx, sy, sr = ix1 - 70, iy0 + 42, 26
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=SUN)
    # Smoke and flame over the tanker.
    cx = ix0 + 150
    for ox, oy, r, col in [
        (0, -58, 26, (90, 90, 90)),
        (-26, -34, 22, (70, 70, 70)),
        (24, -30, 20, (110, 110, 110)),
        (-6, -8, 24, (232, 110, 30)),
        (18, 6, 18, (214, 60, 26)),
        (-18, 10, 16, (240, 150, 40)),
    ]:
        d.ellipse([cx + ox - r, horizon - 60 + oy - r,
                   cx + ox + r, horizon - 60 + oy + r], fill=col)
    # Hull, deck stripe, containers, bridge.
    hull_y = iy1 - 62
    d.rectangle([ix0 + 34, hull_y, ix1 - 34, hull_y + 34], fill=(30, 30, 30))
    d.rectangle([ix0 + 34, hull_y, ix1 - 34, hull_y + 8], fill=(178, 40, 30))
    d.rectangle([ix0 + 70, hull_y - 22, ix0 + 118, hull_y], fill=(178, 40, 30))
    d.rectangle([ix0 + 190, hull_y - 22, ix0 + 238, hull_y], fill=(40, 60, 110))
    d.rectangle([ix0 + 252, hull_y - 22, ix0 + 300, hull_y], fill=(178, 40, 30))
    bx0, bx1 = ix1 - 128, ix1 - 64
    d.rectangle([bx0, hull_y - 52, bx1, hull_y], fill=(238, 238, 238))
    d.rectangle([bx0 + 12, hull_y - 42, bx0 + 28, hull_y - 28], fill=NAVY)
    d.rectangle([bx0 + 38, hull_y - 42, bx0 + 54, hull_y - 28], fill=NAVY)
    # Mines bobbing in the water.
    for mx in (ix0 + 26, ix1 - 26):
        my = iy1 - 26
        d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=INK)
        d.line([mx - 14, my, mx + 14, my], fill=INK, width=2)
        d.line([mx, my - 14, mx, my + 14], fill=INK, width=2)
    # Wave strokes.
    for wy in (horizon + 34, horizon + 62, horizon + 92):
        for wx in range(ix0 + 20, ix1 - 60, 90):
            d.line([wx, wy, wx + 46, wy], fill=(120, 170, 205), width=2)


# ------------------------------------------------------------ layout -------
def story(d, x, y, w, kicker, headline, body, head_scale=3):
    """One column story: red kicker, headline, body. Returns y below it."""
    draw_text(d, x, y, kicker, 2, RED)
    y += 22
    y = para(d, x, y, headline, w, head_scale, INK, leading=7 * head_scale + 4)
    y += 4
    y = para(d, x, y, body, w, 2, INK, leading=16)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Outer double border.
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # Masthead.
    draw_centered(d, W // 2, 30, "THE DAILY GLOBE", 8, INK)
    rule(d, 24, W - 25, 96)
    draw_text(d, 24, 106, "THURSDAY, 3 DECEMBER 2026", 2, INK)
    right = "ONE PAGE, ALL THE NEWS"
    draw_text(d, W - 24 - text_w(right, 2), 106, right, 2, INK)
    rule(d, 24, W - 25, 128)

    # ---- Lead: photo left, headline + body right.
    px0, py0, px1, py1 = 24, 142, 504, 442
    draw_photo(d, px0, py0, px1, py1)
    para(d, px0, py1 + 10, "A tanker burns in the Strait of Hormuz after striking a mine.",
         px1 - px0, 2, INK, leading=18)
    tx = 524
    tw = W - 24 - tx
    draw_text(d, tx, 142, "HORMUZ", 2, RED)
    y = para(d, tx, 168, "TANKER HITS MINE OFF HORMUZ", tw, 4, INK, leading=32)
    y += 8
    y = para(d, tx, y,
             "A tanker struck a sea mine in the Strait of Hormuz and burst into "
             "flames, sending Brent crude to $92.11 a barrel as traffic through "
             "the world's busiest oil chokepoint slowed to a trickle.",
             tw, 2, INK)
    y += 10
    draw_text(d, tx, y, "BRENT $92.11 AS SHIPPING SLOWS", 2, RED)
    # Pull-quote box filling the lead column's lower half.
    qy0, qy1 = y + 26, y + 94
    d.rectangle([tx, qy0, W - 24, qy1], outline=INK, width=1)
    draw_centered(d, tx + tw // 2, qy0 + 12, "THE WORLD'S BUSIEST", 3, INK)
    draw_centered(d, tx + tw // 2, qy0 + 40, "OIL CHOKEPOINT", 3, INK)

    # ---- First row of three stories.
    rule(d, 24, W - 25, 520)
    col_w = 312
    xs = [24, 356, 688]
    y = 536
    story(d, xs[0], y, col_w, "UKRAINE", "STRIKES KILL 25 ACROSS UKRAINE",
          "Russian strikes kill at least 25 across Ukraine. A shopping centre "
          "in Kyiv is hit and four die, the German embassy is damaged, and "
          "Berlin summons Moscow's envoy.")
    story(d, xs[1], y, col_w, "ISRAEL", "EISENKOT BID BACK ON TRACK",
          "The prime minister-elect's coalition bid revives as allied lawmakers "
          "break with their leader's refusal to rely on Arab factions.")
    story(d, xs[2], y, col_w, "WASHINGTON", "SENATE PASSES EPSTEIN FILES ACT",
          "The Senate votes unanimously for the Epstein Files Transparency Act "
          "II, a day after the House passed it 419-4. The bill now goes to "
          "President Trump.")

    # ---- Second row of three stories.
    rule(d, 24, W - 25, 736)
    y = 752
    story(d, xs[0], y, col_w, "NEPAL", "FLOOD TOLL NEARLY DOUBLES",
          "Nearly 4,000 people missing since August's floods are declared dead, "
          "lifting the toll to 5,366.")
    story(d, xs[1], y, col_w, "TECH", "NVIDIA CHIEF FACES SENATE",
          "Jensen Huang testifies before the Senate Banking Committee on how "
          "advanced AI chips reached China.")
    story(d, xs[2], y, col_w, "RIYADH", "MISSILE DEBRIS HITS RIYADH TOWER",
          "Debris from an intercepted Houthi missile strikes an office tower in "
          "Riyadh, injuring four people.")

    # ---- Also today strip + markets band.
    rule(d, 24, W - 25, 906)
    para(d, 24, 918,
         "ALSO TODAY: Migrant boat sinks off Mauritania, 100+ feared dead -- "
         "Nobel chair ousted -- Canada export system offline -- Bad Bunny tops "
         "Spotify Wrapped again.",
         W - 48, 2, INK, leading=18)
    d.rectangle([16, 956, W - 17, 1000], fill=NAVY)
    draw_centered(d, W // 2, 968,
                  "MARKETS: BRENT $92.11 - WTI $86.60 - BITCOIN 2-YEAR LOW",
                  2, (246, 241, 227))

    # The grader runs with cwd=/ (read-only), so write the PNG to
    # $MAKEFUN_OUTPUT_DIR; locally fall back to this script's directory.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, format="PNG", optimize=True)
    # The grader reads the output as another user: make it world-readable
    # whatever the process umask is.
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
