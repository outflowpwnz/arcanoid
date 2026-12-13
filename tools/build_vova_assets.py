"""
Generate playable character skin and 5-layer D20 portraits for VOVA from VOVA.png:
1. 48x64 detached-paddle pixel-art spritesheet (288x256, 6 cols x 4 rows matching guest2/sergey):
   - assets/sprites/skins/vova-body-sheet.png
   - assets/sprites/skins/vova-body-sheet.json
   - assets/sprites/skins/vova-body-preview.png
2. 5-layer pseudo-pixel-art D20 portraits derived from VOVA.png:
   - assets/sprites/portraits/vova/avatar.png
   - assets/sprites/portraits/vova/layers/{base.png, face-*.png}
   - assets/sprites/portraits/vova/portraits-preview.png
   (reuses shared bg-*.png and fx-*.png from assets/sprites/portraits/layers/)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PHOTO_REF = ROOT / "VOVA.png"
SPRITES_DIR = ROOT / "assets" / "sprites"
SKINS_DIR = SPRITES_DIR / "skins"
PORTRAITS_SHARED = SPRITES_DIR / "portraits" / "layers"
PORTRAITS_VOVA = SPRITES_DIR / "portraits" / "vova"
PORTRAITS_VOVA_LAYERS = PORTRAITS_VOVA / "layers"

OUTLINE = (19, 17, 34, 255)

# Color palette for Vova (short dark cropped hair, full dark-brown/charcoal beard,
# burgundy/wine-red crew-neck t-shirt, dark charcoal sweatpants, sneakers)
C_HAIR_D = (32, 28, 32, 255)
C_HAIR_M = (58, 50, 48, 255)
C_HAIR_H = (102, 94, 90, 255)

C_BEARD_D = (44, 34, 30, 255)
C_BEARD_M = (76, 58, 48, 255)
C_BEARD_H = (114, 86, 68, 255)

C_SKIN_H = (246, 200, 170, 255)
C_SKIN_M = (224, 170, 138, 255)
C_SKIN_S = (182, 128, 98, 255)

C_SHIRT_H = (164, 76, 74, 255)
C_SHIRT_M = (130, 54, 52, 255)
C_SHIRT_S = (92, 34, 36, 255)
C_SHIRT_D = (64, 22, 26, 255)

C_PANTS_H = (78, 80, 90, 255)
C_PANTS_M = (52, 54, 62, 255)
C_PANTS_S = (34, 36, 44, 255)

C_SHOE_M = (42, 44, 56, 255)
C_SHOE_H = (212, 216, 226, 255)

C_WHITE = (248, 246, 255, 255)
C_MOUTH_R = (172, 46, 66, 255)
C_FX_P = (166, 134, 252, 255)
C_FX_L = (232, 220, 255, 255)


def add_pixel_outline(img, outline_col=OUTLINE):
    w, h = img.size
    out = img.copy()
    src = img.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        dst[x, y] = outline_col
                        break
    return out


def draw_rect(px, x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            if 0 <= x < 48 and 0 <= y < 64:
                px[x, y] = col


def draw_line_thick(px, x0, y0, x1, y1, col, half_w=1):
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        for dy in range(-half_w, half_w + 1):
            for dx in range(-half_w, half_w + 1):
                if abs(dx) + abs(dy) <= half_w + 1:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < 48 and 0 <= ny < 64:
                        px[nx, ny] = col


def draw_standing_frame(
    paddle_top_y,
    body_dy=0,
    head_dy=0,
    face_mode="idle",
    leg_pose="stand",
    facing_shift=0,
    fx_mode=None,
):
    """Draw a clean 48x64 detached-paddle frame of Vova."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()

    cx = 24 + facing_shift
    # Raised hands anchor cleanly right under the detached paddle (y = paddle_top_y + 7)
    hand_y = paddle_top_y + 7
    sh_y = 29 + body_dy
    hip_y = 45 + body_dy
    floor_y = 59

    # --- 1. DARK CHARCOAL SWEATPANTS & SNEAKERS ---
    if leg_pose == "stand":
        # Left leg (athletic normal build)
        draw_rect(px, cx - 7, hip_y, cx - 2, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx - 6, hip_y, cx - 4, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx - 8, floor_y - 2, cx - 2, floor_y, C_SHOE_M)
        draw_rect(px, cx - 8, floor_y, cx - 2, floor_y, C_SHOE_H)
        # Right leg
        draw_rect(px, cx + 2, hip_y, cx + 7, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx + 3, hip_y, cx + 5, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx + 2, floor_y - 2, cx + 8, floor_y, C_SHOE_M)
        draw_rect(px, cx + 2, floor_y, cx + 8, floor_y, C_SHOE_H)
        # Subtle waistband/crotch seam
        draw_rect(px, cx - 2, hip_y, cx + 2, hip_y + 2, C_PANTS_S)
    elif leg_pose == "hurt_jump":
        draw_rect(px, cx - 8, hip_y - 2, cx - 3, floor_y - 5, C_PANTS_M)
        draw_rect(px, cx - 9, floor_y - 5, cx - 3, floor_y - 3, C_SHOE_M)
        draw_rect(px, cx - 9, floor_y - 3, cx - 3, floor_y - 3, C_SHOE_H)
        draw_rect(px, cx + 3, hip_y - 2, cx + 8, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx + 3, floor_y - 4, cx + 9, floor_y - 2, C_SHOE_M)
        draw_rect(px, cx + 3, floor_y - 2, cx + 9, floor_y - 2, C_SHOE_H)
    elif leg_pose == "wide_brace":
        draw_line_thick(px, cx - 4, hip_y, cx - 9, floor_y - 2, C_PANTS_M, 2)
        draw_line_thick(px, cx + 4, hip_y, cx + 9, floor_y - 2, C_PANTS_M, 2)
        draw_rect(px, cx - 12, floor_y - 2, cx - 6, floor_y, C_SHOE_M)
        draw_rect(px, cx - 12, floor_y, cx - 6, floor_y, C_SHOE_H)
        draw_rect(px, cx + 6, floor_y - 2, cx + 12, floor_y, C_SHOE_M)
        draw_rect(px, cx + 6, floor_y, cx + 12, floor_y, C_SHOE_H)
    elif isinstance(leg_pose, tuple):
        lfx, lfy, rfx, rfy = leg_pose
        # Back leg
        draw_line_thick(px, cx - 3, hip_y + 1, cx + lfx, floor_y - 2 + lfy, C_PANTS_S, 2)
        draw_rect(px, cx + lfx - 3, floor_y - 2 + lfy, cx + lfx + 3, floor_y + lfy, C_SHOE_M)
        draw_rect(px, cx + lfx - 3, floor_y + lfy, cx + lfx + 3, floor_y + lfy, C_SHOE_H)
        # Front leg
        draw_line_thick(px, cx + 3, hip_y + 1, cx + rfx, floor_y - 2 + rfy, C_PANTS_M, 2)
        draw_line_thick(px, cx + 3, hip_y + 1, cx + rfx, floor_y - 3 + rfy, C_PANTS_H, 1)
        draw_rect(px, cx + rfx - 3, floor_y - 2 + rfy, cx + rfx + 3, floor_y + rfy, C_SHOE_M)
        draw_rect(px, cx + rfx - 3, floor_y + rfy, cx + rfx + 3, floor_y + rfy, C_SHOE_H)

    # --- 2. RAISED ARMS (short burgundy t-shirt sleeves + bare skin forearms + raised hands) ---
    for side, fist_x in [(-1, 12), (1, 36)]:
        sx = cx + side * 9
        sy = sh_y + 3
        # Short t-shirt sleeve ends high near shoulder/upper-arm so bare forearms clearly show
        mid_x = int(round(sx * 0.72 + fist_x * 0.28))
        mid_y = int(round(sy * 0.68 + hand_y * 0.32))
        # Bare forearms reaching up to hold the paddle
        draw_line_thick(px, mid_x, mid_y, fist_x, hand_y + 2, C_SKIN_M, 1)
        draw_line_thick(px, mid_x, mid_y - 1, fist_x, hand_y + 1, C_SKIN_H, 1)
        # Subtle inner shadow along forearm
        draw_line_thick(px, mid_x - side, mid_y + 1, fist_x - side, hand_y + 3, C_SKIN_S, 0)
        # Short burgundy crew-neck t-shirt sleeve
        draw_line_thick(px, sx, sy, mid_x, mid_y + 1, C_SHIRT_M, 2)
        draw_line_thick(px, sx, sy - 1, mid_x, mid_y, C_SHIRT_H, 1)
        # Clean sleeve hem cuff shadow where bare arm emerges
        draw_rect(px, mid_x - 1, mid_y - 1, mid_x + 1, mid_y + 1, C_SHIRT_S)
        # Raised hand / fist cleanly supporting bottom of detached paddle
        draw_rect(px, fist_x - 2, hand_y, fist_x + 2, hand_y + 2, C_SKIN_H)
        draw_rect(px, fist_x - 2, hand_y + 2, fist_x + 2, hand_y + 2, C_SKIN_S)

    # --- 3. BURGUNDY / WINE-RED CREW-NECK T-SHIRT (sturdy athletic male torso) ---
    # Broad shoulders tapering cleanly to athletic waist (18px shoulders -> 16px waist)
    draw_rect(px, cx - 9, sh_y, cx + 9, sh_y + 6, C_SHIRT_M)
    draw_rect(px, cx - 8, sh_y + 5, cx + 8, hip_y, C_SHIRT_M)
    # Shoulder & chest highlight
    draw_rect(px, cx - 8, sh_y, cx + 8, sh_y + 2, C_SHIRT_H)
    draw_rect(px, cx - 6, sh_y + 4, cx + 4, sh_y + 10, C_SHIRT_H)
    # Natural side shadows & bottom t-shirt hem
    draw_rect(px, cx - 9, sh_y + 2, cx - 8, sh_y + 6, C_SHIRT_S)
    draw_rect(px, cx + 8, sh_y + 2, cx + 9, sh_y + 6, C_SHIRT_S)
    draw_rect(px, cx - 8, sh_y + 6, cx - 7, hip_y, C_SHIRT_S)
    draw_rect(px, cx + 7, sh_y + 6, cx + 8, hip_y, C_SHIRT_S)
    draw_rect(px, cx - 8, hip_y - 1, cx + 8, hip_y, C_SHIRT_S)
    draw_rect(px, cx - 7, hip_y, cx + 7, hip_y, C_SHIRT_D)
    # Subtle t-shirt chest drape folds
    px[cx - 4, sh_y + 11] = C_SHIRT_S
    px[cx - 3, sh_y + 12] = C_SHIRT_S
    px[cx + 4, sh_y + 11] = C_SHIRT_S
    px[cx + 3, sh_y + 12] = C_SHIRT_S
    # Crew-neck ribbed collar + neck skin
    draw_rect(px, cx - 4, sh_y, cx + 4, sh_y + 2, C_SHIRT_D)
    draw_rect(px, cx - 3, sh_y - 1, cx + 3, sh_y + 1, C_SKIN_S)
    draw_rect(px, cx - 2, sh_y - 1, cx + 2, sh_y, C_SKIN_M)

    # --- 4. HEAD (short cropped dark hair, full short dark beard & mustache, expressive eyes) ---
    hy = 14 + body_dy + head_dy
    # Base head shape (slightly taller oval male head, 13px wide)
    draw_rect(px, cx - 6, hy + 2, cx + 6, hy + 11, C_SKIN_M)
    draw_rect(px, cx - 5, hy + 1, cx + 5, hy + 13, C_SKIN_M)
    # Forehead & upper cheek highlight
    draw_rect(px, cx - 5, hy + 3, cx + 4, hy + 8, C_SKIN_H)
    # Ears
    draw_rect(px, cx - 7, hy + 5, cx - 7, hy + 7, C_SKIN_S)
    draw_rect(px, cx + 7, hy + 5, cx + 7, hy + 7, C_SKIN_S)

    # Short dark cropped hair with faded temples & subtle charcoal top sheen
    draw_rect(px, cx - 6, hy - 1, cx + 6, hy + 2, C_HAIR_D)
    draw_rect(px, cx - 5, hy - 2, cx + 5, hy + 1, C_HAIR_M)
    draw_rect(px, cx - 3, hy - 2, cx + 2, hy, C_HAIR_H)
    # Cropped side fades down to ears
    draw_rect(px, cx - 6, hy + 2, cx - 6, hy + 5, C_HAIR_M)
    draw_rect(px, cx + 6, hy + 2, cx + 6, hy + 5, C_HAIR_M)
    # Slight natural hairline dip
    px[cx - 5, hy + 2] = C_HAIR_M
    px[cx + 5, hy + 2] = C_HAIR_M

    # Distinct full short beard & mustache wrapping jaw, chin, and sides
    # Sideburns / cheek stubble connecting hair to beard
    draw_rect(px, cx - 6, hy + 7, cx - 5, hy + 11, C_BEARD_M)
    draw_rect(px, cx + 5, hy + 7, cx + 6, hy + 11, C_BEARD_M)
    px[cx - 5, hy + 8] = C_BEARD_H
    px[cx + 5, hy + 8] = C_BEARD_H
    # Full chin & jawline beard
    draw_rect(px, cx - 5, hy + 10, cx + 5, hy + 13, C_BEARD_M)
    draw_rect(px, cx - 4, hy + 12, cx + 4, hy + 14, C_BEARD_D)
    draw_rect(px, cx - 3, hy + 13, cx + 3, hy + 14, C_BEARD_D)
    # Mustache right above mouth
    draw_rect(px, cx - 3, hy + 9, cx + 3, hy + 10, C_BEARD_D)
    # Subtle skin nose/philtrum highlight above mustache
    px[cx, hy + 8] = C_SKIN_S

    # Expressive eyes, dark brows & mouth inside the beard
    ex_l = cx - 4 + (1 if facing_shift > 0 else 0)
    ex_r = cx + 2 + (1 if facing_shift > 0 else 0)
    ey = hy + 6
    if face_mode == "idle":
        # Distinct dark brows
        draw_rect(px, ex_l, ey - 2, ex_l + 2, ey - 2, C_HAIR_D)
        draw_rect(px, ex_r, ey - 2, ex_r + 2, ey - 2, C_HAIR_D)
        # Clear expressive dark eyes (2x2 with subtle white corner)
        draw_rect(px, ex_l, ey, ex_l + 1, ey + 1, OUTLINE)
        px[ex_l + 1, ey] = C_WHITE
        draw_rect(px, ex_r + 1, ey, ex_r + 2, ey + 1, OUTLINE)
        px[ex_r + 1, ey] = C_WHITE
        # Calm knowing mouth line nestled cleanly inside beard & mustache
        draw_rect(px, cx - 2, hy + 11, cx + 2, hy + 11, OUTLINE)
        draw_rect(px, cx - 1, hy + 11, cx + 1, hy + 11, C_SKIN_S)
    elif face_mode == "blink":
        draw_rect(px, ex_l, ey - 2, ex_l + 2, ey - 2, C_HAIR_D)
        draw_rect(px, ex_r, ey - 2, ex_r + 2, ey - 2, C_HAIR_D)
        draw_rect(px, ex_l, ey + 1, ex_l + 2, ey + 1, OUTLINE)
        draw_rect(px, ex_r, ey + 1, ex_r + 2, ey + 1, OUTLINE)
        draw_rect(px, cx - 2, hy + 11, cx + 2, hy + 11, OUTLINE)
        draw_rect(px, cx - 1, hy + 11, cx + 1, hy + 11, C_SKIN_S)
    elif face_mode == "hurt":
        # Raised startled brows
        draw_rect(px, ex_l, ey - 3, ex_l + 2, ey - 3, C_HAIR_D)
        draw_rect(px, ex_r, ey - 3, ex_r + 2, ey - 3, C_HAIR_D)
        # Wide shocked eyes
        draw_rect(px, ex_l, ey - 1, ex_l + 2, ey + 1, C_WHITE)
        draw_rect(px, ex_r, ey - 1, ex_r + 2, ey + 1, C_WHITE)
        px[ex_l + 1, ey] = OUTLINE
        px[ex_r + 1, ey] = OUTLINE
        # Open startled mouth inside beard
        draw_rect(px, cx - 2, hy + 10, cx + 2, hy + 12, C_MOUTH_R)
        draw_rect(px, cx - 1, hy + 10, cx + 1, hy + 10, C_WHITE)
    elif face_mode == "brace":
        # Furrowed brows + tight "> <" squint
        px[ex_l, ey - 2] = C_HAIR_D
        px[ex_l + 1, ey - 1] = C_HAIR_D
        px[ex_r + 2, ey - 2] = C_HAIR_D
        px[ex_r + 1, ey - 1] = C_HAIR_D
        px[ex_l, ey] = OUTLINE
        px[ex_l + 1, ey + 1] = OUTLINE
        px[ex_l + 2, ey + 1] = OUTLINE
        px[ex_r, ey + 1] = OUTLINE
        px[ex_r + 1, ey + 1] = OUTLINE
        px[ex_r + 2, ey] = OUTLINE
        draw_rect(px, cx - 2, hy + 11, cx + 2, hy + 11, C_WHITE)

    outlined = add_pixel_outline(im)
    opx = outlined.load()

    if fx_mode == "hurt_fx":
        for bx in (42, 45):
            for by in range(15, 22):
                opx[bx, by] = C_FX_L if by < 19 else C_FX_P
            opx[bx, 23] = C_FX_L
    elif fx_mode == "dust":
        for dx, dy in [(8, 58), (9, 57), (39, 58), (38, 57)]:
            opx[dx, dy] = C_FX_L

    return outlined


