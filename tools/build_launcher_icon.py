"""
Generates a crisp 32x32 pixel-art Arkanoid launcher icon (plus 4x preview)
for the floating draggable <dicefest-arkanoid> widget button.

Visual design:
- Dark-indigo rounded arcade screen medallion with glowing purple/gold bevel border
- Top: 3 rows of colorful beveled pixel bricks (cyan, amber, crimson, purple+gold D20 brick!)
- Center: bright pixel D20 die flying upward with a subtle pixel motion trail
- Bottom: crisp metallic purple-silver Arkanoid paddle catching/launching the die
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "ui"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUTLINE = (15, 11, 30, 255)
BG_TOP = (24, 18, 54, 255)
BG_MID = (32, 23, 72, 255)
BG_BOT = (19, 14, 42, 255)
GRID_COL = (45, 34, 96, 255)

FRAME_OUT = (16, 12, 32, 255)
FRAME_GOLD = (250, 204, 21, 255)
FRAME_GOLD_HI = (254, 240, 138, 255)
FRAME_GOLD_DK = (180, 118, 12, 255)
FRAME_PURP = (139, 92, 246, 255)

# Brick palettes (fill, hi, dk)
BR_CYAN = ((56, 189, 248, 255), (186, 230, 253, 255), (3, 105, 161, 255))
BR_AMBER = ((245, 158, 11, 255), (253, 230, 138, 255), (180, 83, 9, 255))
BR_RED = ((244, 63, 94, 255), (254, 205, 211, 255), (159, 18, 57, 255))
BR_D20 = ((139, 92, 246, 255), (253, 224, 71, 255), (76, 29, 149, 255))
BR_GREEN = ((22, 163, 74, 255), (134, 239, 172, 255), (20, 83, 45, 255))

# Paddle palette
PAD_CAP = (232, 224, 255, 255)
PAD_CAP_S = (138, 116, 218, 255)
PAD_HI = (210, 198, 255, 255)
PAD_MID = (139, 92, 246, 255)
PAD_DK = (74, 46, 156, 255)

# D20 ball palette
D20_HI = (243, 232, 255, 255)
D20_MID = (167, 139, 250, 255)
D20_DK = (91, 33, 182, 255)
D20_EDGE = (250, 204, 21, 255)


def set_px(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def draw_brick(px, x0, y0, w, h, pal, gold_border=False):
    fill, hi, dk = pal
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y == y0:
                set_px(px, x, y, hi)
            elif y == y0 + h - 1:
                set_px(px, x, y, dk)
            elif x == x0:
                set_px(px, x, y, hi)
            elif x == x0 + w - 1:
                set_px(px, x, y, dk)
            else:
                set_px(px, x, y, fill)
    if gold_border:
        # Subtle gold center glint for D20 brick
        set_px(px, x0 + w // 2, y0 + 1, FRAME_GOLD_HI)
        set_px(px, x0 + w // 2 - 1, y0 + 1, FRAME_GOLD)


def build_icon():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()

    # 1. Rounded 32x32 arcade badge background (corner radius 5px)
    def in_rounded(x, y, pad=0):
        x0, y0, x1, y1 = pad, pad, 31 - pad, 31 - pad
        if x < x0 or x > x1 or y < y0 or y > y1:
            return False
        r = 5 - pad * 0.5
        dx = max(x0 + r - x, 0, x - (x1 - r))
        dy = max(y0 + r - y, 0, y - (y1 - r))
        return dx * dx + dy * dy <= r * r + 0.35

    for y in range(32):
        for x in range(32):
            if not in_rounded(x, y, 0):
                continue
            if not in_rounded(x, y, 1):
                px[x, y] = FRAME_OUT
            elif not in_rounded(x, y, 2):
                # Gold-top to purple-bottom pixel bevel frame
                if y <= 10:
                    px[x, y] = FRAME_GOLD_HI if (x + y < 22) else FRAME_GOLD
                elif y <= 20:
                    px[x, y] = FRAME_PURP
                else:
                    px[x, y] = FRAME_GOLD_DK if (x < 6 or x > 25) else (98, 66, 204, 255)
            elif not in_rounded(x, y, 3):
                px[x, y] = FRAME_OUT
            else:
                # Subtle banded arcade backdrop + faint grid
                bg = BG_TOP if y < 12 else (BG_MID if y < 22 else BG_BOT)
                if (x % 6 == 0 or y % 6 == 0) and y > 13:
                    bg = GRID_COL
                px[x, y] = bg

    # 2. Top colorful Arkanoid bricks (inside x=4..27, y=5..13)
    # Row 1 (y=5..7): 4 bricks (5px wide + 1px gap -> 4*5 + 3 = 23px: x=4..26 -> center x=4..27 with 5px/6px)
    # Let's use 4 bricks of 5px with 1px gap: x = 5, 11, 17, 23 (total 5..27 -> centered!)
    draw_brick(px, 5, 5, 5, 3, BR_RED)
    draw_brick(px, 11, 5, 5, 3, BR_AMBER)
    draw_brick(px, 17, 5, 5, 3, BR_AMBER)
    draw_brick(px, 23, 5, 5, 3, BR_RED)

    # Row 2 (y=9..11): cyan, D20 gold-purple, green bonus, cyan (with 1 broken gap for dynamic look!)
    draw_brick(px, 5, 9, 5, 3, BR_CYAN)
    draw_brick(px, 11, 9, 5, 3, BR_D20, gold_border=True)
    # gap at x=17..21 where the D20 just smashed through!
    draw_brick(px, 23, 9, 5, 3, BR_GREEN)

    # Tiny pixel shatter sparks in the broken brick gap (x=17..21, y=9..12)
    set_px(px, 18, 9, (253, 224, 71, 255))
    set_px(px, 20, 10, (125, 211, 252, 255))
    set_px(px, 21, 12, (254, 240, 138, 220))

    # 3. Diagonal pixel motion trail from paddle up to D20 die
    trail = [
        (13, 21, (139, 92, 246, 110)),
        (14, 20, (167, 139, 250, 150)),
        (15, 19, (196, 181, 253, 195)),
        (16, 18, (233, 213, 255, 230)),
    ]
    for tx, ty, tc in trail:
        set_px(px, tx, ty, tc)
        set_px(px, tx + 1, ty, (tc[0], tc[1], tc[2], tc[3] // 2))

    # 4. Crisp pixel-art D20 hexagon die at center-right (cx=18, cy=16, 7x7)
    d20_map = [
        "..OOO..",
        ".OHHMO.",
        "OHMMGDO",
        "OHMGDDO",
        "OMMDDDO",
        ".ODDD0.",
        "..OOO..",
    ]
    lut = {
        "O": OUTLINE,
        "H": D20_HI,
        "M": D20_MID,
        "D": D20_DK,
        "G": D20_EDGE,
        "0": D20_DK,
    }
    bx0, by0 = 15, 13
    for ry, row in enumerate(d20_map):
        for rx, ch in enumerate(row):
            if ch != ".":
                set_px(px, bx0 + rx, by0 + ry, lut[ch])

    # 5. Crisp 3-part pixel-art Arkanoid paddle at bottom (x=7..24, y=23..26)
    for x in range(8, 24):
        set_px(px, x, 22, OUTLINE)
        set_px(px, x, 27, OUTLINE)
    for y in range(23, 27):
        set_px(px, 7, y, OUTLINE)
        set_px(px, 24, y, OUTLINE)

    for y in range(23, 27):
        for x in range(8, 24):
            if x <= 9 or x >= 22:
                # Metallic end caps
                col = PAD_CAP if y <= 24 else PAD_CAP_S
            else:
                if y == 23:
                    col = PAD_HI
                elif y == 24:
                    col = PAD_MID
                elif y == 25:
                    col = (112, 72, 216, 255)
                else:
                    col = PAD_DK
            set_px(px, x, y, col)
    # Bright specular pixel on paddle top
    set_px(px, 12, 23, (255, 255, 255, 255))
    set_px(px, 13, 23, (255, 255, 255, 255))
    set_px(px, 14, 23, (255, 255, 255, 255))

    # Corner sparkle accents
    set_px(px, 6, 15, (253, 224, 71, 220))
    set_px(px, 25, 18, (134, 239, 172, 210))

    out_path = OUT_DIR / "launcher-icon.png"
    im.save(out_path)
    print(f"Saved {out_path} ({im.size})")

    # Save 6x preview in scratch for visual inspection
    scratch_preview = Path(r"C:\Users\olegkoryakov\.gemini\antigravity-cli\brain\d54daa96-5404-43b2-88ca-84d364aef90c\scratch\launcher-icon-preview.png")
    im.resize((192, 192), Image.Resampling.NEAREST).save(scratch_preview)
    print(f"Saved preview {scratch_preview}")


if __name__ == "__main__":
    build_icon()
