#!/usr/bin/env python3
"""
mkart.py - generates all graphics for Texas Hangman 99.

Output (python objects, used by build.py):
  scene_pat, scene_col      : 6144-byte Graphics II tables of the title/game scene
  diffs                     : name -> list of (addr, pat8, col8) tile patches
  font                      : dict char -> 8 bytes
  walker_frames, hang_stages: sprite pattern blobs
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from PIL import Image, ImageDraw
import tmsemu

# ---------------------------------------------------------------- palette roles
BLACK, GRASS, GRASS_LT, NAVY, SKY_ALT, BROWN, SKY, RED, SKIN, TAN, SUNC, GRASS_DK, MAG, GRAY, WHITE = \
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
SKY = 7
DKWOOD = 5
SKY_DEEP = 13
PANEL_BG = BROWN

# F18A / Pico custom palette (12-bit 0RGB) used when an F18A is detected.
# Index roles keep the same meaning as the stock TI palette so a stock VDP still looks sensible.
CUSTOM_PAL = {
    0: 0x000, 1: 0x111, 2: 0x4B3, 3: 0xF92, 4: 0x36B, 5: 0x421, 6: 0x642, 7: 0x7CF,
    8: 0xD33, 9: 0xFB8, 10: 0xDB7, 11: 0xFE5, 12: 0x283, 13: 0x4AE, 14: 0xAAB, 15: 0xFFF,
}

# ---------------------------------------------------------------- 5x7 font
G = {
 'A': ".###.|#...#|#...#|#####|#...#|#...#|#...#", 'B': "####.|#...#|#...#|####.|#...#|#...#|####.",
 'C': ".###.|#...#|#....|#....|#....|#...#|.###.", 'D': "####.|#...#|#...#|#...#|#...#|#...#|####.",
 'E': "#####|#....|#....|####.|#....|#....|#####", 'F': "#####|#....|#....|####.|#....|#....|#....",
 'G': ".###.|#...#|#....|#.###|#...#|#...#|.###.", 'H': "#...#|#...#|#...#|#####|#...#|#...#|#...#",
 'I': ".###.|..#..|..#..|..#..|..#..|..#..|.###.", 'J': "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
 'K': "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", 'L': "#....|#....|#....|#....|#....|#....|#####",
 'M': "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", 'N': "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
 'O': ".###.|#...#|#...#|#...#|#...#|#...#|.###.", 'P': "####.|#...#|#...#|####.|#....|#....|#....",
 'Q': ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", 'R': "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
 'S': ".####|#....|#....|.###.|....#|....#|####.", 'T': "#####|..#..|..#..|..#..|..#..|..#..|..#..",
 'U': "#...#|#...#|#...#|#...#|#...#|#...#|.###.", 'V': "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
 'W': "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#", 'X': "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
 'Y': "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", 'Z': "#####|....#|...#.|..#..|.#...|#....|#####",
 '0': ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", '1': "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
 '2': ".###.|#...#|....#|...#.|..#..|.#...|#####", '3': "####.|....#|....#|.###.|....#|....#|####.",
 '4': "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", '5': "#####|#....|####.|....#|....#|#...#|.###.",
 '6': ".###.|#....|#....|####.|#...#|#...#|.###.", '7': "#####|....#|...#.|..#..|.#...|.#...|.#...",
 '8': ".###.|#...#|#...#|.###.|#...#|#...#|.###.", '9': ".###.|#...#|#...#|.####|....#|....#|.###.",
 '!': "..#..|..#..|..#..|..#..|..#..|.....|..#..", '?': ".###.|#...#|....#|...#.|..#..|.....|..#..",
 '.': ".....|.....|.....|.....|.....|.##..|.##..", ',': ".....|.....|.....|.....|.##..|..#..|.#...",
 ':': ".....|.##..|.##..|.....|.##..|.##..|.....", "'": "..#..|..#..|.#...|.....|.....|.....|.....",
 '-': ".....|.....|.....|#####|.....|.....|.....", '/': "....#|...#.|...#.|..#..|.#...|.#...|#....",
 '+': ".....|..#..|..#..|#####|..#..|..#..|.....", '=': ".....|.....|#####|.....|#####|.....|.....",
 '(': "...#.|..#..|.#...|.#...|.#...|..#..|...#.", ')': ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
 '*': ".....|#.#.#|.###.|#####|.###.|#.#.#|.....", ' ': ".....|.....|.....|.....|.....|.....|.....",
 '>': "#....|.#...|..#..|...#.|..#..|.#...|#....", '<': "....#|...#.|..#..|.#...|..#..|...#.|....#",
 '_': ".....|.....|.....|.....|.....|.....|.....",
}


def glyph_rows(ch):
    """5x7 glyph -> list of 7 strings."""
    return G[ch].split('|')


def font8(ch):
    """8 bytes (pixels in cols 0..4 with 1px bearing at left, one blank row at bottom)."""
    rows = glyph_rows(ch)
    out = []
    for r in rows:
        v = 0
        for i, c in enumerate(r):
            if c == '#':
                v |= 0x80 >> (i + 1)
        out.append(v)
    out.append(0)
    return bytes(out)


def blit_text(d, text, x, y, scale, color):
    for ch in text:
        rows = glyph_rows(ch)
        for ry, r in enumerate(rows):
            for rx, c in enumerate(r):
                if c == '#':
                    col = color[ry] if isinstance(color, (list, tuple)) else color
                    d.rectangle([x + rx * scale, y + ry * scale, x + rx * scale + scale - 1, y + ry * scale + scale - 1], fill=col)
        x += 6 * scale


def text_w(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- scene geometry (shared with game code)
GROUND_Y = 154        # walker foot line
BASE_JAIL = 152
HOR = 136             # horizon
POST_X, DECK_X0, DECK_X1 = 136, 136, 191      # deck x range
DECK_TOP, DECK_BOT = 108, 113
TRAP_X0, TRAP_X1 = 144, 167
BEAM_Y0, BEAM_Y1 = 52, 59
JAIL_X0 = 192
DOOR_X0, DOOR_X1, DOOR_Y0 = 224, 239, 110
CANVAS_TOP = 60        # top of the hanged-figure sprite canvas (rope top)
HANG_X = 148           # x of hanged-figure canvas (16 wide, centered at 168)


def _new_scene_old(door_open=False, trap_open=False, title=True):
    img = Image.new('P', (256, 192), SKY)
    d = ImageDraw.Draw(img)
    # ---- sky details
    # sun
    d.ellipse([124, 14, 148, 38], fill=SUNC)
    for (rx, ry) in ((120, 26), (152, 26)):
        pass
    # clouds (white on sky)
    for (cx, cy, w) in ((200, 22, 44), (232, 40, 22)):
        h = 12
        d.rounded_rectangle([cx, cy, cx + w, cy + h], radius=6, fill=WHITE)
        d.ellipse([cx + 8, cy - 7, cx + 8 + 18, cy + 8], fill=WHITE)
    # distant cactus (left of gallows)
    d.rectangle([114, 106, 117, HOR + 4], fill=GRASS_DK)
    d.rectangle([112, 114, 113, 117], fill=GRASS_DK)
    d.rectangle([112, 110, 112, 117], fill=GRASS_DK)
    d.rectangle([118, 118, 119, 121], fill=GRASS_DK)
    d.rectangle([119, 112, 119, 121], fill=GRASS_DK)
    # ---- ground
    d.rectangle([112, HOR, 255, 151], fill=GRASS)
    d.rectangle([112, 152, 255, 191], fill=TAN)
    # grass tufts (light green) away from the gallows posts
    for x in range(114, 118, 6):
        d.line([x, 142, x, 144], fill=GRASS_LT)
    for x in range(244, 255, 5):
        d.line([x, 143, x, 145], fill=GRASS_LT)
    # dirt speckles (brown)
    import random
    rnd = random.Random(99)
    for _ in range(46):
        x = rnd.randrange(112, 255)
        y = rnd.randrange(160, 190)
        d.line([x, y, x + 1, y], fill=BROWN)
    # ---- jail building (x 192..255), wall tan with brown plank lines
    d.rectangle([JAIL_X0, 96, 255, BASE_JAIL - 1], fill=TAN)
    for x in range(JAIL_X0 + 8, 256, 8):
        d.line([x, 96, x, BASE_JAIL - 1], fill=BROWN)
    d.rectangle([JAIL_X0, 88, 255, 95], fill=BROWN)          # roof strip
    d.rectangle([JAIL_X0, 84, 255, 87], fill=BROWN)
    # sign JAIL (brown board, tan letters)
    d.rectangle([200, 98, 247, 114], fill=BROWN)
    blit_text(d, "JAIL", 203, 100, 2, TAN)
    # barred window (brown hole with tan bars)
    d.rectangle([200, 120, 215, 140], fill=BROWN)
    for bx in (203, 207, 211):
        d.rectangle([bx, 120, bx + 1, 140], fill=TAN)
    d.rectangle([200, 128, 215, 129], fill=TAN)
    # door
    if door_open:
        d.rectangle([DOOR_X0, DOOR_Y0, DOOR_X1, BASE_JAIL - 1], fill=BROWN)
        d.rectangle([DOOR_X0, DOOR_Y0, DOOR_X0 + 1, BASE_JAIL - 1], fill=TAN)
    else:
        d.rectangle([DOOR_X0, DOOR_Y0, DOOR_X1, BASE_JAIL - 1], fill=BROWN)
        for x in (DOOR_X0 + 4, DOOR_X0 + 8, DOOR_X0 + 12):
            d.line([x, DOOR_Y0, x, BASE_JAIL - 1], fill=TAN)
        d.rectangle([DOOR_X0 + 12, 138, DOOR_X0 + 14, 140], fill=TAN)
    # ---- gallows on a raised plank platform (perspective), in front of the jail
    # legs (behind the fascia)
    for (x0, x1, y1) in ((128, 135, 158), (140, 143, 150), (182, 185, 150), (186, 195, 158)):
        d.rectangle([x0, 115, x1, y1], fill=BROWN)
    # top surface: trapezoid, narrower at the back; plank lines are whole dark rows
    for y in range(94, 109):
        t = (y - 94) / 14.0
        xl = int(round(142 - 20 * t))
        xr = int(round(188 + 11 * t))
        col = DKWOOD if y in (96, 99, 102, 106) else BROWN
        d.line([xl, y, xr, y], fill=col)
    # front fascia
    d.rectangle([122, 109, 199, 114], fill=DKWOOD)
    # main post with gusset base, beam and diagonal brace
    d.rectangle([134, 52, 141, 93], fill=BROWN)
    for i in range(0, 9):                                # gusset (widens toward the deck)
        d.line([134 - i // 2, 85 + i, 141 + i // 2, 85 + i], fill=BROWN)
    d.rectangle([134, BEAM_Y0, 175, BEAM_Y1], fill=BROWN)
    d.point([134, BEAM_Y0], fill=SKY)                    # rounded top corner
    d.point([135, BEAM_Y0], fill=SKY)
    d.point([134, BEAM_Y0 + 1], fill=SKY)
    for i in range(0, 17):                               # brace
        d.line([142 + i, 76 - i, 142 + i + 3, 76 - i], fill=BROWN)
    # trapdoor box: tan top face, dark front face
    d.rectangle([TRAP_X0, 100, TRAP_X1, 106], fill=DKWOOD)
    d.rectangle([TRAP_X0, 107, TRAP_X1, 109], fill=DKWOOD)
    if trap_open:
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X1 - 1, 109], fill=BLACK)
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X0 + 3, 109], fill=DKWOOD)
    else:
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X1 - 1, 106], fill=TAN)
    # ---- panel (left) and rail
    d.rectangle([0, 0, 103, 191], fill=PANEL_BG)
    d.rectangle([104, 0, 111, 191], fill=TAN)             # solid wooden post between scene and panel
    d.line([104, 0, 104, 191], fill=DKWOOD)
    d.line([111, 0, 111, 191], fill=DKWOOD)
    for gy in range(0, 192, 24):                          # long grain streaks
        d.line([107, gy + 3, 107, gy + 17], fill=DKWOOD)
        d.line([109, gy + 12, 109, gy + 21], fill=DKWOOD)
    for ky in (30, 94, 150):                              # knots
        d.rectangle([106, ky, 108, ky + 2], fill=DKWOOD)
    if title:
        # big title art in the panel
        t1, t2 = "TEXAS", "HANGMAN"
        x1 = (104 - text_w(t1, 3)) // 2
        d.rectangle([x1 - 3, 7, x1 + text_w(t1, 3) + 3, 33], fill=NAVY)
        blit_text(d, t1, x1, 10, 3, SUNC)
        x2 = (104 - text_w(t2, 2)) // 2
        d.rectangle([x2 - 3, 38, x2 + text_w(t2, 2) + 3, 56], fill=NAVY)
        blit_text(d, t2, x2, 42, 2, WHITE)
    return img


PRIO = {GRASS_LT: 1, SKY_DEEP: 1, GRAY: 4, GRASS_DK: 3, SUNC: 4, GRASS: 4, SKY: 4, TAN: 5, WHITE: 5, DKWOOD: 6, BROWN: 7, BLACK: 8}


def repair(img):
    """make every 8x1 segment hold at most two colours by dropping the least important decoration."""
    px = img.load()
    n = 0
    for y in range(192):
        for c0 in range(0, 256, 8):
            seg = [px[c0 + b, y] for b in range(8)]
            cols = set(seg)
            while len(cols) > 2:
                cnt = {c: seg.count(c) for c in cols}
                drop = min(cols, key=lambda c: (PRIO.get(c, 5), cnt[c]))
                rest = [c for c in cols if c != drop]
                keep = max(rest, key=lambda c: cnt[c])
                for b in range(8):
                    if seg[b] == drop:
                        seg[b] = keep
                        px[c0 + b, y] = keep
                        n += 1
                cols = set(seg)
    return n


def _blitp(d, text, x, y, scale, color, pitch):
    for ch in text:
        for ry, r in enumerate(glyph_rows(ch)):
            for rx, c in enumerate(r):
                if c == '#':
                    col = color[ry] if isinstance(color, (list, tuple)) else color
                    d.rectangle([x + rx * scale, y + ry * scale, x + rx * scale + scale - 1, y + ry * scale + scale - 1], fill=col)
        x += pitch


def draw_logo(img, ext=BLACK, d1=2, d2=1):
    """pseudo-3D logo: letters with a black extrusion, cleaned so no 8px segment holds three colours."""
    d = ImageDraw.Draw(img)
    p1, p2 = 19, 13
    w1 = 4 * p1 + 15 + d1
    x1 = (104 - w1) // 2
    d.rectangle([x1 - 3, 4, x1 + w1 + 3, 4 + 21 + d1 + 8], fill=NAVY)
    for k in range(d1, 0, -1):
        _blitp(d, "TEXAS", x1 + k, 7 + k, 3, ext, p1)
    _blitp(d, "TEXAS", x1, 7, 3, [SUNC, SUNC, SUNC, GRASS_LT, GRASS_LT, RED, RED], p1)
    w2 = 6 * p2 + 10 + d2
    x2 = (104 - w2) // 2
    y2 = 44
    d.rectangle([x2 - 3, y2 - 3, x2 + w2 + 3, y2 + 14 + d2 + 2], fill=NAVY)
    for k in range(d2, 0, -1):
        _blitp(d, "HANGMAN", x2 + k, y2 + k, 2, ext, p2)
    _blitp(d, "HANGMAN", x2, y2, 2, [SUNC, SUNC, SUNC, GRASS_LT, GRASS_LT, GRASS_LT, RED], p2)
    px = img.load()
    for y in range(0, 72):
        for c0 in range(0, 104, 8):
            seg = [px[c0 + b, y] for b in range(8)]
            if len(set(seg)) > 2 and ext in seg:
                keep = [c for c in set(seg) if c != ext]
                for b in range(8):
                    if seg[b] == ext:
                        cand = seg[b - 1] if b > 0 and seg[b - 1] != ext else (seg[b + 1] if b < 7 and seg[b + 1] != ext else keep[0])
                        px[c0 + b, y] = cand
                        seg[b] = cand


NO_CLOUDS = False   # True for the tile-layer-2 build (clouds come from the F18A second tile layer)
CX = 311  # mirror: x' = CX - x  (gallows centre 155.5)


def draw_audience(d):
    """silhouetted townsfolk watching from the bottom edge: heads and shoulders, each with a different hat"""
    K = BLACK
    def bust(cx, top, sh=8, hw=4):
        d.ellipse([cx - hw, top, cx + hw, top + 2 * hw + 2], fill=K)             # head
        d.rectangle([cx - 2, top + 2 * hw, cx + 1, top + 2 * hw + 5], fill=K)    # neck
        sy = top + 2 * hw + 4
        d.polygon([(cx - 2, sy), (cx + 1, sy), (cx + sh, sy + 5), (cx + sh, 191), (cx - sh, 191), (cx - sh, sy + 5)], fill=K)
    def cowboy(cx, top):
        bust(cx, top + 6)
        d.ellipse([cx - 8, top + 5, cx + 7, top + 8], fill=K)           # brim
        d.rectangle([cx - 4, top, cx + 3, top + 6], fill=K)             # crown
        d.point((cx - 1, top), fill=SKY); d.point((cx, top), fill=SKY)  # dent
    def bowler(cx, top):
        bust(cx, top + 6)
        d.ellipse([cx - 5, top, cx + 4, top + 9], fill=K)
        d.rectangle([cx - 7, top + 7, cx + 6, top + 8], fill=K)
    def topper(cx, top):
        bust(cx, top + 12)
        d.rectangle([cx - 4, top, cx + 3, top + 12], fill=K)
        d.rectangle([cx - 7, top + 11, cx + 6, top + 12], fill=K)
    def bare(cx, top):
        bust(cx, top, sh=8, hw=4)
    def bun(cx, top):
        bust(cx, top + 3, sh=7, hw=4)
        d.ellipse([cx - 3, top - 1, cx + 2, top + 4], fill=K)           # hair bun
        d.rectangle([cx - 5, top + 5, cx - 5, top + 13], fill=K)        # hair at the sides
        d.rectangle([cx + 4, top + 5, cx + 4, top + 13], fill=K)
    def cap(cx, top):
        bust(cx, top + 4)
        d.ellipse([cx - 6, top, cx + 5, top + 6], fill=K)
        d.rectangle([cx + 3, top + 5, cx + 8, top + 6], fill=K)         # peak
    def sombrero(cx, top):
        bust(cx, top + 8)
        d.ellipse([cx - 11, top + 7, cx + 10, top + 10], fill=K)
        d.polygon([(cx - 4, top + 8), (cx - 1, top), (cx, top), (cx + 3, top + 8)], fill=K)
    def kid(cx, top):
        bust(cx, top + 6, sh=6, hw=3)
        d.ellipse([cx - 6, top + 5, cx + 5, top + 7], fill=K)
        d.rectangle([cx - 3, top, cx + 2, top + 6], fill=K)
    people = [(cowboy, 161), (bun, 168), (bowler, 164), (kid, 172), (topper, 158), (bare, 169),
              (sombrero, 160), (cap, 166), (cowboy, 163)]
    for i, (fn, top) in enumerate(people):
        fn(120 + i * 16, top)


def _new_scene_raw(door_open=False, trap_open=False, title=True):
    import random
    rnd = random.Random(2026)
    img = Image.new('P', (256, 192), SKY)
    d = ImageDraw.Draw(img)
    px = img.load()
    # ---- sky: deeper blue at the top, dithered into the light sky
    for y in range(0, 14):
        for x in range(112, 256):
            if y < 4 or (y < 8 and (x + y) % 2 == 0) or (y < 11 and (x % 2 == 0 and y % 2 == 0)) or (y < 14 and x % 4 == 0 and y % 2 == 0):
                px[x, y] = SKY_DEEP
    # sun
    d.ellipse([120, -3, 144, 21], fill=SUNC)
    if not NO_CLOUDS:
        # clouds: white body, grey under-shadow row
        for (cx, cy, w) in ((200, 24, 44), (232, 42, 22)):
            h = 12
            d.rounded_rectangle([cx, cy, cx + w, cy + h], radius=6, fill=WHITE)
            d.ellipse([cx + 8, cy - 7, cx + 8 + 18, cy + 8], fill=WHITE)
            d.line([cx + 5, cy + h, cx + w - 5, cy + h], fill=GRAY)
        d.line([160, 36, 180, 36], fill=WHITE)
        d.rounded_rectangle([158, 34, 184, 44], radius=5, fill=WHITE)
        d.line([163, 44, 179, 44], fill=GRAY)
    # ---- distant hills (flat tops where legs stand) behind everything
    hills = [(112, 130), (120, 126), (128, 126), (136, 124), (144, 122), (152, 122), (160, 124), (168, 126), (176, 126), (184, 128)]
    for (x0, top) in hills:
        d.rectangle([x0, top, x0 + 7, HOR - 1], fill=GRASS_DK)
    # ---- ground
    d.rectangle([112, HOR, 255, 151], fill=GRASS)
    d.rectangle([112, 152, 255, 191], fill=TAN)
    # grass shading bands (dithered) and tufts
    for y in range(HOR, 152):
        for x in range(112, 256):
            if y >= 146 and (x * 7 + y * 3) % 5 == 0:
                px[x, y] = GRASS_DK
    for _ in range(26):
        x = rnd.randrange(112, 250); y = rnd.randrange(139, 150)
        d.line([x, y, x, y - 2], fill=GRASS_DK)
        d.line([x + 2, y, x + 2, y - 1], fill=GRASS_DK)
    # dirt: dithered lighter tan toward the horizon, pebbles and cracks
    for y in range(152, 192):
        for x in range(112, 256):
            if y < 158 and (x + y) % 2 == 0:
                px[x, y] = WHITE if False else TAN
    for _ in range(60):
        x = rnd.randrange(112, 254); y = rnd.randrange(153, 162)
        d.line([x, y, x + 1, y], fill=BROWN)
    # small cactus between gallows and jail
    d.rectangle([186, 118, 189, 144], fill=GRASS_DK)
    d.rectangle([183, 126, 185, 128], fill=GRASS_DK)
    d.rectangle([183, 122, 184, 128], fill=GRASS_DK)
    d.rectangle([190, 130, 191, 132], fill=GRASS_DK)
    # ---- jail building (x 192..255), taller, slate-grey siding so it stands apart from the tan dirt
    WALL_TOP = 82
    d.rectangle([JAIL_X0, WALL_TOP, 255, BASE_JAIL - 1], fill=GRAY)
    for x in range(JAIL_X0 + 8, 256, 8):
        d.line([x, WALL_TOP, x, BASE_JAIL - 1], fill=BROWN)
    for _ in range(46):                                   # wood-grain flecks
        x = rnd.randrange(JAIL_X0 + 1, 255); y = rnd.randrange(WALL_TOP + 2, 150)
        if x % 8 not in (0, 7):
            px[x, y] = BROWN
    d.rectangle([JAIL_X0 - 2, 76, 255, 81], fill=BROWN)    # roof edge
    d.rectangle([JAIL_X0, 70, 255, 75], fill=BROWN)
    for y in (72, 75):                                    # shingle rows
        d.line([JAIL_X0, y, 255, y], fill=DKWOOD)
    d.line([JAIL_X0 - 2, 78, 255, 78], fill=DKWOOD)
    for y, off in ((71, 0), (74, 4), (77, 0)):
        for x in range(JAIL_X0 + off, 256, 8):
            px[x, y] = DKWOOD
    d.line([JAIL_X0 - 2, 82, 255, 82], fill=DKWOOD)       # eave shadow
    # sign
    d.rectangle([200, 86, 247, 102], fill=BROWN)
    blit_text(d, "JAIL", 203, 88, 2, TAN)
    # barred window with black interior and sill
    d.rectangle([200, 112, 215, 132], fill=BLACK)
    for bx in (203, 207, 211):
        d.rectangle([bx, 112, bx + 1, 132], fill=TAN)
    d.rectangle([200, 120, 215, 121], fill=TAN)
    d.rectangle([199, 133, 216, 134], fill=BROWN)
    # door (tall enough for the hangman) with planks, hinges, handle
    d.rectangle([DOOR_X0, DOOR_Y0, DOOR_X1, BASE_JAIL - 1], fill=BROWN)
    if door_open:
        d.rectangle([DOOR_X0, DOOR_Y0, DOOR_X0 + 1, BASE_JAIL - 1], fill=TAN)
        d.rectangle([DOOR_X0 + 2, DOOR_Y0, DOOR_X1, BASE_JAIL - 1], fill=BLACK)
    else:
        for x in (DOOR_X0 + 4, DOOR_X0 + 8, DOOR_X0 + 12):
            d.line([x, DOOR_Y0, x, BASE_JAIL - 1], fill=TAN)
        d.rectangle([DOOR_X0 + 12, 134, DOOR_X0 + 14, 136], fill=TAN)
    # lantern beside the door
    d.rectangle([242, 116, 245, 118], fill=SUNC)
    d.line([243, 110, 243, 115], fill=BROWN)
    # step
    d.rectangle([DOOR_X0 - 2, BASE_JAIL - 2, DOOR_X1 + 2, BASE_JAIL + 1], fill=BROWN)
    # barrel by the jail
    d.rectangle([248, 140, 255, 151], fill=BROWN)
    for y in (142, 148):
        d.line([248, y, 255, y], fill=DKWOOD)
    # ---- gallows: symmetric H-frame on a raised plank platform (centre x = 147.5)
    def mx(x0, x1):
        return [x0, CX - x1], [x1, CX - x0]
    for (x0, x1, y1) in ((118, 127, 158), (142, 145, 150)):         # legs, mirrored
        for (a, b) in ((x0, x1), (CX - x1, CX - x0)):
            d.rectangle([a, 115, b, y1], fill=BROWN)
            d.line([a, 150 if y1 == 150 else 156, b, 150 if y1 == 150 else 156], fill=DKWOOD) if False else None
    for y in range(94, 109):
        t = (y - 94) / 14.0
        xl = int(round(136 - 22 * t))
        xr = CX - xl
        col = DKWOOD if y in (96, 99, 102, 106) else BROWN
        d.line([xl, y, xr, y], fill=col)
    d.rectangle([112, 109, CX - 112, 114], fill=DKWOOD)
    # single post on the left of the deck (fully on the platform), beam reaching over the trapdoor
    PX0, PX1, BX1 = 134, 141, 159
    d.rectangle([PX0, 52, PX1, 97], fill=BROWN)
    for i in range(0, 9):
        d.line([PX0 - i // 2, 90 + i, PX1 + i // 2, 90 + i], fill=BROWN)
    d.rectangle([PX0, BEAM_Y0, BX1, BEAM_Y1], fill=BROWN)
    for (x, y) in ((PX0, BEAM_Y0), (PX0 + 1, BEAM_Y0), (PX0, BEAM_Y0 + 1), (BX1, BEAM_Y0), (BX1 - 1, BEAM_Y0), (BX1, BEAM_Y0 + 1),
                   (BX1, BEAM_Y1), (BX1 - 1, BEAM_Y1)):
        px[x, y] = SKY
    d.line([PX0, BEAM_Y1 + 1, BX1 - 1, BEAM_Y1 + 1], fill=DKWOOD)       # beam underside shadow
    # trapdoor box (x 136..159, aligned to 8)
    d.rectangle([TRAP_X0, 100, TRAP_X1, 106], fill=DKWOOD)
    d.rectangle([TRAP_X0, 107, TRAP_X1, 109], fill=DKWOOD)
    if trap_open:
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X1 - 1, 109], fill=BLACK)
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X0 + 4, 109], fill=DKWOOD)
    else:
        d.rectangle([TRAP_X0 + 1, 101, TRAP_X1 - 1, 106], fill=TAN)
    draw_audience(d)
    # ---- panel and rail
    d.rectangle([0, 0, 103, 191], fill=PANEL_BG)
    d.rectangle([104, 0, 111, 191], fill=TAN)             # solid wooden post between scene and panel
    d.line([104, 0, 104, 191], fill=DKWOOD)
    d.line([111, 0, 111, 191], fill=DKWOOD)
    for gy in range(0, 192, 24):                          # long grain streaks
        d.line([107, gy + 3, 107, gy + 17], fill=DKWOOD)
        d.line([109, gy + 12, 109, gy + 21], fill=DKWOOD)
    for ky in (30, 94, 150):                              # knots
        d.rectangle([106, ky, 108, ky + 2], fill=DKWOOD)
    if title:
        draw_logo(img)
    global LAST_REPAIRS
    LAST_REPAIRS = repair(img)
    return img


def new_scene(*a, **k):
    """panel on the RIGHT: scene (cols 14-31) -> cols 0-17, rail (col 13) -> col 18, panel (cols 0-12) -> cols 19-31."""
    im = _new_scene_raw(*a, **k)
    out = im.copy()
    out.paste(im.crop((112, 0, 256, 192)), (0, 0))
    out.paste(im.crop((104, 0, 112, 192)), (144, 0))
    out.paste(im.crop((0, 0, 104, 192)), (152, 0))
    return out


def to_gm2(img):
    """P-mode 256x192 -> (pattern table bytes, color table bytes), 8x1 two-color segments."""
    px = img.load()
    pat = bytearray(6144)
    col = bytearray(6144)
    pal = tmsemu.TI_PALETTE

    def dist(a, b):
        return sum((x - y) ** 2 for x, y in zip(pal[a], pal[b]))

    for row in range(24):
        for c in range(32):
            for ln in range(8):
                y = row * 8 + ln
                seg = [px[c * 8 + b, y] for b in range(8)]
                cnt = {}
                for v in seg:
                    cnt[v] = cnt.get(v, 0) + 1
                order = sorted(cnt, key=lambda k: (-cnt[k], k))
                bg = order[0]
                fg = order[1] if len(order) > 1 else order[0]
                bits = 0
                for b, v in enumerate(seg):
                    if v == fg and fg != bg:
                        is_fg = True
                    elif v == bg:
                        is_fg = False
                    else:
                        is_fg = dist(v, fg) < dist(v, bg)
                    if is_fg and fg != bg:
                        bits |= 0x80 >> b
                a = row * 256 + c * 8 + ln
                pat[a] = bits
                col[a] = (fg << 4) | bg
    return bytes(pat), bytes(col)


def clash_report(img):
    px = img.load()
    bad = []
    for row in range(24):
        for c in range(32):
            for ln in range(8):
                y = row * 8 + ln
                seg = {px[c * 8 + b, y] for b in range(8)}
                if len(seg) > 2:
                    bad.append((c * 8, y, sorted(seg)))
    return bad


def tile_diff(base_pc, new_pc):
    """list of (addr, pat8, col8) for 8-byte tiles that differ."""
    bp, bc = base_pc
    np_, nc = new_pc
    out = []
    for row in range(24):
        for c in range(32):
            a = row * 256 + c * 8
            if bp[a:a + 8] != np_[a:a + 8] or bc[a:a + 8] != nc[a:a + 8]:
                out.append((a, np_[a:a + 8], nc[a:a + 8]))
    return out


# ---------------------------------------------------------------- sprite figures
def blank():
    return Image.new('P', (16, 48), 0)


def outline_pass(img):
    """add black (1) outline on transparent pixels touching painted ones (4-neighbourhood)."""
    px = img.load()
    w, h = img.size
    add = []
    for y in range(h):
        for x in range(w):
            if px[x, y] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny] not in (0, BLACK):
                        add.append((x, y))
                        break
    for p in add:
        px[p] = BLACK


# layer slot colors per block for the HANGED figure and the WALKER
HANG_LAYERS = [[BLACK, BROWN, SKIN], [BLACK, SKIN, BROWN, RED], [BLACK, NAVY, BROWN]]
WALK_LAYERS = [[BLACK, BROWN, SKIN, RED], [BLACK, SKIN, RED, NAVY], [BLACK, RED, NAVY, BROWN]]


def head(d, cx, cy, face=True, hat=False):
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=SKIN)


def hanged_stage(k, swing=0):
    """k = 0 (plain swinging noose), 1..8 (parts) -> 16x48 P image (0=transparent).
    swing = pixel displacement of the loop end (rope top stays fixed under the beam)."""
    img = blank()
    d = ImageDraw.Draw(img)
    d.rectangle([7, 0, 8, 7], fill=BROWN)
    if k >= 1:
        d.rectangle([6, 2, 9, 8], fill=BROWN)           # hangman's coil
        for yy in (3, 5, 7):
            d.line([6, yy, 9, yy], fill=BLACK)
    d.ellipse([2, 8, 13, 25], outline=BROWN, width=1)
    d.ellipse([3, 9, 12, 24], outline=BROWN, width=1)
    if k >= 2:   # head with a black hat, inside the noose
        d.ellipse([4, 9, 11, 17], fill=SKIN)
        img.putpixel((6, 12), BLACK)
        img.putpixel((9, 12), BLACK)
        d.line([6, 15, 9, 15], fill=BLACK)
        d.rectangle([5, 4, 10, 6], fill=BLACK)          # crown (same shape as the walker's hat)
        d.line([5, 6, 10, 6], fill=BROWN)               # band
        d.rectangle([3, 7, 12, 8], fill=BLACK)          # brim
    if k >= 3:   # neck
        d.rectangle([7, 18, 8, 23], fill=SKIN)
    if k >= 4:   # torso (shirt)
        d.rectangle([4, 22, 11, 31], fill=RED)
    if k >= 5:
        d.rectangle([1, 23, 2, 31], fill=RED)
    if k >= 6:
        d.rectangle([13, 23, 14, 31], fill=RED)
    if k >= 7:
        d.rectangle([4, 32, 7, 44], fill=NAVY)
        d.rectangle([3, 45, 7, 47], fill=BROWN)
    if k >= 8:
        d.rectangle([8, 32, 11, 44], fill=NAVY)
        d.rectangle([8, 45, 12, 47], fill=BROWN)
    outline_pass(img)
    if swing:
        src = img.copy()
        img = blank()
        for y in range(48):
            dx = int(round(swing * min(y, 26) / 26.0))
            row = src.crop((0, y, 16, y + 1))
            img.paste(row, (dx, y))
    return img


def walker_frame(name):
    """16x48 canvas, figure stands on row 47. frames: front, r1, r2, l1, l2, wave1, wave2"""
    img = blank()
    d = ImageDraw.Draw(img)
    px = img.load()

    def body(legs):
        # hat
        d.rectangle([3, 13, 12, 14], fill=BLACK)
        d.rectangle([5, 10, 10, 12], fill=BLACK)
        d.line([5, 12, 10, 12], fill=BROWN)          # hat band
        # head
        d.rectangle([5, 15, 10, 22], fill=SKIN)
        img.putpixel((6, 17), BLACK)
        img.putpixel((9, 17), BLACK)
        d.line([7, 20, 8, 20], fill=BLACK)
        # torso
        d.rectangle([4, 23, 11, 34], fill=RED)
        for yy in (26, 29):                          # buttons
            d.point([7, yy], fill=BLACK)
        d.line([4, 33, 11, 33], fill=BLACK)          # belt

    body(None)
    if name == 'front':
        d.rectangle([1, 24, 2, 34], fill=RED)
        d.rectangle([13, 24, 14, 34], fill=RED)
        d.rectangle([4, 35, 7, 44], fill=NAVY)
        d.rectangle([8, 35, 11, 44], fill=NAVY)
        d.rectangle([3, 45, 7, 47], fill=BROWN)
        d.rectangle([8, 45, 12, 47], fill=BROWN)
    elif name in ('r1', 'r2', 'l1', 'l2'):
        step = name[1] == '1'
        if step:
            d.rectangle([2, 24, 3, 33], fill=RED)
            d.line([4, 24, 4, 33], fill=BLACK)
        else:
            d.rectangle([12, 24, 13, 33], fill=RED)
            d.line([11, 24, 11, 33], fill=BLACK)
        if step:
            d.rectangle([4, 35, 7, 44], fill=NAVY)
            d.rectangle([8, 35, 11, 41], fill=NAVY)
            d.rectangle([3, 45, 8, 47], fill=BROWN)
            d.rectangle([9, 42, 12, 43], fill=BROWN)
        else:
            d.rectangle([8, 35, 11, 44], fill=NAVY)
            d.rectangle([4, 35, 7, 41], fill=NAVY)
            d.rectangle([7, 45, 12, 47], fill=BROWN)
            d.rectangle([3, 42, 6, 43], fill=BROWN)
        if name[0] == 'l':
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
    else:  # waving
        d.rectangle([13, 24, 14, 34], fill=RED)
        d.rectangle([4, 35, 7, 44], fill=NAVY)
        d.rectangle([8, 35, 11, 44], fill=NAVY)
        d.rectangle([3, 45, 7, 47], fill=BROWN)
        d.rectangle([8, 45, 12, 47], fill=BROWN)
        if name == 'wave1':
            d.rectangle([1, 12, 3, 24], fill=RED)       # raised arm, left
            d.rectangle([2, 10, 3, 11], fill=SKIN)
        else:
            d.rectangle([0, 18, 3, 24], fill=RED)
            d.rectangle([0, 15, 1, 17], fill=SKIN)
    d2 = img
    outline_pass(d2)
    return d2


def img_to_blocks(img, layers):
    """split 16x48 image into 3 blocks, each with its layer list -> list of 32-byte patterns (in slot order).
    Raises if a block uses a color that has no layer slot."""
    px = img.load()
    out = []
    for b in range(3):
        used = set()
        for y in range(b * 16, b * 16 + 16):
            for x in range(16):
                if px[x, y]:
                    used.add(px[x, y])
        missing = used - set(layers[b])
        if missing:
            raise ValueError('block %d uses colors %s without a layer slot' % (b, missing))
        for colr in layers[b]:
            pat = bytearray(32)
            for y in range(16):
                for x in range(16):
                    if px[x, b * 16 + y] == colr:
                        q = (0 if x < 8 else 16) + (0 if y < 8 else 8)
                        pat[q + (y & 7)] |= 0x80 >> (x & 7)
            out.append(bytes(pat))
    return out


def rle(data):
    """RLE: control c<0x80 -> literal run of c+1 bytes follow; c>=0x80 -> repeat next byte (c&0x7F)+2 times."""
    out = bytearray()
    i, n = 0, len(data)
    lit = bytearray()

    def flush():
        while lit:
            chunk = lit[:128]
            del lit[:128]
            out.append(len(chunk) - 1)
            out.extend(chunk)

    while i < n:
        j = i
        while j < n and data[j] == data[i] and j - i < 129:
            j += 1
        run = j - i
        if run >= 3:
            flush()
            out.append(0x80 | (run - 2))
            out.append(data[i])
            i = j
        else:
            lit.append(data[i])
            i += 1
    flush()
    return bytes(out)


def unrle(blob):
    out = bytearray()
    i = 0
    while i < len(blob):
        c = blob[i]
        i += 1
        if c & 0x80:
            out += bytes([blob[i]]) * ((c & 0x7F) + 2)
            i += 1
        else:
            out += blob[i:i + c + 1]
            i += c + 1
    return bytes(out)


if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/txh/build', exist_ok=True)
    base = new_scene()
    bad = clash_report(base)
    print('scene colour clashes (8px segments with >2 colours):', len(bad))
    for b in bad[:12]:
        print('  ', b)
    pc = to_gm2(base)
    print('rle sizes pat/col:', len(rle(pc[0])), len(rle(pc[1])))
    # preview with default palette
    prev = base.copy()
    flat = []
    for c in tmsemu.TI_PALETTE:
        flat += list(c)
    prev.putpalette(flat + [0] * (768 - len(flat)))
    prev.resize((768, 576), Image.NEAREST).convert('RGB').save('/home/claude/txh/build/scene_src.png')


# ------------------------------------------------------------ tile layer 2 clouds (F18A / Pico9918)
CLW = 40          # width (tiles) of the cyclic cloud strip
CL_ROWS = (3, 4, 5)   # screen tile rows (y 16..39) that hold the clouds
CL_C0, CL_C1 = 0, 17  # screen columns whose tile slots are re-used for cloud patterns


def cloud_rows():
    """cyclic cloud strip, 24 rows x 54 bytes (40 bytes of 1-bit pixels + 14 bytes of wrap-around copy)"""
    im = Image.new('P', (CLW * 8, 24), 0)
    d = ImageDraw.Draw(im)
    def cloud(x, y, w, h):
        d.rounded_rectangle([x, y + 7, x + w, y + 7 + h], radius=5, fill=1)
        d.ellipse([x + 6, y + 1, x + 6 + w // 2, y + 14], fill=1)
        d.ellipse([x + w // 2, y + 3, x + w // 2 + w // 3, y + 14], fill=1)
    cloud(30, 1, 46, 11)
    cloud(150, 8, 24, 7)
    cloud(220, 2, 36, 10)
    px = im.load()
    out = bytearray()
    for y in range(24):
        row = bytearray(CLW)
        for x in range(CLW * 8):
            if px[x, y]:
                row[x >> 3] |= 0x80 >> (x & 7)
        out += row + row[:14]
    return bytes(out)