def draw_squished_defeat_frame(stage):
    """Draw defeat collapse frames 2, 3, 4 (squished under the falling detached paddle)."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()
    cx = 24

    if stage == 2:
        # Crouching down as paddle drops to y=28..36
        draw_rect(px, cx - 11, 56, cx - 5, 59, C_SHOE_M)
        draw_rect(px, cx - 11, 59, cx - 5, 59, C_SHOE_H)
        draw_rect(px, cx + 5, 56, cx + 11, 59, C_SHOE_M)
        draw_rect(px, cx + 5, 59, cx + 11, 59, C_SHOE_H)
        # Burgundy t-shirt hunched torso
        draw_rect(px, cx - 10, 46, cx + 10, 56, C_SHIRT_M)
        draw_rect(px, cx - 9, 46, cx + 9, 48, C_SHIRT_H)
        draw_rect(px, cx - 10, 54, cx + 10, 56, C_SHIRT_S)
        # Short burgundy sleeves + bare arms braced on floor
        draw_rect(px, cx - 12, 49, cx - 10, 53, C_SHIRT_S)
        draw_rect(px, cx + 10, 49, cx + 12, 53, C_SHIRT_S)
        draw_rect(px, cx - 13, 53, cx - 10, 58, C_SKIN_M)
        draw_rect(px, cx + 10, 53, cx + 13, 58, C_SKIN_M)
        # Head with cropped hair, full beard & squeezed eyes
        draw_rect(px, cx - 6, 38, cx + 6, 47, C_SKIN_M)
        draw_rect(px, cx - 6, 37, cx + 6, 39, C_HAIR_D)
        draw_rect(px, cx - 4, 37, cx + 3, 38, C_HAIR_H)
        draw_rect(px, cx - 5, 44, cx + 5, 48, C_BEARD_M)
        draw_rect(px, cx - 4, 46, cx + 4, 48, C_BEARD_D)
        draw_rect(px, cx - 4, 42, cx - 2, 42, OUTLINE)
        draw_rect(px, cx + 2, 42, cx + 4, 42, OUTLINE)
        draw_rect(px, cx - 2, 45, cx + 2, 45, OUTLINE)
    else:
        # Fully flattened on floor under paddle
        top_h = 50 if stage == 3 else 52
        # Bare hands/arms splayed out
        draw_rect(px, cx - 17, 56, cx - 11, 59, C_SKIN_M)
        draw_rect(px, cx + 11, 56, cx + 17, 59, C_SKIN_M)
        draw_rect(px, cx - 16, 56, cx - 13, 57, C_SKIN_H)
        draw_rect(px, cx + 13, 56, cx + 16, 57, C_SKIN_H)
        # Burgundy t-shirt flattened torso
        draw_rect(px, cx - 12, top_h + 3, cx + 12, 59, C_SHIRT_M)
        draw_rect(px, cx - 10, top_h + 3, cx + 10, top_h + 4, C_SHIRT_H)
        # Head with dark hair & full beard peeking out front
        draw_rect(px, cx - 6, top_h, cx + 6, 59, C_SKIN_M)
        draw_rect(px, cx - 6, top_h, cx + 6, top_h + 1, C_HAIR_D)
        draw_rect(px, cx - 5, top_h + 5, cx + 5, 59, C_BEARD_M)
        draw_rect(px, cx - 4, top_h + 7, cx + 4, 59, C_BEARD_D)
        draw_rect(px, cx - 4, top_h + 3, cx - 2, top_h + 3, OUTLINE)
        draw_rect(px, cx + 2, top_h + 3, cx + 4, top_h + 3, OUTLINE)
        draw_rect(px, cx - 2, top_h + 6, cx + 2, top_h + 6, OUTLINE)

    outlined = add_pixel_outline(im)
    if stage == 4:
        # Gloom vertical anime lines on top right (matching Sergey & Guest2 defeat frame 4)
        opx = outlined.load()
        for idx, gx in enumerate([33, 35, 37, 39]):
            top_g = 30 - (idx % 2) * 3
            for gy in range(top_g, 40):
                opx[gx, gy] = C_FX_L if gy < 35 else C_FX_P
    return outlined


def build_vova_body_sheet():
    SKINS_DIR.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (48 * 6, 64 * 4), (0, 0, 0, 0))

    # Row 0: IDLE (4 frames, exact same paddle_top_y = [3, 3, 3, 3])
    idle_frames = [
        draw_standing_frame(3, body_dy=0, head_dy=0, face_mode="idle"),
        draw_standing_frame(3, body_dy=1, head_dy=0, face_mode="idle"),
        draw_standing_frame(3, body_dy=1, head_dy=1, face_mode="blink"),
        draw_standing_frame(3, body_dy=0, head_dy=0, face_mode="idle"),
    ]
    for i, fr in enumerate(idle_frames):
        sheet.alpha_composite(fr, (i * 48, 0))

    # Row 1: RUN (6 frames, exact same paddle_top_y = [3,3,3,3,3,3])
    run_poses = [
        ((-6, 0, 6, 0), 0),
        ((-4, -3, 3, 0), -1),
        ((-2, 0, 1, -2), 0),
        ((6, 0, -6, 0), 0),
        ((3, 0, -4, -3), -1),
        ((1, -2, -2, 0), 0),
    ]
    for i, (pose, bdy) in enumerate(run_poses):
        fr = draw_standing_frame(3, body_dy=bdy, face_mode="idle", leg_pose=pose, facing_shift=1)
        sheet.alpha_composite(fr, (i * 48, 64))

    # Row 2: HURT (4 frames, exact same paddle_top_y = [5, 1, 2, 4])
    hurt_frames = [
        draw_standing_frame(5, body_dy=1, face_mode="hurt"),
        draw_standing_frame(1, body_dy=-2, face_mode="hurt", leg_pose="hurt_jump", fx_mode="hurt_fx"),
        draw_standing_frame(2, body_dy=-1, face_mode="hurt", fx_mode="dust"),
        draw_standing_frame(4, body_dy=0, face_mode="brace"),
    ]
    for i, fr in enumerate(hurt_frames):
        sheet.alpha_composite(fr, (i * 48, 128))

    # Row 3: DEFEAT (5 frames, exact same paddle_top_y = [6, 13, 28, 40, 42])
    defeat_frames = [
        draw_standing_frame(6, body_dy=2, face_mode="hurt", leg_pose="wide_brace"),
        draw_standing_frame(13, body_dy=5, face_mode="brace", leg_pose="wide_brace"),
        draw_squished_defeat_frame(2),
        draw_squished_defeat_frame(3),
        draw_squished_defeat_frame(4),
    ]
    for i, fr in enumerate(defeat_frames):
        sheet.alpha_composite(fr, (i * 48, 192))

    sheet.save(SKINS_DIR / "vova-body-sheet.png")

    # Identical metadata geometry to guest2/sergey so detached paddle fits pixel-for-pixel!
    guest2_meta = json.loads((SKINS_DIR / "guest2-body-sheet.json").read_text(encoding="utf-8"))
    (SKINS_DIR / "vova-body-sheet.json").write_text(json.dumps(guest2_meta, indent=2), encoding="utf-8")

    # 3x preview for visual QA
    sc = 3
    prev = Image.new("RGBA", (288 * sc, 256 * sc), (24, 21, 44, 255))
    prev.alpha_composite(sheet.resize((288 * sc, 256 * sc), Image.NEAREST))
    prev.save(SKINS_DIR / "vova-body-preview.png")
    print("Built vova-body-sheet.png + JSON + preview.")


def build_vova_layered_portraits():
    """Generate 64x64 pseudo-pixel-art base + 5 emotion face overlays from VOVA.png."""
    PORTRAITS_VOVA_LAYERS.mkdir(parents=True, exist_ok=True)
    ref = Image.open(PHOTO_REF).convert("RGBA")  # 452x726

    # Square bust crop centered cleanly on Vova's head + burgundy t-shirt shoulders.
    # Head x=143..259 (center 201), hair top y=56, chin y=248, shoulders y=242..330.
    # Crop (56, 32, 356, 332) -> 300x300.
    crop_box = (56, 32, 356, 332)
    bust = ref.crop(crop_box).convert("RGBA")
    w, h = bust.size  # 300x300
    bpx = bust.load()

    # In crop coords (subtract x0=56, y0=32):
    # - Hair top: y=24, head x=87..203 (center x=145), chin y=216
    # - Left ear: x=86..98, y=114..148
    # - Neck: x=106..190, y=195..228
    # - Shoulders: slope from (108,214) -> (54,238) -> (20,275) -> (12,300) on left,
    #              and (196,210) -> (262,226) -> (286,258) -> (296,300) on right.

    # Step 1: Clean out any banknote tips/shadows intruding at the bottom edges of the shirt
    # (right banknotes start near y_crop >= 268, x_crop >= 150)
    # Replace non-burgundy pixels (bright paper or dark banknote-edge cast shadow) with clean burgundy cloth from directly above.
    for y in range(264, h):
        for x in range(18, 294):
            r, g, b, a = bpx[x, y]
            is_clean_burgundy = (72 <= r <= 152 and 28 <= g <= 80 and (r - b) > 25 and (r - g) > 34)
            if not is_clean_burgundy and y >= 268 and 140 <= x <= 286:
                sy = y - 1
                while sy > 238:
                    sr, sg, sb, _ = bpx[x, sy]
                    if 72 <= sr <= 152 and 28 <= sg <= 80 and (sr - sb) > 25 and (sr - sg) > 34:
                        bpx[x, y] = (sr, sg, sb, 255)
                        break
                    sy -= 1

    # Step 2: Build surgical foreground silhouette mask (ZERO wall, ZERO UI buttons, ZERO white shelf, ZERO dark doorway)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    # Head & hair ellipse (x=86..206, y=22..218)
    md.ellipse((86, 22, 206, 218), fill=255)
    # Left ear nudge
    md.ellipse((83, 114, 102, 150), fill=255)
    # Neck + burgundy shoulders polygon
    md.polygon([
        (14, 300),
        (24, 266),
        (52, 238),
        (106, 212),
        (110, 192),
        (194, 192),
        (198, 210),
        (264, 226),
        (286, 256),
        (296, 300),
    ], fill=255)

    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            if mpx[x, y] == 0:
                continue
            r, g, b, _ = bpx[x, y]

            # Cream wall detection (warm bright low-red-delta beige/cream behind head & sides)
            is_cream_wall = (r > 192 and g > 164 and b > 128 and (r - g) < 34)
            # White/grey shelf on left side (x < 92, y in 165..260)
            is_shelf = (x < 95 and 160 <= y <= 265 and r > 130 and g > 110 and b > 88 and (r - b) < 55)
            # Dark doorway background behind shoulders (brownish-olive dark wood/shadow, low r-g)
            # Note: burgundy shirt has strong r-g > 34 and r-b > 26; doorway has r < 105 and (r-g) < 32
            is_burgundy = (55 <= r <= 160 and g < 88 and (r - g) > 33 and (r - b) > 24)
            is_neck_skin = (106 <= x <= 198 and 185 <= y <= 232 and r > 110 and g > 70 and (r - b) > 35)

            if y < 216:
                # Head zone: knock out cream wall outside tight inner face/hair core
                dx = (x - 146) / 60.0
                dy = (y - 118) / 96.0
                if is_cream_wall and (dx * dx + dy * dy > 0.52 or y < 38):
                    mpx[x, y] = 0
                    continue
                # Top-right/top-left corners outside head oval
                if y < 65 and is_cream_wall:
                    mpx[x, y] = 0
                    continue
                # Knock out white shelf peeking near left neck/jaw
                if is_shelf:
                    mpx[x, y] = 0
                    continue
                # Knock out dark doorway behind right neck/jaw (x > 192, y > 180)
                if y > 182 and (x < 108 or x > 194) and not is_burgundy and not is_neck_skin:
                    mpx[x, y] = 0
                    continue
            else:
                # Shoulder/torso zone (y >= 216): keep ONLY burgundy shirt or center neck skin!
                if not is_burgundy and not is_neck_skin:
                    # Also allow deep burgundy shirt shadow folds strictly inside the core torso
                    is_dark_burgundy_fold = (40 <= r <= 85 and g < 48 and b < 48 and (r - g) > 16 and 55 <= x <= 265)
                    if not is_dark_burgundy_fold:
                        mpx[x, y] = 0
                        continue

    # Gentle morphological smoothing + blur for clean pixel edges
    mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.0))

    size = 64
    small_bust = bust.resize((size, size), Image.BILINEAR)
    small_mask = mask.resize((size, size), Image.BILINEAR)

    small_bust = ImageEnhance.Contrast(small_bust).enhance(1.18)
    small_bust = ImageEnhance.Color(small_bust).enhance(1.16)
    small_bust = ImageEnhance.Sharpness(small_bust).enhance(1.35)

    q_rgb = small_bust.convert("RGB").quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    qpx = q_rgb.load()
    smpx = small_mask.load()

    # Compose clean 64x64 base (head centered horizontally, small +1px downward nudge for headroom)
    fg_base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fgpx = fg_base.load()
    shift_x = 1
    shift_y = 1
    for y in range(size):
        sy = y - shift_y
        if sy < 0 or sy >= size:
            continue
        for x in range(size):
            sx = x - shift_x
            if sx < 0 or sx >= size:
                continue
            if smpx[sx, sy] >= 128:
                fgpx[x, y] = qpx[sx, sy]

    # Remove any isolated 1-pixel stray specks outside main silhouette
    for _ in range(2):
        to_clear = []
        for y in range(size):
            for x in range(size):
                if fgpx[x, y][3] > 0:
                    nbrs = 0
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < size and 0 <= ny < size and fgpx[nx, ny][3] > 0:
                            nbrs += 1
                    if nbrs <= 1:
                        to_clear.append((x, y))
        for x, y in to_clear:
            fgpx[x, y] = (0, 0, 0, 0)

    # Ensure clean solid burgundy fill down to bottom row y=63 within shoulder bounds
    for y in range(54, 64):
        for x in range(4, 61):
            if fgpx[x, y][3] == 0 and fgpx[x, y - 1][3] > 0:
                fgpx[x, y] = fgpx[x, y - 1]

    base_outlined = add_pixel_outline(fg_base)
    base_outlined.save(PORTRAITS_VOVA_LAYERS / "base.png")

    def empty_layer():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Exact facial anchor points in 64x64 (accounting for slight 3/4 rightward gaze):
    # Left eye center: (32, 25), spans x=30..34 (5px wide)
    # Right eye center: (40, 24), foreshortened 3/4 view spans x=38..41 (4px wide, strictly inside right cheek!)
    # Mouth center: (36, 36)
    EL = (32, 25)
    ER = (40, 24)
    MX = 36
    MY = 36

    # Eye helper bounds (left eye: x-2..x+2, right eye: x-2..x+1 so right eye never pokes cheek outline)
    eye_specs = [
        (EL[0] - 2, EL[0] + 2, EL[0], EL[1]),
        (ER[0] - 2, ER[0] + 1, ER[0], ER[1]),
    ]

    # 1. face-wait.png: crisp natural eye sparkle aligned to Vova's upward-right gaze
    face_wait = empty_layer()
    fwd = ImageDraw.Draw(face_wait)
    fwd.point((33, 25), fill=(255, 255, 255, 210))
    fwd.point((41, 24), fill=(255, 255, 255, 210))
    face_wait.save(PORTRAITS_VOVA_LAYERS / "face-wait.png")

    # 2. face-crit-fail.png: shocked wide white eyes, raised brows, forehead blue shock wash, open mouth in beard
    face_cf = empty_layer()
    fcpd = ImageDraw.Draw(face_cf)
    fcf_px = face_cf.load()
    for y in range(6, 22):
        for x in range(18, 46):
            if fgpx[x, y][3] > 0:
                alpha = int((22 - y) / 16.0 * 115)
                fcf_px[x, y] = (46, 86, 188, alpha)
    for x0, x1, ex, ey in eye_specs:
        fcpd.rectangle([x0, ey - 2, x1, ey + 1], fill=(248, 248, 255, 255), outline=OUTLINE)
        fcpd.point((ex, ey), fill=OUTLINE)
        # Raised startled brows
        fcpd.line([(x0, ey - 4), (x1, ey - 3)], fill=(34, 28, 32, 255))
    # Open startled mouth nestled neatly inside his bearded lower face
    fcpd.rectangle([MX - 2, MY - 1, MX + 3, MY + 3], fill=(122, 28, 46, 255), outline=OUTLINE)
    fcpd.line([(MX - 1, MY), (MX + 2, MY)], fill=(246, 240, 250, 255))
    face_cf.save(PORTRAITS_VOVA_LAYERS / "face-crit-fail.png")

    # 3. face-poker.png: deadpan half-lidded eyes & flat straight mouth
    face_pk = empty_layer()
    fpkd = ImageDraw.Draw(face_pk)
    for x0, x1, ex, ey in eye_specs:
        fpkd.line([(x0, ey - 3), (x1, ey - 3)], fill=(34, 28, 32, 255))
        # Skin-toned drooping upper eyelid covering original eye socket + dark flat lash line
        fpkd.rectangle([x0, ey - 1, x1, ey], fill=(216, 166, 136, 255))
        fpkd.line([(x0, ey), (x1, ey)], fill=OUTLINE)
        fpkd.point((ex, ey + 1), fill=OUTLINE)
    fpkd.line([(MX - 3, MY), (MX + 3, MY)], fill=OUTLINE)
    face_pk.save(PORTRAITS_VOVA_LAYERS / "face-poker.png")

    # 4. face-success.png: warm happy crescent eyes, rosy blush cheeks, confident toothy grin in beard
    face_sc = empty_layer()
    fscd = ImageDraw.Draw(face_sc)
    for x0, x1, ex, ey in eye_specs:
        fscd.line([(x0, ey - 3), (x1, ey - 3)], fill=(34, 28, 32, 255))
        fscd.rectangle([x0, ey - 1, x1, ey + 1], fill=(224, 172, 140, 255))
        fscd.point((x0, ey), fill=OUTLINE)
        fscd.line([(x0 + 1, ey - 1), (x1 - 1, ey - 1)], fill=OUTLINE)
        fscd.point((x1, ey), fill=OUTLINE)
        fscd.line([(x0, ey + 1), (x1, ey + 1)], fill=(238, 138, 132, 200))
    fscd.line([(MX - 3, MY - 1), (MX + 3, MY - 1)], fill=OUTLINE)
    fscd.rectangle([MX - 2, MY, MX + 2, MY + 1], fill=(250, 248, 255, 255))
    fscd.line([(MX - 2, MY + 2), (MX + 2, MY + 2)], fill=OUTLINE)
    face_sc.save(PORTRAITS_VOVA_LAYERS / "face-success.png")

    # 5. face-crit-success.png: ecstatic curved eyes, rosy cheeks, huge beaming laugh in beard
    face_cs = empty_layer()
    fcsd = ImageDraw.Draw(face_cs)
    for x0, x1, ex, ey in eye_specs:
        fcsd.line([(x0, ey - 4), (x1, ey - 4)], fill=(34, 28, 32, 255))
        fcsd.rectangle([x0, ey - 1, x1, ey + 1], fill=(228, 176, 144, 255))
        fcsd.point((x0, ey), fill=OUTLINE)
        fcsd.line([(x0 + 1, ey - 1), (x1 - 1, ey - 1)], fill=OUTLINE)
        fcsd.point((x1, ey), fill=OUTLINE)
        fcsd.rectangle([x0, ey + 1, x1, ey + 2], fill=(246, 130, 134, 225))
    fcsd.rectangle([MX - 3, MY - 1, MX + 3, MY + 3], fill=(196, 56, 76, 255), outline=OUTLINE)
    fcsd.line([(MX - 2, MY), (MX + 2, MY)], fill=(255, 252, 255, 255))
    fcsd.line([(MX - 2, MY + 1), (MX + 2, MY + 1)], fill=(255, 252, 255, 255))
    face_cs.save(PORTRAITS_VOVA_LAYERS / "face-crit-success.png")

    # Compose 3x preview sheet combining shared bg/fx + Vova base/face for visual QA!
    combos = [
        ("bg-wait.png", "face-wait.png", ["fx-wait.png"]),
        ("bg-crit-fail.png", "face-crit-fail.png", ["fx-crit-fail-shock.png", "fx-crit-fail-sweat.png"]),
        ("bg-poker.png", "face-poker.png", ["fx-poker.png"]),
        ("bg-success.png", "face-success.png", ["fx-success-1.png", "fx-success-2.png"]),
        ("bg-crit-success.png", "face-crit-success.png", ["fx-crit-success-1.png", "fx-crit-success-2.png"]),
    ]
    ps = 3
    sheet = Image.new("RGBA", ((size * ps + 12) * len(combos) + 12, size * ps + 24), (20, 17, 36, 255))
    for i, (bg_f, face_f, fx_fs) in enumerate(combos):
        comp = Image.open(PORTRAITS_SHARED / bg_f).convert("RGBA")
        comp.alpha_composite(base_outlined)
        comp.alpha_composite(Image.open(PORTRAITS_VOVA_LAYERS / face_f).convert("RGBA"))
        for fxf in fx_fs:
            comp.alpha_composite(Image.open(PORTRAITS_SHARED / fxf).convert("RGBA"))
        # Save clean avatar thumbnail for menu skin card on index 0
        if i == 0:
            comp.save(PORTRAITS_VOVA / "avatar.png")
        sheet.alpha_composite(comp.resize((size * ps, size * ps), Image.NEAREST), (12 + i * (size * ps + 12), 12))
    sheet.save(PORTRAITS_VOVA / "portraits-preview.png")
    print("Built Vova layered portraits + avatar + preview sheet.")


if __name__ == "__main__":
    build_vova_body_sheet()
    build_vova_layered_portraits()
