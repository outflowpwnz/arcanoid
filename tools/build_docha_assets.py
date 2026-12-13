"""
Generate Босс Молокосос (DOCHA) meme playable skin & custom ball-pit 5-layer D20 portraits:

1. 48x64 "Giga-Baby" detached-paddle pixel-art spritesheet (384x256, 8 cols x 4 rows):
   - assets/sprites/skins/docha-body-sheet.png
   - assets/sprites/skins/docha-body-sheet.json
   - assets/sprites/skins/docha-body-preview.png

2. Custom Ball-Pit 5-layer D20 portraits (192x192, scaled 3x NEAREST from 64x64):
   - assets/sprites/portraits/docha/layers/base.png
   - assets/sprites/portraits/docha/layers/face-{wait,crit-fail,poker,success,crit-success}.png
   - assets/sprites/portraits/docha/layers/bg-{wait,crit-fail,poker,success,crit-success}.png
   - assets/sprites/portraits/docha/layers/fx-wait.png
   - assets/sprites/portraits/docha/layers/fx-crit-fail-{1,2}.png
   - assets/sprites/portraits/docha/layers/fx-poker.png
   - assets/sprites/portraits/docha/layers/fx-success-{1,2}.png
   - assets/sprites/portraits/docha/layers/fx-crit-success-{1,2}.png
   - assets/sprites/portraits/docha/avatar.png
   - assets/sprites/portraits/docha/portraits-preview.png
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PHOTO_REF = ROOT / "DOCHA.png"
SPRITES_DIR = ROOT / "assets" / "sprites"
SKINS_DIR = SPRITES_DIR / "skins"
PORTRAITS_DOCHA = SPRITES_DIR / "portraits" / "docha"
PORTRAITS_DOCHA_LAYERS = PORTRAITS_DOCHA / "layers"

OUTLINE = (19, 17, 34, 255)

# --- Giga-Baby (DOCHA) sprite color palette (sampled & tuned from DOCHA.png) ---
C_SKIN_H = (252, 220, 200, 255)   # bright baby peach highlight
C_SKIN_M = (238, 192, 168, 255)   # warm baby skin mid
C_SKIN_S = (204, 152, 128, 255)   # soft cheek/chin shadow
C_SKIN_D = (168, 114, 94, 255)    # deep nostril/brow shadow
C_CHEEK = (244, 146, 152, 255)    # rosy chubby baby cheeks
C_LIP_M = (208, 122, 120, 255)    # pouty baby lip
C_LIP_H = (242, 170, 166, 255)    # plump lower-lip highlight

C_HAIR_H = (236, 212, 168, 255)   # light blonde tuft highlight
C_HAIR_M = (204, 170, 122, 255)   # sandy-blonde baby hair
C_HAIR_S = (156, 120, 78, 255)    # brow / hair shadow

C_STRIPE_RH = (218, 112, 118, 255)  # coral-red stripe highlight
C_STRIPE_RM = (186, 80, 88, 255)    # coral-red stripe mid
C_STRIPE_RS = (140, 52, 60, 255)    # coral-red stripe shadow

C_STRIPE_WH = (252, 246, 242, 255)  # cream-white stripe highlight
C_STRIPE_WM = (232, 220, 214, 255)  # cream-white stripe mid
C_STRIPE_WS = (192, 176, 170, 255)  # cream-white stripe shadow

C_PANTS_H = (214, 194, 164, 255)  # beige toddler leggings highlight
C_PANTS_M = (188, 164, 132, 255)  # beige toddler leggings mid
C_PANTS_S = (148, 124, 96, 255)   # beige toddler leggings shadow

C_SOCK_H = (252, 252, 255, 255)   # pure white chubby baby sock
C_SOCK_M = (224, 228, 240, 255)   # sock mid shade
C_SOCK_S = (176, 182, 204, 255)   # ribbed sock cuff / toe shadow

C_WHITE = (252, 250, 255, 255)
C_MOUTH_R = (178, 48, 68, 255)
C_TEAR = (104, 216, 255, 255)
C_FX_P = (166, 134, 252, 255)
C_FX_L = (236, 224, 255, 255)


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


def draw_rect(px, x0, y0, x1, y1, col, w=48, h=64):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            if 0 <= x < w and 0 <= y < h:
                px[x, y] = col


def draw_ellipse_fill(px, cx, cy, rx, ry, col, w=48, h=64):
    x0 = max(0, int(math.floor(cx - rx)))
    x1 = min(w - 1, int(math.ceil(cx + rx)))
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(h - 1, int(math.ceil(cy + ry)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = col


def draw_striped_arm(px, x0, y0, x1, y1, half_w=2, stripe_phase=0):
    """Draw a chubby coral-red & cream-white striped toddler arm."""
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        is_red = ((cy + stripe_phase) // 2) % 2 == 0
        for dy in range(-half_w, half_w + 1):
            for dx in range(-half_w, half_w + 1):
                if abs(dx) + abs(dy) <= half_w + 1:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < 48 and 0 <= ny < 64:
                        if is_red:
                            col = C_STRIPE_RH if dx < 0 else (C_STRIPE_RS if dx == half_w else C_STRIPE_RM)
                        else:
                            col = C_STRIPE_WH if dx < 0 else (C_STRIPE_WS if dx == half_w else C_STRIPE_WM)
                        px[nx, ny] = col


def draw_chubby_sock(px, x0, y0, x1, y1):
    """Draw a plump ribbed white baby sock (no shoes!)."""
    draw_rect(px, x0, y0, x1, y1, C_SOCK_H)
    # Ribbed ankle cuff shading
    draw_rect(px, x0, y0, x1, y0, C_SOCK_S)
    # Soft lower sole/toe rounding shade
    draw_rect(px, x0, y1, x1, y1, C_SOCK_M)
    if x1 - x0 >= 4:
        px[x0, y1] = C_SOCK_S
        px[x1, y1] = C_SOCK_S


def draw_giga_baby_head(px, cx, hy, face_mode="idle", tuft_dx=0, look_dx=0):
    """
    Draw Docha's HUGE chubby Boss Baby head (~22px wide x 22px tall!).
    hy = top of bald baby cranium (~15..16 on idle).
    """
    # Huge round chubby baby skull & cheeks
    # Upper cranium (slightly narrower than chubby lower cheeks -> authentic baby silhouette!)
    draw_ellipse_fill(px, cx, hy + 8, 9.5, 8.2, C_SKIN_M)
    # Giant squishy chubby cheeks (wider at lower face!)
    draw_ellipse_fill(px, cx, hy + 13, 11.2, 7.6, C_SKIN_M)

    # Soft forehead & cheek lighting
    draw_ellipse_fill(px, cx - 1, hy + 6, 6.8, 4.6, C_SKIN_H)
    draw_ellipse_fill(px, cx - 4, hy + 13, 4.5, 3.8, C_SKIN_H)
    draw_ellipse_fill(px, cx + 3, hy + 13, 4.5, 3.8, C_SKIN_H)

    # Double-chin / lower jaw shading
    draw_rect(px, cx - 6, hy + 19, cx + 6, hy + 20, C_SKIN_S)
    draw_rect(px, cx - 3, hy + 19, cx + 3, hy + 19, C_SKIN_M)

    # Cute tiny round baby ears
    draw_rect(px, cx - 11, hy + 9, cx - 10, hy + 12, C_SKIN_S)
    px[cx - 10, hy + 10] = C_SKIN_M
    draw_rect(px, cx + 10, hy + 9, cx + 11, hy + 12, C_SKIN_S)
    px[cx + 10, hy + 10] = C_SKIN_M

    # Soft wispy sandy-blonde baby hair on temples & crown
    # Side wisps
    for sx in (-1, 1):
        draw_rect(px, cx + sx * 8, hy + 3, cx + sx * 9, hy + 8, C_HAIR_M)
        px[cx + sx * 7, hy + 2] = C_HAIR_H
        px[cx + sx * 9, hy + 5] = C_HAIR_S
    # Thin wispy baby bangs along top hairline
    draw_rect(px, cx - 6, hy + 1, cx + 6, hy + 2, C_HAIR_H)
    draw_rect(px, cx - 4, hy, cx + 4, hy + 1, C_HAIR_M)
    px[cx - 2, hy + 2] = C_HAIR_M
    px[cx + 2, hy + 2] = C_HAIR_M

    # ICONIC TINY BLONDE TOP-KNOT / SPROUT TUFT sticking up on top of her head!
    tx = cx + tuft_dx
    px[tx, hy - 1] = C_HAIR_S
    px[tx - 1, hy - 1] = C_HAIR_M
    px[tx + 1, hy - 1] = C_HAIR_M
    px[tx, hy - 2] = C_HAIR_M
    px[tx + (1 if tuft_dx >= 0 else -1), hy - 2] = C_HAIR_H
    px[tx + (1 if tuft_dx >= 0 else -1), hy - 3] = C_HAIR_H
    px[tx + (2 if tuft_dx >= 0 else -2), hy - 3] = C_HAIR_M

    # --- ICONIC STERN BOSS BABY FACE ---
    ex_l = cx - 5 + look_dx
    ex_r = cx + 3 + look_dx
    ey = hy + 10
    nx = cx + look_dx

    # Big rosy pink baby cheeks
    draw_rect(px, cx - 9, ey + 3, cx - 7, ey + 4, C_CHEEK)
    draw_rect(px, cx + 7, ey + 3, cx + 9, ey + 4, C_CHEEK)

    # Cute tiny upturned baby button nose
    px[nx, ey + 2] = C_SKIN_D
    px[nx + 1, ey + 2] = C_SKIN_S
    px[nx, ey + 1] = C_SKIN_H

    if face_mode in ("idle", "walk"):
        # Furrowed V-shaped stern Boss Baby eyebrows (just like DOCHA.png!)
        px[ex_l - 1, ey - 2] = C_HAIR_S
        px[ex_l, ey - 2] = C_HAIR_S
        px[ex_l + 1, ey - 1] = C_HAIR_S
        px[ex_l + 2, ey - 1] = OUTLINE

        px[ex_r - 1, ey - 1] = OUTLINE
        px[ex_r, ey - 1] = C_HAIR_S
        px[ex_r + 1, ey - 2] = C_HAIR_S
        px[ex_r + 2, ey - 2] = C_HAIR_S

        # Stern narrowed glaring boss eyes
        draw_rect(px, ex_l, ey, ex_l + 2, ey + 1, OUTLINE)
        px[ex_l, ey] = C_WHITE  # sharp little glare highlight
        draw_rect(px, ex_r, ey, ex_r + 2, ey + 1, OUTLINE)
        px[ex_r, ey] = C_WHITE

        # Iconic downturned Boss Baby pout!
        px[nx - 3, ey + 6] = C_SKIN_D
        px[nx - 2, ey + 5] = OUTLINE
        px[nx - 1, ey + 5] = OUTLINE
        px[nx, ey + 5] = OUTLINE
        px[nx + 1, ey + 5] = OUTLINE
        px[nx + 2, ey + 5] = OUTLINE
        px[nx + 3, ey + 6] = C_SKIN_D
        # Plump lower lip highlight right under pout
        draw_rect(px, nx - 1, ey + 6, nx + 1, ey + 6, C_LIP_H)
        px[nx - 2, ey + 6] = C_LIP_M
        px[nx + 2, ey + 6] = C_LIP_M

    elif face_mode == "blink":
        # Stern furrowed brows + closed flat boss eyelids
        px[ex_l, ey - 2] = C_HAIR_S
        px[ex_l + 1, ey - 1] = C_HAIR_S
        px[ex_r, ey - 1] = C_HAIR_S
        px[ex_r + 1, ey - 2] = C_HAIR_S
        draw_rect(px, ex_l, ey + 1, ex_l + 2, ey + 1, OUTLINE)
        draw_rect(px, ex_r, ey + 1, ex_r + 2, ey + 1, OUTLINE)
        # Same stern pout
        draw_rect(px, nx - 2, ey + 5, nx + 2, ey + 5, OUTLINE)
        draw_rect(px, nx - 1, ey + 6, nx + 1, ey + 6, C_LIP_H)

    elif face_mode == "hurt":
        # Comically shocked HUGE wide round eyes + puffed pink cheeks + shocked baby 'O' mouth!
        draw_rect(px, ex_l - 1, ey - 3, ex_l + 2, ey - 3, C_HAIR_S)
        draw_rect(px, ex_r, ey - 3, ex_r + 3, ey - 3, C_HAIR_S)
        # Big round white shocked eyes
        draw_rect(px, ex_l - 1, ey - 1, ex_l + 2, ey + 2, C_WHITE)
        draw_rect(px, ex_r - 1, ey - 1, ex_r + 2, ey + 2, C_WHITE)
        # Tiny shocked pupils
        px[ex_l + 1, ey] = OUTLINE
        px[ex_l + 1, ey + 1] = OUTLINE
        px[ex_r, ey] = OUTLINE
        px[ex_r, ey + 1] = OUTLINE
        # Extra puffed pink cheeks
        draw_rect(px, cx - 10, ey + 3, cx - 6, ey + 5, C_CHEEK)
        draw_rect(px, cx + 6, ey + 3, cx + 10, ey + 5, C_CHEEK)
        # Open crying-shocked mouth
        draw_rect(px, nx - 2, ey + 4, nx + 2, ey + 7, C_MOUTH_R)
        draw_rect(px, nx - 2, ey + 4, nx + 2, ey + 4, OUTLINE)
        draw_rect(px, nx - 2, ey + 7, nx + 2, ey + 7, OUTLINE)
        px[nx - 3, ey + 5] = OUTLINE
        px[nx - 3, ey + 6] = OUTLINE
        px[nx + 3, ey + 5] = OUTLINE
        px[nx + 3, ey + 6] = OUTLINE

    elif face_mode == "brace":
        # Tightly squeezed '> <' grumpy baby eyes + mega frown
        px[ex_l, ey - 1] = OUTLINE
        px[ex_l + 1, ey] = OUTLINE
        px[ex_l + 2, ey] = OUTLINE
        px[ex_l, ey + 1] = OUTLINE

        px[ex_r + 2, ey - 1] = OUTLINE
        px[ex_r + 1, ey] = OUTLINE
        px[ex_r, ey] = OUTLINE
        px[ex_r + 2, ey + 1] = OUTLINE

        # Grumpy squished pout
        draw_rect(px, nx - 3, ey + 6, nx + 3, ey + 6, OUTLINE)
        draw_rect(px, nx - 2, ey + 5, nx + 2, ey + 5, OUTLINE)
        draw_rect(px, nx - 1, ey + 7, nx + 1, ey + 7, C_LIP_M)


def draw_standing_docha(
    paddle_top_y,
    body_dy=0,
    head_dy=0,
    waddle_dx=0,
    tuft_dx=0,
    face_mode="idle",
    leg_pose="stand",
    fx_mode=None,
):
    """Draw a 48x64 Giga-Baby detached-paddle frame of DOCHA."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()

    cx = 24 + waddle_dx
    # Hands stay firmly anchored underneath the detached paddle!
    hand_y = paddle_top_y + 7
    sh_y = 37 + body_dy
    hip_y = 50 + body_dy
    floor_y = 59

    # --- 1. SHORT TODDLER LEGS (BEIGE LEGGINGS) & CHUBBY WHITE SOCKS (NO SHOES!) ---
    if leg_pose == "stand":
        # Chubby diaper/hip beige base
        draw_rect(px, cx - 8, hip_y - 1, cx + 8, hip_y + 2, C_PANTS_M)
        draw_rect(px, cx - 6, hip_y, cx + 6, hip_y + 1, C_PANTS_H)
        # Left toddler leg + plump white sock
        draw_rect(px, cx - 8, hip_y + 1, cx - 2, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx - 7, hip_y + 1, cx - 4, floor_y - 4, C_PANTS_H)
        draw_chubby_sock(px, cx - 9, floor_y - 3, cx - 2, floor_y)
        # Right toddler leg + plump white sock
        draw_rect(px, cx + 2, hip_y + 1, cx + 8, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx + 3, hip_y + 1, cx + 6, floor_y - 4, C_PANTS_H)
        draw_chubby_sock(px, cx + 2, floor_y - 3, cx + 9, floor_y)
    elif leg_pose == "hurt_jump":
        # Legs kicked up in the air in white socks!
        draw_rect(px, cx - 8, hip_y - 2, cx + 8, hip_y + 1, C_PANTS_M)
        draw_rect(px, cx - 10, hip_y, cx - 3, floor_y - 6, C_PANTS_M)
        draw_chubby_sock(px, cx - 12, floor_y - 6, cx - 5, floor_y - 3)
        draw_rect(px, cx + 3, hip_y, cx + 10, floor_y - 6, C_PANTS_M)
        draw_chubby_sock(px, cx + 5, floor_y - 6, cx + 12, floor_y - 3)
    elif leg_pose == "wide_brace":
        # Wide toddler balance stance
        draw_rect(px, cx - 9, hip_y - 1, cx + 9, hip_y + 2, C_PANTS_M)
        draw_rect(px, cx - 11, hip_y + 1, cx - 4, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx + 4, hip_y + 1, cx + 11, floor_y - 4, C_PANTS_M)
        draw_chubby_sock(px, cx - 13, floor_y - 3, cx - 5, floor_y)
        draw_chubby_sock(px, cx + 5, floor_y - 3, cx + 13, floor_y)
    elif isinstance(leg_pose, tuple):
        # Comical penguin-baby waddle! (l_dx, l_dy, r_dx, r_dy)
        l_dx, l_dy, r_dx, r_dy = leg_pose
        draw_rect(px, cx - 8, hip_y - 1, cx + 8, hip_y + 2, C_PANTS_M)
        draw_rect(px, cx - 6, hip_y, cx + 6, hip_y + 1, C_PANTS_H)
        # Left leg + white sock
        lx = cx - 5 + l_dx
        draw_rect(px, lx - 3, hip_y + 1, lx + 3, floor_y - 4 + l_dy, C_PANTS_S if l_dy < 0 else C_PANTS_M)
        draw_rect(px, lx - 2, hip_y + 1, lx + 1, floor_y - 4 + l_dy, C_PANTS_H if l_dy == 0 else C_PANTS_M)
        draw_chubby_sock(px, lx - 4, floor_y - 3 + l_dy, lx + 3, floor_y + l_dy)
        # Right leg + white sock
        rx = cx + 5 + r_dx
        draw_rect(px, rx - 3, hip_y + 1, rx + 3, floor_y - 4 + r_dy, C_PANTS_M)
        draw_rect(px, rx - 1, hip_y + 1, rx + 2, floor_y - 4 + r_dy, C_PANTS_H)
        draw_chubby_sock(px, rx - 3, floor_y - 3 + r_dy, rx + 4, floor_y + r_dy)

    # --- 2. SHORT CHUBBY STRIPED ARMS RAISED HIGH HOLDING THE PADDLE ---
    # Hands stay fixed near x=11 and x=37 to grip under the paddle while her head bobs/waddles!
    for side, fist_x in [(-1, 11), (1, 37)]:
        sx = cx + side * 9
        sy = sh_y + 3
        # Curve slightly outward around her giant chubby baby head!
        elbow_x = fist_x + side * 2
        elbow_y = int(round((sy + hand_y) * 0.54))
        draw_striped_arm(px, sx, sy, elbow_x, elbow_y, half_w=2)
        draw_striped_arm(px, elbow_x, elbow_y, fist_x, hand_y + 3, half_w=2)
        # Cute round chubby baby fists gripping bottom of paddle
        draw_rect(px, fist_x - 2, hand_y, fist_x + 2, hand_y + 3, C_SKIN_M)
        draw_rect(px, fist_x - 1, hand_y, fist_x + 1, hand_y + 1, C_SKIN_H)
        draw_rect(px, fist_x - 2, hand_y + 3, fist_x + 2, hand_y + 3, C_SKIN_S)

    # --- 3. CHUBBY SHORT TODDLER TORSO IN CORAL-RED & WHITE STRIPED SHIRT ---
    # Cute rounded toddler tummy (wider at lower belly!)
    for y in range(sh_y, hip_y + 1):
        rel = y - sh_y
        # Slight pear-shaped toddler belly swell
        half_w = 9 if rel < 3 else (10 if rel < 11 else 9)
        is_red = (rel // 2) % 2 == 0
        for x in range(cx - half_w, cx + half_w + 1):
            if 0 <= x < 48 and 0 <= y < 64:
                dist = abs(x - cx)
                if is_red:
                    if dist >= half_w - 1 or y == hip_y:
                        col = C_STRIPE_RS
                    elif dist <= 4 and rel >= 3:
                        col = C_STRIPE_RH
                    else:
                        col = C_STRIPE_RM
                else:
                    if dist >= half_w - 1 or y == hip_y:
                        col = C_STRIPE_WS
                    elif dist <= 4 and rel >= 2:
                        col = C_STRIPE_WH
                    else:
                        col = C_STRIPE_WM
                px[x, y] = col

    # Little cream neckline trim
    draw_rect(px, cx - 4, sh_y, cx + 4, sh_y + 1, C_STRIPE_WH)

    # --- 4. HUGE CHUBBY BOSS BABY HEAD ---
    hy = 15 + body_dy + head_dy
    draw_giga_baby_head(
        px,
        cx,
        hy,
        face_mode=face_mode,
        tuft_dx=tuft_dx,
        look_dx=(1 if waddle_dx > 0 else (-1 if waddle_dx < 0 else 0)),
    )

    outlined = add_pixel_outline(im)
    opx = outlined.load()

    if fx_mode == "hurt_fx":
        for bx in (42, 45):
            for by in range(14, 21):
                opx[bx, by] = C_FX_L if by < 18 else C_FX_P
            opx[bx, 22] = C_FX_L
    elif fx_mode == "dust":
        for dx, dy in [(6, 58), (7, 57), (8, 59), (41, 58), (40, 57), (39, 59)]:
            opx[dx, dy] = C_FX_L

    return outlined


def draw_docha_defeat_frame(stage):
    """
    Draw Defeat frames 2 & 3 (paddle_top_y = 33, 34 -> paddle bottom = 42, 43):
    Plopped flat on the floor on her butt with legs kicked forward in CHUBBY WHITE SOCKS
    (just like her iconic ball-pit pose in DOCHA.png!) while the paddle rests right above her giant head!
    """
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()
    cx = 24
    squish = 0 if stage == 2 else 1

    # Top of head rests right under paddle bottom (y=42 or y=43)
    head_top = 41 + squish

    # 1. Splayed striped toddler arms resting out on floor to the sides
    draw_striped_arm(px, cx - 10, 52 + squish, cx - 17, 55, half_w=2)
    draw_striped_arm(px, cx + 10, 52 + squish, cx + 17, 55, half_w=2)
    # Little chubby baby hands splayed out on the floor
    draw_rect(px, cx - 20, 54, cx - 17, 57, C_SKIN_M)
    draw_rect(px, cx - 19, 54, cx - 18, 55, C_SKIN_H)
    draw_rect(px, cx + 17, 54, cx + 20, 57, C_SKIN_M)
    draw_rect(px, cx + 18, 54, cx + 19, 55, C_SKIN_H)

    # 2. Seated striped toddler torso slumped down on floor (y=51..58)
    for y in range(50 + squish, 59):
        is_red = ((y - 50) // 2) % 2 == 0
        for x in range(cx - 11, cx + 12):
            dist = abs(x - cx)
            if is_red:
                col = C_STRIPE_RS if dist >= 9 else (C_STRIPE_RH if dist <= 4 else C_STRIPE_RM)
            else:
                col = C_STRIPE_WS if dist >= 9 else (C_STRIPE_WH if dist <= 4 else C_STRIPE_WM)
            px[x, y] = col

    # 3. ICONIC DOCHA.PNG POSE: BEIGE LEGGINGS & BIG CHUBBY WHITE SOCKS KICKED FORWARD!
    # Left leg kicked out forward-left
    draw_rect(px, cx - 14, 54, cx - 6, 59, C_PANTS_M)
    draw_rect(px, cx - 13, 54, cx - 8, 56, C_PANTS_H)
    # Crisp dark separation around kicked-forward left white sock sole
    draw_rect(px, cx - 17, 51, cx - 9, 59, OUTLINE)
    draw_rect(px, cx - 16, 52, cx - 10, 59, C_SOCK_H)
    draw_rect(px, cx - 15, 53, cx - 11, 57, C_SOCK_M)
    draw_rect(px, cx - 15, 52, cx - 11, 53, C_SOCK_H)
    draw_rect(px, cx - 15, 58, cx - 11, 59, C_SOCK_S)
    px[cx - 16, 52] = C_SOCK_M  # rounded top-left toe corner

    # Right leg kicked out forward-right
    draw_rect(px, cx + 6, 54, cx + 14, 59, C_PANTS_M)
    draw_rect(px, cx + 8, 54, cx + 13, 56, C_PANTS_H)
    # Crisp dark separation around kicked-forward right white sock sole
    draw_rect(px, cx + 9, 51, cx + 17, 59, OUTLINE)
    draw_rect(px, cx + 10, 52, cx + 16, 59, C_SOCK_H)
    draw_rect(px, cx + 11, 53, cx + 15, 57, C_SOCK_M)
    draw_rect(px, cx + 11, 52, cx + 15, 53, C_SOCK_H)
    draw_rect(px, cx + 11, 58, cx + 15, 59, C_SOCK_S)
    px[cx + 16, 52] = C_SOCK_M  # rounded top-right toe corner

    # 4. HUGE SQUISHED CHUBBY BABY HEAD sitting right on top of her slumped torso (y=41..55)
    draw_ellipse_fill(px, cx, head_top + 7, 10.6, 6.8, C_SKIN_M)
    draw_ellipse_fill(px, cx, head_top + 9, 11.4, 5.5, C_SKIN_M)
    draw_ellipse_fill(px, cx - 2, head_top + 5, 6.2, 3.0, C_SKIN_H)
    # Rosy cheeks
    draw_rect(px, cx - 9, head_top + 8, cx - 7, head_top + 9, C_CHEEK)
    draw_rect(px, cx + 7, head_top + 8, cx + 9, head_top + 9, C_CHEEK)
    # Blonde hairline + squished sideways hair tuft peeking out
    draw_rect(px, cx - 6, head_top + 1, cx + 6, head_top + 2, C_HAIR_H)
    draw_rect(px, cx - 9, head_top + 3, cx - 8, head_top + 6, C_HAIR_M)
    draw_rect(px, cx + 8, head_top + 3, cx + 9, head_top + 6, C_HAIR_M)
    # Squished sideways tuft on top
    px[cx, head_top] = C_HAIR_M
    px[cx + 1, head_top] = C_HAIR_H
    px[cx + 2, head_top - 1] = C_HAIR_H

    ey = head_top + 6
    if stage == 2:
        # Stunned X / dizzy wide shocked boss eyes right as she plops!
        draw_rect(px, cx - 6, ey - 1, cx - 3, ey + 1, C_WHITE)
        draw_rect(px, cx + 3, ey - 1, cx + 6, ey + 1, C_WHITE)
        px[cx - 5, ey] = OUTLINE
        px[cx + 4, ey] = OUTLINE
        # Tiny nose + shocked open pout
        px[cx, ey + 2] = C_SKIN_D
        draw_rect(px, cx - 2, ey + 4, cx + 2, ey + 5, C_MOUTH_R)
        draw_rect(px, cx - 2, ey + 3, cx + 2, ey + 3, OUTLINE)
    else:
        # Ultra-grumpy defeated Boss Baby squint & mega pout!
        px[cx - 6, ey - 1] = C_HAIR_S
        px[cx - 5, ey] = C_HAIR_S
        px[cx + 5, ey] = C_HAIR_S
        px[cx + 6, ey - 1] = C_HAIR_S
        draw_rect(px, cx - 6, ey + 1, cx - 3, ey + 1, OUTLINE)
        draw_rect(px, cx + 3, ey + 1, cx + 6, ey + 1, OUTLINE)
        # Mega downturned Boss Baby frown
        draw_rect(px, cx - 3, ey + 4, cx + 3, ey + 4, OUTLINE)
        px[cx - 4, ey + 5] = OUTLINE
        px[cx + 4, ey + 5] = OUTLINE
        draw_rect(px, cx - 1, ey + 5, cx + 1, ey + 5, C_LIP_H)

    outlined = add_pixel_outline(im)
    opx = outlined.load()

    if stage == 2:
        # Plop impact dust puffs!
        for dx, dy in [(5, 58), (6, 56), (42, 58), (41, 56)]:
            opx[dx, dy] = C_FX_L
    elif stage == 3:
        # Classic comic gloom lines floating above right!
        for idx, gx in enumerate([34, 36, 38, 40]):
            top_g = 21 - (idx % 2) * 3
            for gy in range(top_g, 31):
                opx[gx, gy] = C_FX_L if gy < 26 else C_FX_P

    return outlined


def build_docha_body_sheet():
    SKINS_DIR.mkdir(parents=True, exist_ok=True)
    # 384x256: 8 cols x 4 rows of 48x64 frames
    sheet = Image.new("RGBA", (48 * 8, 64 * 4), (0, 0, 0, 0))

    # Row 0: IDLE (4 frames, paddle_top_y = [3, 3, 3, 3])
    idle_frames = [
        draw_standing_docha(3, body_dy=0, head_dy=0, tuft_dx=0, face_mode="idle"),
        draw_standing_docha(3, body_dy=1, head_dy=0, tuft_dx=1, face_mode="idle"),
        draw_standing_docha(3, body_dy=1, head_dy=1, tuft_dx=1, face_mode="blink"),
        draw_standing_docha(3, body_dy=0, head_dy=0, tuft_dx=-1, face_mode="idle"),
    ]
    for i, fr in enumerate(idle_frames):
        sheet.alpha_composite(fr, (i * 48, 0))

    # Row 1: WALK / RUN (8 frames of hilarious waddling baby toddle in white socks!)
    # (waddle_dx, body_dy, head_dy, tuft_dx, (l_dx, l_dy, r_dx, r_dy))
    waddle_poses = [
        (-1, 0, 0, -1, (-2, -2, 1, 0)),
        (-1, -1, 0, -2, (-1, -3, 1, 0)),
        (0, 0, 1, -1, (0, -1, 0, 0)),
        (0, 1, 0, 0, (1, 0, 1, 0)),
        (1, 0, 0, 1, (-1, 0, 2, -2)),
        (1, -1, 0, 2, (-1, 0, 1, -3)),
        (0, 0, 1, 1, (0, 0, 0, -1)),
        (0, 1, 0, 0, (-1, 0, -1, 0)),
    ]
    for i, (wdx, bdy, hdy, tdx, lpose) in enumerate(waddle_poses):
        fr = draw_standing_docha(
            3,
            body_dy=bdy,
            head_dy=hdy,
            waddle_dx=wdx,
            tuft_dx=tdx,
            face_mode="walk",
            leg_pose=lpose,
        )
        sheet.alpha_composite(fr, (i * 48, 64))

    # Row 2: HURT (4 frames, exact same paddle_top_y = [5, 1, 2, 4])
    hurt_frames = [
        draw_standing_docha(5, body_dy=1, head_dy=1, tuft_dx=-1, face_mode="hurt"),
        draw_standing_docha(1, body_dy=-2, head_dy=-1, tuft_dx=2, face_mode="hurt", leg_pose="hurt_jump", fx_mode="hurt_fx"),
        draw_standing_docha(2, body_dy=-1, head_dy=0, tuft_dx=-2, face_mode="hurt", leg_pose="wide_brace", fx_mode="dust"),
        draw_standing_docha(4, body_dy=0, head_dy=1, tuft_dx=0, face_mode="brace"),
    ]
    for i, fr in enumerate(hurt_frames):
        sheet.alpha_composite(fr, (i * 48, 128))

    # Row 3: DEFEAT (4 frames, paddle_top_y = [6, 13, 33, 34])
    defeat_frames = [
        draw_standing_docha(6, body_dy=2, head_dy=1, tuft_dx=-1, face_mode="hurt", leg_pose="wide_brace"),
        draw_standing_docha(13, body_dy=6, head_dy=2, tuft_dx=1, face_mode="brace", leg_pose="wide_brace"),
        draw_docha_defeat_frame(2),
        draw_docha_defeat_frame(3),
    ]
    for i, fr in enumerate(defeat_frames):
        sheet.alpha_composite(fr, (i * 48, 192))

    sheet.save(SKINS_DIR / "docha-body-sheet.png")

    # Metadata matching SergeyPlayer.js / guest2-body-sheet.json contract!
    # Math: paddle_top_y = 60 + offsetY - 4.5  =>  offsetY = paddle_top_y - 55.5
    # idle: 3 -> -52.5, run: 3 -> -52.5, hurt: [5,1,2,4] -> [-50.5,-54.5,-53.5,-51.5]
    # defeat: [6,13,33,34] -> [-49.5,-42.5,-22.5,-21.5]
    meta = {
        "frameWidth": 48,
        "frameHeight": 64,
        "defaultScale": 2.0,
        "columns": 8,
        "rows": 4,
        "origin": {
            "x": 0.5,
            "y": 0.9375,
        },
        "paddle": {
            "offsetX": 0,
            "offsetY": -52.5,
            "baseWidth": 54,
            "minWidth": 30,
            "maxWidth": 84,
            "height": 9,
            "capWidth": 8,
            "frameOffsetsY": {
                "idle": [-52.5, -52.5, -52.5, -52.5],
                "run": [-52.5, -52.5, -52.5, -52.5, -52.5, -52.5, -52.5, -52.5],
                "hurt": [-50.5, -54.5, -53.5, -51.5],
                "defeat": [-49.5, -42.5, -22.5, -21.5],
            },
        },
        "animations": {
            "idle": {
                "row": 0,
                "frames": [0, 1, 2, 3],
                "frameRate": 6,
                "repeat": -1,
            },
            "run": {
                "row": 1,
                "frames": [8, 9, 10, 11, 12, 13, 14, 15],
                "frameRate": 12,
                "repeat": -1,
            },
            "hurt": {
                "row": 2,
                "frames": [16, 17, 18, 19],
                "frameRate": 9,
                "repeat": 0,
            },
            "defeat": {
                "row": 3,
                "frames": [24, 25, 26, 27],
                "frameRate": 7,
                "repeat": 0,
            },
        },
    }
    (SKINS_DIR / "docha-body-sheet.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # 3x preview with subtle paddle guide bars so visual QA can verify hand/paddle alignment!
    sc = 3
    prev = Image.new("RGBA", (384 * sc, 256 * sc), (24, 21, 44, 255))
    # Subtle grid cells & ghost paddle indicator bars in preview only
    pd = ImageDraw.Draw(prev)
    row_paddle_ys = [
        [3, 3, 3, 3],
        [3, 3, 3, 3, 3, 3, 3, 3],
        [5, 1, 2, 4],
        [6, 13, 33, 34],
    ]
    for r, pys in enumerate(row_paddle_ys):
        for c, py in enumerate(pys):
            ox = c * 48 * sc
            oy = r * 64 * sc
            pd.rectangle(
                [ox + 6 * sc, oy + py * sc, ox + 42 * sc, oy + (py + 9) * sc],
                fill=(76, 62, 126, 95),
                outline=(140, 118, 214, 160),
            )
    prev.alpha_composite(sheet.resize((384 * sc, 256 * sc), Image.NEAREST))
    prev.save(SKINS_DIR / "docha-body-preview.png")
    print("Built docha-body-sheet.png (384x256) + JSON + preview.")


# =============================================================================
# PART B: CUSTOM BALL-PIT 5-LAYER D20 PORTRAITS (64x64 -> 192x192 NEAREST)
# =============================================================================

BALL_PALETTES = {
    "red":    ((238, 62, 34, 255),  (178, 32, 18, 255),  (255, 148, 108, 255)),
    "orange": ((252, 118, 24, 255), (196, 68, 12, 255),  (255, 186, 108, 255)),
    "yellow": ((252, 212, 38, 255), (204, 148, 14, 255), (255, 244, 158, 255)),
    "blue":   ((38, 124, 238, 255), (20, 74, 174, 255),  (132, 198, 255, 255)),
    "green":  ((84, 196, 56, 255),  (44, 134, 28, 255),  (162, 238, 128, 255)),
    "purple": ((144, 78, 224, 255), (92, 40, 162, 255),  (204, 158, 255, 255)),
    "gold":   ((255, 214, 62, 255), (208, 140, 16, 255), (255, 250, 196, 255)),
}


def tint_col(col, mode):
    r, g, b, a = col
    if mode == "wait":
        return col
    if mode == "crit-fail":
        # Dramatic dark crimson storm tint
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        nr = int(min(255, r * 0.58 + 86))
        ng = int(max(0, g * 0.24 + lum * 0.08))
        nb = int(max(0, b * 0.28 + lum * 0.10))
        return (nr, ng, nb, a)
    if mode == "poker":
        # Desaturated cool moody slate/grey tint
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        nr = int(r * 0.28 + lum * 0.52 + 10)
        ng = int(g * 0.30 + lum * 0.54 + 14)
        nb = int(min(255, b * 0.34 + lum * 0.58 + 24))
        return (nr, ng, nb, a)
    if mode == "success":
        # Bright joyful emerald/teal-lit festive tint
        nr = int(min(255, r * 0.90 + 10))
        ng = int(min(255, g * 1.04 + 26))
        nb = int(min(255, b * 0.98 + 22))
        return (nr, ng, nb, a)
    if mode == "crit-success":
        # Warm radiant golden glow!
        nr = int(min(255, r * 0.96 + 38))
        ng = int(min(255, g * 0.94 + 28))
        nb = int(min(255, b * 0.72 + 12))
        return (nr, ng, nb, a)
    return col


def draw_pixel_ball(im, cx, cy, r, palette_name, mode="wait", outline_col=OUTLINE):
    """Draw a crisp glossy pixel-art plastic ball-pit ball on a 64x64 RGBA image."""
    px = im.load()
    w, h = im.size
    mid, dark, hi = [tint_col(c, mode) for c in BALL_PALETTES[palette_name]]
    spec = (255, 252, 255, 255) if mode != "poker" else (216, 224, 238, 255)

    for y in range(max(0, int(cy - r - 1)), min(h, int(cy + r + 2))):
        for x in range(max(0, int(cx - r - 1)), min(w, int(cx + r + 2))):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= (r + 0.85) ** 2 and d2 > (r - 0.15) ** 2:
                px[x, y] = outline_col
            elif d2 <= (r - 0.15) ** 2:
                # Bottom-right curved shadow crescent
                if (dx + dy) > r * 0.48 or dx > r * 0.55 or dy > r * 0.55:
                    px[x, y] = dark
                elif (dx + dy) < -r * 0.35:
                    px[x, y] = hi
                else:
                    px[x, y] = mid
    # Crisp glossy specular pixel dot on upper-left
    sx = int(round(cx - r * 0.36))
    sy = int(round(cy - r * 0.36))
    if 0 <= sx < w and 0 <= sy < h:
        px[sx, sy] = spec
        if r >= 5 and 0 <= sx + 1 < w:
            px[sx + 1, sy] = hi


def draw_sparkle(px, cx, cy, size, col_main, col_core=(255, 255, 255, 255)):
    """Draw a crisp 4-point pixel sparkle."""
    for d in range(-size, size + 1):
        if 0 <= cx + d < 64 and 0 <= cy < 64:
            px[cx + d, cy] = col_main
        if 0 <= cx < 64 and 0 <= cy + d < 64:
            px[cx, cy + d] = col_main
    if 0 <= cx < 64 and 0 <= cy < 64:
        px[cx, cy] = col_core


def build_ball_pit_bg(mode):
    """Create a 64x64 custom Docha ball-pit background tailored to each D20 emotion."""
    size = 64
    im = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    px = im.load()

    # 1. Backdrop sky/room behind the pink pool rim
    for y in range(size):
        for x in range(size):
            if mode == "wait":
                # Warm dark-plum arcade nursery wall
                px[x, y] = (46, 34, 72, 255) if y < 10 else (34, 26, 56, 255)
            elif mode == "crit-fail":
                # Dramatic crimson alarm radial burst!
                ang = math.atan2(y - 30, x - 30)
                ray = int((ang + math.pi) / (math.pi / 6)) % 2
                px[x, y] = (146, 22, 46, 255) if ray == 0 else (74, 12, 30, 255)
            elif mode == "poker":
                # Flat overcast slate
                px[x, y] = (42, 46, 62, 255)
            elif mode == "success":
                # Bright joyful emerald/teal backdrop
                px[x, y] = (20, 98, 92, 255) if (y // 4) % 2 == 0 else (28, 114, 104, 255)
            elif mode == "crit-success":
                # Radiant royal-purple & golden sunburst rays!
                ang = math.atan2(y - 28, x - 30)
                ray = int((ang + math.pi) / (math.pi / 8)) % 2
                px[x, y] = (255, 212, 62, 255) if ray == 0 else (110, 48, 174, 255)

    # 2. Curved Pink Inflatable Pool Rim (iconic DOCHA.png vibe!)
    rim_hi = tint_col((252, 172, 194, 255), mode)
    rim_mid = tint_col((236, 122, 152, 255), mode)
    rim_sh = tint_col((182, 72, 102, 255), mode)
    for x in range(size):
        # Gentle concave-down arc of inflatable pool edge behind her
        arc_y = int(round(6 + ((x - 32) / 34.0) ** 2 * 7))
        if mode == "crit-success":
            # Keep top corners open for epic golden sunburst rays!
            arc_y += 4
        for y in range(arc_y, min(size, arc_y + 10)):
            rel = y - arc_y
            if rel == 0:
                px[x, y] = OUTLINE
            elif rel in (1, 2):
                px[x, y] = rim_hi
            elif rel <= 6:
                px[x, y] = rim_mid
            elif rel <= 8:
                px[x, y] = rim_sh
            else:
                px[x, y] = OUTLINE
        # Interior dark-pink pool pit fill below rim
        pit_bg = tint_col((92, 40, 68, 255), mode)
        for y in range(min(size, arc_y + 10), size):
            if mode == "crit-success":
                # Blend sunburst rays slightly into upper pit!
                if y < 24:
                    continue
            px[x, y] = pit_bg

    # 3. Packed colorful glossy pixel balls inside the dry ball pit!
    # Back row -> mid row -> lower row (carefully arranged around Docha's silhouette)
    jitter = 1 if mode == "crit-fail" else 0
    balls = [
        # Upper rim row
        (6, 16, 6, "yellow"),
        (16, 14, 6, "orange"),
        (28, 14, 5, "red"),
        (39, 15, 6, "green"),
        (50, 15, 6, "blue"),
        (59, 18, 6, "yellow"),
        # Mid-upper row
        (4, 25, 6, "orange"),
        (13, 24, 5, "blue"),
        (36, 24, 5, "blue"),
        (46, 24, 6, "orange"),
        (57, 27, 6, "blue"),
        # Mid-lower row (peeking around cheeks, torso & raised fist)
        (6, 35, 6, "yellow"),
        (15, 35, 5, "green"),
        (41, 34, 6, "green"),
        (53, 37, 6, "red"),
        (61, 37, 5, "green"),
        # Bottom row
        (4, 46, 6, "blue"),
        (13, 47, 6, "green"),
        (47, 48, 6, "purple"),
        (58, 48, 6, "green"),
        (8, 57, 6, "green"),
        (56, 58, 6, "blue"),
    ]
    for idx, (bx, by, br, pal) in enumerate(balls):
        ox = jitter * (1 if idx % 2 == 0 else -1)
        oy = jitter * (-1 if idx % 3 == 0 else 1)
        if mode == "crit-success" and idx % 3 == 0:
            pal = "gold"
        draw_pixel_ball(im, bx + ox, by + oy, br, pal, mode=mode)

    # 4. Extra mood lighting overlay for crit-fail & crit-success!
    if mode == "crit-fail":
        # Sharp dark-crimson comic speed-lines radiating from center over the storm pit
        d = ImageDraw.Draw(im)
        for deg in range(0, 360, 30):
            rad = math.radians(deg)
            x0 = 28 + math.cos(rad) * 20
            y0 = 28 + math.sin(rad) * 20
            x1 = 28 + math.cos(rad) * 44
            y1 = 28 + math.sin(rad) * 44
            d.line([(x0, y0), (x1, y1)], fill=(238, 48, 72, 165), width=1)
    elif mode == "crit-success":
        # Golden rays shimmering cleanly in upper sky corners
        d = ImageDraw.Draw(im)
        for deg in range(-170, 0, 22):
            rad = math.radians(deg)
            x0 = 26 + math.cos(rad) * 16
            y0 = 24 + math.sin(rad) * 16
            x1 = 26 + math.cos(rad) * 45
            y1 = 24 + math.sin(rad) * 45
            d.line([(x0, y0), (x1, y1)], fill=(255, 236, 118, 210), width=1)
    elif mode == "success":
        # Soft luminous cyan/emerald halo behind head
        for y in range(6, 40):
            for x in range(8, 52):
                dist = math.hypot(x - 28, y - 26)
                if dist < 22:
                    r, g, b, a = px[x, y]
                    boost = int((1.0 - dist / 22.0) * 32)
                    px[x, y] = (min(255, r + boost // 2), min(255, g + boost), min(255, b + boost), a)

    return im


def build_docha_base_cutout():
    """
    Create crisp 64x64 pixel-art cutout of DOCHA from DOCHA.png:
    - Stern iconic Boss Baby face + cute blonde sprout tuft
    - Coral-red & white horizontal striped shirt across torso
    - Iconic raised Boss Baby fist on the right!
    - Transparent background + crisp 1px dark pixel outline
    Returns (base_outlined_64, fg_mask_64, face_anchors_dict).
    """
    ref = Image.open(PHOTO_REF).convert("RGBA")  # 495x697
    # Slight counter-clockwise straightening (+10 deg) around her face so eyes are level & adorable!
    rot = ref.rotate(10, resample=Image.BICUBIC, center=(245, 240))

    # Crop box (118, 112, 434, 428) -> 316x316
    # Leaves generous room above head (y=0..13 in 64x64) for blonde tuft & hovering Golden Boss Crown!
    crop_box = (118, 112, 434, 428)
    bust = rot.crop(crop_box).convert("RGBA")
    w, h = bust.size  # 316x316

    # Build clean foreground silhouette mask in 316x316 space:
    # (1) Baby head oval + blonde top-knot sprout
    # (2) Striped shirt torso across bottom
    # (3) Iconic raised striped sleeve + Boss Baby fist on the right!
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)

    # Head oval (in 64x64: x=10..38, y=14..38 -> in 316x316: x=50..188, y=68..188)
    md.ellipse((50, 66, 188, 188), fill=255)
    # Cute blonde top-knot hair sprout sticking up on top of head!
    md.polygon([(102, 74), (112, 44), (126, 46), (124, 74)], fill=255)
    # Striped shirt torso across lower half
    md.polygon([
        (26, 316),
        (36, 224),
        (68, 174),
        (194, 168),
        (246, 206),
        (256, 316),
    ], fill=255)
    # Raised striped sleeve + Boss Baby fist on the right!
    # Fist: x=232..294, y=82..140; Sleeve connecting down into torso: x=240..308, y=132..268
    md.ellipse((232, 82, 294, 142), fill=255)
    md.polygon([
        (238, 128),
        (296, 126),
        (308, 224),
        (292, 260),
        (234, 274),
        (232, 180),
    ], fill=255)

    # Color-aware ball-pit removal right along silhouette edges so ZERO background plastic balls bleed in!
    bpx = bust.load()
    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            if mpx[x, y] == 0:
                continue
            r, g, b, _ = bpx[x, y]
            # Saturated bright blue balls
            is_blue_ball = (b > r + 20 and b > g + 4)
            # Saturated bright green balls (including soft green edge fringe)
            is_green_ball = (g > r + 6 and g > b + 16)
            # Saturated vivid orange / red-orange / yellow balls
            is_orange_ball = (r > 130 and b < 68 and (r - b) > 95 and (r - g) > 36)
            is_yellow_ball = (r > 160 and g > 125 and b < 72 and (g - b) > 68)
            # Pink pool rim above head
            is_pink_rim = (y < 76 and r > 180 and g < 150 and (r - g) > 45)

            if is_blue_ball or is_green_ball or is_yellow_ball or is_pink_rim:
                mpx[x, y] = 0
                continue
            # Remove bright orange/red-orange balls outside the face/fist core
            # (catches left-head orange sliver & inner-sleeve orange sliver!)
            if is_orange_ball:
                in_face_core = ((x - 122) / 52.0) ** 2 + ((y - 130) / 50.0) ** 2 < 0.80
                in_fist_core = ((x - 266) / 22.0) ** 2 + ((y - 114) / 20.0) ** 2 < 0.72
                in_shirt_core = (y > 176 and 52 < x < 236)
                if not in_face_core and not in_fist_core and not in_shirt_core:
                    mpx[x, y] = 0
                    continue
            # Trim orange ball sliver hugging left edge of raised sleeve (x=230..255, y=130..185)
            if 230 <= x <= 255 and 130 <= y <= 185 and r > 140 and g < 85 and b < 65:
                mpx[x, y] = 0
                continue
            # Knock out dark shadow gap between head/shoulder and raised sleeve (orange/purple ball pocket)
            if 186 < x < 248 and 96 < y < 182:
                if (r > 140 and b < 65) or (r < 85 and g < 75 and b < 95):
                    mpx[x, y] = 0

    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.1))

    size = 64
    small_bust = bust.resize((size, size), Image.BILINEAR)
    small_mask = mask.resize((size, size), Image.BILINEAR)

    # Crisp vibrant pixel-art photo punch (matching build_skin2_assets.py)
    small_bust = ImageEnhance.Contrast(small_bust).enhance(1.18)
    small_bust = ImageEnhance.Color(small_bust).enhance(1.14)
    small_bust = ImageEnhance.Sharpness(small_bust).enhance(1.40)

    q_rgb = small_bust.convert("RGB").quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    qpx = q_rgb.load()
    smpx = small_mask.load()

    fg_base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fgpx = fg_base.load()
    for y in range(size):
        for x in range(size):
            if smpx[x, y] >= 128:
                fgpx[x, y] = qpx[x, y]

    # Clean up any 1-pixel isolated floating stray pixels in fg_base
    for y in range(1, size - 1):
        for x in range(1, size - 1):
            if fgpx[x, y][3] > 0:
                neighbors = sum(
                    1 for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    if fgpx[x + dx, y + dy][3] > 0
                )
                if neighbors <= 1:
                    fgpx[x, y] = (0, 0, 0, 0)

    # Reinforce cute blonde baby hair sprout pixel accents on top of head (x=21..25, y=10..13)
    for hx, hy, hc in [
        (22, 13, C_HAIR_M), (23, 13, C_HAIR_H),
        (22, 12, C_HAIR_M), (23, 12, C_HAIR_H),
        (23, 11, C_HAIR_H), (24, 10, C_HAIR_H), (24, 11, C_HAIR_M),
    ]:
        fgpx[hx, hy] = hc

    # Extend bottom striped shirt cleanly down to y=63 where bottom-left/right balls were masked
    for y in range(54, 64):
        for x in range(8, 52):
            if fgpx[x, y][3] == 0 and fgpx[x, y - 1][3] > 0:
                fgpx[x, y] = fgpx[x, y - 1]

    base_outlined = add_pixel_outline(fg_base)

    # Exact facial anchor points in 64x64 verified directly on base.png!
    anchors = {
        "EL": (21, 24),   # Left eye center
        "ER": (32, 25),   # Right eye center
        "M":  (27, 30),   # Pouty boss mouth center
        "HEAD_CX": 23,
        "HEAD_TOP": 13,
    }
    return base_outlined, fg_base, anchors


def build_docha_faces(fg_base, anchors):
    """Create the 5 expressive 64x64 face overlay layers aligned to Docha's real face."""
    size = 64
    fgpx = fg_base.load()
    EL = anchors["EL"]
    ER = anchors["ER"]
    MX, MY = anchors["M"]

    def empty():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # 1. face-wait.png: stern Boss Baby furrowed brow accent + crisp white eye glints
    face_wait = empty()
    fwd = ImageDraw.Draw(face_wait)
    fwd.line([(EL[0] - 2, EL[1] - 3), (EL[0] + 2, EL[1] - 2)], fill=(128, 92, 68, 210))
    fwd.line([(ER[0] - 2, ER[1] - 2), (ER[0] + 2, ER[1] - 3)], fill=(128, 92, 68, 210))
    # Tiny crisp white glint right inside both real stern eyes
    fwd.point((EL[0], EL[1]), fill=(255, 255, 255, 215))
    fwd.point((ER[0], ER[1]), fill=(255, 255, 255, 215))

    # 2. face-crit-fail.png: comically outraged / dramatic crying-pout Boss Baby!
    face_cf = empty()
    fcpd = ImageDraw.Draw(face_cf)
    fcf_px = face_cf.load()
    # Cool dread/shock wash across upper baby forehead (clipped to her head silhouette!)
    for y in range(13, 24):
        for x in range(11, 37):
            if fgpx[x, y][3] > 0:
                alpha = int((24 - y) / 11.0 * 115)
                fcf_px[x, y] = (48, 88, 198, alpha)
    # Wide shocked crying eyes + furrowed outraged brows + pooling cyan tears!
    for idx, (ex, ey) in enumerate([EL, ER]):
        if idx == 0:
            fcpd.line([(ex - 3, ey - 3), (ex + 2, ey - 2)], fill=(86, 54, 42, 255))
        else:
            fcpd.line([(ex - 2, ey - 2), (ex + 3, ey - 3)], fill=(86, 54, 42, 255))
        # Wide shocked sclera
        fcpd.rectangle([ex - 2, ey - 2, ex + 2, ey + 1], fill=(252, 252, 255, 255), outline=OUTLINE)
        # Tiny shaken pinpoint pupil
        fcpd.point((ex, ey), fill=OUTLINE)
        # Glistening cyan teardrops pooling at outer bottom corner!
        tx = ex - 2 if idx == 0 else ex + 2
        fcpd.point((tx, ey + 1), fill=C_TEAR)
        fcpd.point((tx, ey + 2), fill=(176, 242, 255, 255))
    # Dramatic quivering downturned crying-pout open baby mouth!
    fcpd.rectangle([MX - 3, MY, MX + 3, MY + 4], fill=(142, 30, 52, 255), outline=OUTLINE)
    fcpd.line([(MX - 2, MY + 1), (MX + 2, MY + 1)], fill=(252, 244, 248, 255))
    fcpd.line([(MX - 2, MY + 3), (MX + 2, MY + 3)], fill=(224, 92, 108, 255))
    # Downturned pout corners
    fcpd.point((MX - 4, MY + 3), fill=OUTLINE)
    fcpd.point((MX + 4, MY + 3), fill=OUTLINE)

    # 3. face-poker.png: ultra-deadpan skeptical Boss Baby squint + flat unimpressed pout
    face_pk = empty()
    fpkd = ImageDraw.Draw(face_pk)
    for idx, (ex, ey) in enumerate([EL, ER]):
        # Skin-colored heavy lowered eyelid covering upper half of real eye
        fpkd.rectangle([ex - 2, ey - 2, ex + 2, ey - 1], fill=(226, 182, 158, 255))
        # Asymmetric skeptical boss eyebrows (left flat, right arched slightly higher!)
        by = ey - 3 if idx == 0 else ey - 4
        fpkd.line([(ex - 2, by), (ex + 2, by)], fill=(116, 82, 62, 255))
        # Ultra-flat dark deadpan horizontal slit
        fpkd.line([(ex - 2, ey), (ex + 2, ey)], fill=OUTLINE)
        # Tiny side-eye white corner for maximum judgment
        fpkd.point((ex - 2, ey + 1), fill=(244, 242, 248, 215))
        fpkd.point((ex - 1, ey + 1), fill=OUTLINE)
    # Ultra-flat straight unimpressed boss pout
    fpkd.line([(MX - 3, MY + 1), (MX + 3, MY + 1)], fill=OUTLINE)
    fpkd.line([(MX - 2, MY + 2), (MX + 2, MY + 2)], fill=(214, 146, 136, 220))

    # 4. face-success.png: adorable big happy baby grin & joyful crescent eyes!
    face_sc = empty()
    fscd = ImageDraw.Draw(face_sc)
    for ex, ey in [EL, ER]:
        fscd.rectangle([ex - 2, ey - 2, ex + 2, ey + 1], fill=(236, 190, 166, 230))
        # Joyful curved '^' happy eyes
        fscd.point((ex - 2, ey), fill=OUTLINE)
        fscd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fscd.point((ex + 2, ey), fill=OUTLINE)
        # Warm rosy baby cheek blush right under eyes
        fscd.rectangle([ex - 2, ey + 1, ex + 2, ey + 2], fill=(246, 148, 154, 195))
    # Big adorable happy baby grin!
    fscd.line([(MX - 3, MY), (MX + 3, MY)], fill=OUTLINE)
    fscd.rectangle([MX - 3, MY + 1, MX + 3, MY + 3], fill=(204, 66, 88, 255), outline=OUTLINE)
    fscd.line([(MX - 2, MY + 1), (MX + 2, MY + 1)], fill=(255, 252, 255, 255))
    fscd.point((MX - 4, MY), fill=OUTLINE)
    fscd.point((MX + 4, MY), fill=OUTLINE)

    # 5. face-crit-success.png: ecstatic STARRY-EYED Giga-Boss smile!!
    face_cs = empty()
    fcsd = ImageDraw.Draw(face_cs)
    fcs_px = face_cs.load()
    for ex, ey in [EL, ER]:
        fcsd.rectangle([ex - 2, ey - 2, ex + 2, ey + 1], fill=(38, 20, 62, 255), outline=OUTLINE)
        # Sparkling golden star right inside each eye with bright white center!
        draw_sparkle(fcs_px, ex, ey, 2, (255, 222, 66, 255), (255, 255, 250, 255))
        # Bright ecstatic rosy baby cheeks!
        fcsd.rectangle([ex - 3, ey + 2, ex + 2, ey + 3], fill=(252, 136, 150, 225))
    # Huge ecstatic laughing baby grin!
    fcsd.rectangle([MX - 4, MY, MX + 4, MY + 4], fill=(208, 52, 78, 255), outline=OUTLINE)
    fcsd.line([(MX - 3, MY + 1), (MX + 3, MY + 1)], fill=(255, 254, 255, 255))
    fcsd.line([(MX - 2, MY + 3), (MX + 2, MY + 3)], fill=(252, 132, 146, 255))

    return {
        "face-wait.png": face_wait,
        "face-crit-fail.png": face_cf,
        "face-poker.png": face_pk,
        "face-success.png": face_sc,
        "face-crit-success.png": face_cs,
    }


def draw_boss_crown(im, cx, bottom_y):
    """Draw a super crisp pixel-art Golden Boss Crown hovering above Docha's head!"""
    px = im.load()
    GOLD_H = (255, 244, 152, 255)
    GOLD_M = (255, 204, 42, 255)
    GOLD_S = (198, 130, 16, 255)
    RUBY = (238, 46, 78, 255)
    EMER = (64, 224, 142, 255)

    crown = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    cpx = crown.load()
    # Base golden band (width 15px: cx-7..cx+7, height 4px)
    draw_rect(cpx, cx - 7, bottom_y - 3, cx + 7, bottom_y, GOLD_M, 64, 64)
    draw_rect(cpx, cx - 7, bottom_y, cx + 7, bottom_y, GOLD_S, 64, 64)
    draw_rect(cpx, cx - 6, bottom_y - 3, cx + 6, bottom_y - 3, GOLD_H, 64, 64)
    # 3 royal crown peaks!
    # Left peak
    draw_rect(cpx, cx - 8, bottom_y - 7, cx - 6, bottom_y - 3, GOLD_M, 64, 64)
    cpx[cx - 8, bottom_y - 8] = GOLD_H
    cpx[cx - 7, bottom_y - 8] = GOLD_H
    # Center tall boss peak
    draw_rect(cpx, cx - 2, bottom_y - 8, cx + 2, bottom_y - 3, GOLD_M, 64, 64)
    draw_rect(cpx, cx - 1, bottom_y - 9, cx + 1, bottom_y - 8, GOLD_H, 64, 64)
    cpx[cx, bottom_y - 10] = (255, 255, 240, 255)
    # Right peak
    draw_rect(cpx, cx + 6, bottom_y - 7, cx + 8, bottom_y - 3, GOLD_M, 64, 64)
    cpx[cx + 7, bottom_y - 8] = GOLD_H
    cpx[cx + 8, bottom_y - 8] = GOLD_H
    # Royal gems on band
    cpx[cx, bottom_y - 2] = RUBY
    cpx[cx, bottom_y - 1] = RUBY
    cpx[cx - 4, bottom_y - 2] = EMER
    cpx[cx + 4, bottom_y - 2] = EMER

    outlined = add_pixel_outline(crown)
    im.alpha_composite(outlined)


def build_docha_fx_layers(anchors):
    """Create the 8 custom animated ball-pit foreground FX layers (64x64 transparent)."""
    size = 64

    def empty():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # 1. fx-wait.png: Foreground glossy colorful balls nestled at bottom corners
    #    so Docha sits INSIDE the ball pit!
    fx_wait = empty()
    draw_pixel_ball(fx_wait, 6, 56, 7, "blue", mode="wait")
    draw_pixel_ball(fx_wait, 15, 61, 6, "yellow", mode="wait")
    draw_pixel_ball(fx_wait, 58, 56, 7, "green", mode="wait")
    draw_pixel_ball(fx_wait, 49, 61, 6, "orange", mode="wait")
    # Cute little floating '?' upper-left (subtle, doesn't block fist)
    wd = ImageDraw.Draw(fx_wait)
    qx, qy = 6, 6
    q_col = (242, 232, 255, 255)
    for px_c, py_c in [(0, 0), (1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (1, 4), (1, 6)]:
        wd.rectangle([qx + px_c - 1, qy + py_c - 1, qx + px_c + 1, qy + py_c + 1], fill=OUTLINE)
    for px_c, py_c in [(0, 0), (1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (1, 4), (1, 6)]:
        wd.point((qx + px_c, qy + py_c), fill=q_col)

    # 2. fx-crit-fail-1.png: Flying/exploding scattered plastic balls + crisp comic shock lines!
    fx_cf1 = empty()
    shock_layer = empty()
    sd = ImageDraw.Draw(shock_layer)
    # Crisp bright coral-white comic shock bursts around upper-left & top-right of head
    shock_lines = [
        ((3, 5), (10, 11)),
        ((9, 2), (13, 9)),
        ((2, 13), (9, 15)),
        ((39, 3), (35, 10)),
        ((46, 6), (40, 12)),
    ]
    for p0, p1 in shock_lines:
        sd.line([p0, p1], fill=(255, 118, 132, 255), width=2)
        sd.line([p0, p1], fill=(255, 236, 238, 255), width=1)
    fx_cf1.alpha_composite(add_pixel_outline(shock_layer))
    # Exploding scattered plastic balls flying outward!
    draw_pixel_ball(fx_cf1, 6, 32, 5, "red", mode="wait")
    draw_pixel_ball(fx_cf1, 56, 7, 5, "yellow", mode="wait")
    draw_pixel_ball(fx_cf1, 7, 56, 6, "orange", mode="wait")
    draw_pixel_ball(fx_cf1, 57, 55, 6, "blue", mode="wait")

    # 3. fx-crit-fail-2.png: Big glossy anime sweatdrop / dramatic baby tear + angry puff!
    fx_cf2 = empty()
    # Big cyan anime sweatdrop near right side of forehead (x=40, y=15..23)
    sd = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    spx = sd.load()
    spx[40, 15] = C_TEAR
    draw_rect(spx, 39, 16, 41, 17, C_TEAR, 64, 64)
    draw_rect(spx, 38, 18, 42, 21, C_TEAR, 64, 64)
    draw_rect(spx, 39, 22, 41, 22, (62, 168, 232, 255), 64, 64)
    spx[39, 18] = C_WHITE
    spx[39, 19] = C_WHITE
    fx_cf2.alpha_composite(add_pixel_outline(sd))

    # Crisp comic angry puff / vein mark right on her upper-left temple (clean & high-contrast!)
    ap = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    apx = ap.load()
    ANG_C = (255, 84, 102, 255)
    for x, y in [
        (13, 18), (14, 18), (14, 17),
        (17, 17), (17, 18), (18, 18),
        (13, 21), (14, 21), (14, 22),
        (17, 22), (17, 21), (18, 21),
    ]:
        apx[x, y] = ANG_C
    fx_cf2.alpha_composite(add_pixel_outline(ap))

    # 4. fx-poker.png: Deadpan '...' thought dots + single unimpressed floating plastic ball
    fx_pk = empty()
    pkd = ImageDraw.Draw(fx_pk)
    for dx in (4, 11, 18):
        pkd.rectangle([dx, 6, dx + 4, 10], fill=(228, 234, 252, 255), outline=OUTLINE)
    # Single unimpressed desaturated blue ball drifting lazily at bottom-left
    draw_pixel_ball(fx_pk, 7, 56, 6, "blue", mode="poker")

    # 5. fx-success-1.png: Joyfully tossed colorful balls flying up on both sides!
    fx_sc1 = empty()
    draw_pixel_ball(fx_sc1, 7, 13, 5, "yellow", mode="wait")
    draw_pixel_ball(fx_sc1, 6, 48, 6, "green", mode="wait")
    draw_pixel_ball(fx_sc1, 56, 8, 5, "orange", mode="wait")
    draw_pixel_ball(fx_sc1, 58, 54, 6, "blue", mode="wait")
    # Cute motion toss arcs beneath rising balls
    sd1 = ImageDraw.Draw(fx_sc1)
    sd1.line([(4, 21), (6, 25)], fill=(255, 246, 178, 220))
    sd1.line([(57, 15), (59, 19)], fill=(255, 218, 148, 220))

    # 6. fx-success-2.png: Twinkling cyan & gold sparkles!
    fx_sc2 = empty()
    spx2 = fx_sc2.load()
    draw_sparkle(spx2, 14, 7, 3, (112, 248, 224, 255))
    draw_sparkle(spx2, 43, 8, 3, (255, 228, 92, 255))
    draw_sparkle(spx2, 7, 30, 2, (112, 248, 224, 255))
    draw_sparkle(spx2, 57, 38, 2, (255, 228, 92, 255))
    draw_sparkle(spx2, 44, 52, 2, (112, 248, 224, 255))

    # 7. fx-crit-success-1.png: Epic golden confetti balls + radiant rays!
    fx_cs1 = empty()
    draw_pixel_ball(fx_cs1, 6, 55, 6, "gold", mode="wait")
    draw_pixel_ball(fx_cs1, 58, 55, 6, "gold", mode="wait")
    draw_pixel_ball(fx_cs1, 6, 16, 4, "orange", mode="wait")
    draw_pixel_ball(fx_cs1, 57, 10, 4, "yellow", mode="wait")
    # Colorful confetti squares & golden glints
    cpx1 = fx_cs1.load()
    confetti = [
        (11, 6, (255, 220, 62, 255)),
        (42, 6, (255, 118, 168, 255)),
        (5, 34, (112, 248, 224, 255)),
        (46, 14, (255, 232, 92, 255)),
        (14, 44, (255, 220, 62, 255)),
        (56, 36, (162, 238, 128, 255)),
    ]
    for cx, cy, col in confetti:
        draw_rect(cpx1, cx, cy, cx + 1, cy + 1, col, 64, 64)
    draw_sparkle(cpx1, 9, 28, 2, (255, 232, 92, 255))
    draw_sparkle(cpx1, 45, 34, 2, (255, 232, 92, 255))

    # 8. fx-crit-success-2.png: GOLDEN BOSS CROWN hovering cleanly above her head + big rising stars!
    fx_cs2 = empty()
    draw_boss_crown(fx_cs2, anchors["HEAD_CX"], anchors["HEAD_TOP"] - 1)
    cpx2 = fx_cs2.load()
    draw_sparkle(cpx2, 8, 9, 3, (255, 224, 64, 255))
    draw_sparkle(cpx2, 42, 7, 3, (255, 224, 64, 255))
    draw_sparkle(cpx2, 56, 20, 3, (255, 242, 132, 255))
    draw_sparkle(cpx2, 10, 40, 2, (255, 242, 132, 255))
    draw_sparkle(cpx2, 48, 47, 2, (255, 224, 64, 255))

    return {
        "fx-wait.png": fx_wait,
        "fx-crit-fail-1.png": fx_cf1,
        "fx-crit-fail-2.png": fx_cf2,
        "fx-poker.png": fx_pk,
        "fx-success-1.png": fx_sc1,
        "fx-success-2.png": fx_sc2,
        "fx-crit-success-1.png": fx_cs1,
        "fx-crit-success-2.png": fx_cs2,
    }


def save_scaled(img_64, path, scale=3):
    img_64.resize((64 * scale, 64 * scale), Image.NEAREST).save(path)


def build_docha_layered_portraits():
    PORTRAITS_DOCHA_LAYERS.mkdir(parents=True, exist_ok=True)

    base_outlined, fg_base, anchors = build_docha_base_cutout()
    faces = build_docha_faces(fg_base, anchors)
    bgs = {
        "bg-wait.png": build_ball_pit_bg("wait"),
        "bg-crit-fail.png": build_ball_pit_bg("crit-fail"),
        "bg-poker.png": build_ball_pit_bg("poker"),
        "bg-success.png": build_ball_pit_bg("success"),
        "bg-crit-success.png": build_ball_pit_bg("crit-success"),
    }
    fxs = build_docha_fx_layers(anchors)

    # Save all 192x192 (3x NEAREST from 64x64) layers!
    save_scaled(base_outlined, PORTRAITS_DOCHA_LAYERS / "base.png")
    for fname, im in faces.items():
        save_scaled(im, PORTRAITS_DOCHA_LAYERS / fname)
    for fname, im in bgs.items():
        save_scaled(im, PORTRAITS_DOCHA_LAYERS / fname)
    for fname, im in fxs.items():
        save_scaled(im, PORTRAITS_DOCHA_LAYERS / fname)

    # Avatar (192x192 composed bg-wait + base + fx-wait for skin selector card!)
    avatar_64 = bgs["bg-wait.png"].copy()
    avatar_64.alpha_composite(base_outlined)
    avatar_64.alpha_composite(fxs["fx-wait.png"])
    save_scaled(avatar_64, PORTRAITS_DOCHA / "avatar.png")

    # 5-panel portraits preview sheet (192x192 per panel)
    combos = [
        ("bg-wait.png", "face-wait.png", ["fx-wait.png"]),
        ("bg-crit-fail.png", "face-crit-fail.png", ["fx-crit-fail-1.png", "fx-crit-fail-2.png"]),
        ("bg-poker.png", "face-poker.png", ["fx-poker.png"]),
        ("bg-success.png", "face-success.png", ["fx-success-1.png", "fx-success-2.png"]),
        ("bg-crit-success.png", "face-crit-success.png", ["fx-crit-success-1.png", "fx-crit-success-2.png"]),
    ]
    ps = 3
    panel = 64 * ps  # 192
    pad = 12
    sheet = Image.new("RGBA", ((panel + pad) * len(combos) + pad, panel + pad * 2), (20, 17, 36, 255))
    for i, (bg_f, face_f, fx_fs) in enumerate(combos):
        comp = bgs[bg_f].copy()
        comp.alpha_composite(base_outlined)
        comp.alpha_composite(faces[face_f])
        for fxf in fx_fs:
            comp.alpha_composite(fxs[fxf])
        sheet.alpha_composite(comp.resize((panel, panel), Image.NEAREST), (pad + i * (panel + pad), pad))
    sheet.save(PORTRAITS_DOCHA / "portraits-preview.png")
    print("Built DOCHA custom ball-pit 5-layer D20 portraits (192x192) + avatar + preview.")


if __name__ == "__main__":
    build_docha_body_sheet()
    build_docha_layered_portraits()
