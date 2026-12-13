"""
Generate playable character skin & 5-layer D20 portraits for ALINA from ALINA.png:
1. 48x64 detached-paddle pixel-art spritesheet (288x256, 6 cols x 4 rows):
   - assets/sprites/skins/alina-body-sheet.png
   - assets/sprites/skins/alina-body-sheet.json
   - assets/sprites/skins/alina-body-preview.png
2. 5-layer pseudo-pixel-art D20 portraits derived from ALINA.png (64x64 layers, 3x 192x192 preview):
   - assets/sprites/portraits/alina/avatar.png
   - assets/sprites/portraits/alina/layers/base.png
   - assets/sprites/portraits/alina/layers/face-wait.png
   - assets/sprites/portraits/alina/layers/face-crit-fail.png
   - assets/sprites/portraits/alina/layers/face-poker.png
   - assets/sprites/portraits/alina/layers/face-success.png
   - assets/sprites/portraits/alina/layers/face-crit-success.png
   - assets/sprites/portraits/alina/portraits-preview.png
   (reuses shared bg-*.png and fx-*.png from assets/sprites/portraits/layers/!)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PHOTO_REF = ROOT / "ALINA.png"
SPRITES_DIR = ROOT / "assets" / "sprites"
SKINS_DIR = SPRITES_DIR / "skins"
PORTRAITS_SHARED = SPRITES_DIR / "portraits" / "layers"
PORTRAITS_ALINA = SPRITES_DIR / "portraits" / "alina"
PORTRAITS_ALINA_LAYERS = PORTRAITS_ALINA / "layers"

OUTLINE = (19, 17, 34, 255)

# Color palette for Alina
# Lavender/lilac bandana with dark paisley dots
C_BAND_H = (234, 228, 254, 255)
C_BAND_M = (194, 184, 238, 255)
C_BAND_S = (144, 132, 196, 255)
C_BAND_DOT = (58, 48, 88, 255)

# Long wavy chestnut-brown hair
C_HAIR_H = (134, 96, 64, 255)
C_HAIR_M = (94, 64, 40, 255)
C_HAIR_D = (58, 38, 24, 255)

# Warm fair skin & coral/pink lips
C_SKIN_H = (252, 226, 200, 255)
C_SKIN_M = (238, 200, 170, 255)
C_SKIN_S = (204, 158, 130, 255)
C_CHEEK = (242, 158, 154, 255)
C_LIP = (214, 102, 110, 255)
C_LIP_D = (168, 66, 78, 255)

# Grey-and-pink plaid flannel shirt over crisp white t-shirt
C_FLAN_GL = (154, 152, 168, 255)
C_FLAN_G = (118, 116, 134, 255)
C_FLAN_GD = (82, 80, 98, 255)
C_FLAN_P = (208, 102, 144, 255)
C_FLAN_PL = (234, 148, 180, 255)
C_FLAN_PD = (154, 68, 104, 255)

C_TEE_H = (250, 250, 254, 255)
C_TEE_M = (232, 234, 244, 255)
C_TEE_S = (198, 202, 218, 255)

# Dark jeans & casual sneakers
C_PANTS_H = (66, 74, 102, 255)
C_PANTS_M = (44, 49, 70, 255)
C_PANTS_S = (28, 32, 48, 255)

C_SHOE_M = (52, 50, 68, 255)
C_SHOE_H = (224, 224, 238, 255)

C_WHITE = (250, 248, 255, 255)
C_MOUTH_R = (176, 52, 74, 255)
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


def draw_plaid_rect(px, x0, y0, x1, y1, ox=0, oy=0, shade=False):
    """Fill a rectangle with Alina's grey-and-pink plaid flannel pattern."""
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            if not (0 <= x < 48 and 0 <= y < 64):
                continue
            gx = (x - ox) % 4
            gy = (y - oy) % 4
            is_pink_x = gx == 1
            is_pink_y = gy == 1
            if is_pink_x and is_pink_y:
                col = C_FLAN_P if shade else C_FLAN_PL
            elif is_pink_x or is_pink_y:
                col = C_FLAN_PD if shade else C_FLAN_P
            elif gx == 3 or gy == 3:
                col = C_FLAN_GD
            else:
                col = C_FLAN_G if shade else C_FLAN_GL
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
    hair_sway=0,
    fx_mode=None,
):
    """Draw a clean 48x64 detached-paddle frame of Alina."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()

    cx = 24 + facing_shift
    # Raised hands anchor right underneath the detached paddle (y = paddle_top_y + 7)
    hand_y = paddle_top_y + 7
    sh_y = 29 + body_dy
    hip_y = 46 + body_dy
    floor_y = 59
    hy = 15 + body_dy + head_dy

    # --- 0. BACK HAIR LAYER (long wavy chestnut hair behind neck & shoulders) ---
    # Fuller wave cascading down viewer's right side (matching ALINA.png!) and framing left
    draw_rect(px, cx - 7, hy + 5, cx - 4, sh_y + 7, C_HAIR_D)
    draw_rect(px, cx + 4, hy + 4, cx + 8 + hair_sway, sh_y + 9, C_HAIR_D)
    draw_rect(px, cx + 5, hy + 6, cx + 7 + hair_sway, sh_y + 8, C_HAIR_M)
    draw_rect(px, cx + 6 + hair_sway, sh_y + 3, cx + 9 + hair_sway, sh_y + 8, C_HAIR_D)
    draw_rect(px, cx + 6 + hair_sway, sh_y + 4, cx + 8 + hair_sway, sh_y + 6, C_HAIR_H)

    # --- 1. SLIM LEGS & SNEAKERS ---
    if leg_pose == "stand":
        # Left leg (slim dark jeans)
        draw_rect(px, cx - 6, hip_y, cx - 2, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx - 5, hip_y, cx - 3, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx - 7, floor_y - 2, cx - 2, floor_y, C_SHOE_M)
        draw_rect(px, cx - 7, floor_y, cx - 2, floor_y, C_SHOE_H)
        # Right leg
        draw_rect(px, cx + 2, hip_y, cx + 6, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx + 3, hip_y, cx + 5, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx + 2, floor_y - 2, cx + 7, floor_y, C_SHOE_M)
        draw_rect(px, cx + 2, floor_y, cx + 7, floor_y, C_SHOE_H)
        # Waistline join
        draw_rect(px, cx - 6, hip_y, cx + 6, hip_y + 1, C_PANTS_S)
    elif leg_pose == "hurt_jump":
        draw_rect(px, cx - 7, hip_y - 2, cx - 2, floor_y - 5, C_PANTS_M)
        draw_rect(px, cx - 8, floor_y - 5, cx - 3, floor_y - 3, C_SHOE_M)
        draw_rect(px, cx - 8, floor_y - 3, cx - 3, floor_y - 3, C_SHOE_H)
        draw_rect(px, cx + 2, hip_y - 2, cx + 7, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx + 2, floor_y - 4, cx + 8, floor_y - 2, C_SHOE_M)
        draw_rect(px, cx + 2, floor_y - 2, cx + 8, floor_y - 2, C_SHOE_H)
    elif leg_pose == "wide_brace":
        draw_line_thick(px, cx - 4, hip_y, cx - 8, floor_y - 2, C_PANTS_M, 1)
        draw_line_thick(px, cx + 4, hip_y, cx + 8, floor_y - 2, C_PANTS_M, 1)
        draw_rect(px, cx - 10, floor_y - 2, cx - 5, floor_y, C_SHOE_M)
        draw_rect(px, cx - 10, floor_y, cx - 5, floor_y, C_SHOE_H)
        draw_rect(px, cx + 5, floor_y - 2, cx + 10, floor_y, C_SHOE_M)
        draw_rect(px, cx + 5, floor_y, cx + 10, floor_y, C_SHOE_H)
    elif isinstance(leg_pose, tuple):
        lfx, lfy, rfx, rfy = leg_pose
        draw_rect(px, cx - 6, hip_y, cx + 6, hip_y + 1, C_PANTS_S)
        # Back leg
        draw_line_thick(px, cx - 3, hip_y + 1, cx + lfx, floor_y - 2 + lfy, C_PANTS_S, 1)
        draw_rect(px, cx + lfx - 3, floor_y - 2 + lfy, cx + lfx + 2, floor_y + lfy, C_SHOE_M)
        draw_rect(px, cx + lfx - 3, floor_y + lfy, cx + lfx + 2, floor_y + lfy, C_SHOE_H)
        # Front leg
        draw_line_thick(px, cx + 3, hip_y + 1, cx + rfx, floor_y - 2 + rfy, C_PANTS_M, 1)
        draw_line_thick(px, cx + 3, hip_y + 1, cx + rfx, floor_y - 3 + rfy, C_PANTS_H, 0)
        draw_rect(px, cx + rfx - 2, floor_y - 2 + rfy, cx + rfx + 3, floor_y + rfy, C_SHOE_M)
        draw_rect(px, cx + rfx - 2, floor_y + rfy, cx + rfx + 3, floor_y + rfy, C_SHOE_H)

    # --- 2. RAISED ARMS (rolled-up grey-pink plaid flannel sleeves + bare forearms + hands) ---
    for side, fist_x in [(-1, 12), (1, 36)]:
        sx = cx + side * 8
        sy = sh_y + 2
        mid_x = int(round(sx * 0.50 + fist_x * 0.50))
        mid_y = int(round(sy * 0.48 + hand_y * 0.52))
        # Slim warm-skin forearm up to wrist
        draw_line_thick(px, mid_x, mid_y, fist_x, hand_y + 2, C_SKIN_M, 1)
        draw_line_thick(px, mid_x, mid_y - 1, fist_x, hand_y + 1, C_SKIN_H, 0)
        # Rolled grey-and-pink plaid flannel sleeve from shoulder to mid-arm
        steps = max(1, int(max(abs(mid_x - sx), abs(mid_y - sy)) * 2))
        for si in range(steps + 1):
            t = si / steps
            ax = int(round(sx + (mid_x - sx) * t))
            ay = int(round(sy + (mid_y - sy) * t))
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if abs(dx) + abs(dy) <= 2:
                        nx, ny = ax + dx, ay + dy
                        if 0 <= nx < 48 and 0 <= ny < 64:
                            gx = (nx - cx) % 4
                            gy = (ny - sh_y) % 4
                            if gx == 1 and gy == 1:
                                px[nx, ny] = C_FLAN_PL
                            elif gx == 1 or gy == 1:
                                px[nx, ny] = C_FLAN_P
                            elif gx == 3 or gy == 3:
                                px[nx, ny] = C_FLAN_GD
                            else:
                                px[nx, ny] = C_FLAN_G
        # Rolled cuff rim
        draw_rect(px, mid_x - 2, mid_y, mid_x + 2, mid_y, C_FLAN_GL)
        px[mid_x, mid_y] = C_FLAN_PL
        # Raised hand holding bottom of detached paddle
        draw_rect(px, fist_x - 2, hand_y, fist_x + 2, hand_y + 2, C_SKIN_H)
        draw_rect(px, fist_x - 2, hand_y + 2, fist_x + 2, hand_y + 2, C_SKIN_S)

    # --- 3. SLIM TORSO: OPEN GREY-AND-PINK PLAID FLANNEL OVER CRISP WHITE T-SHIRT ---
    # White t-shirt core
    draw_rect(px, cx - 5, sh_y, cx + 5, hip_y - 1, C_TEE_H)
    draw_rect(px, cx - 4, sh_y + 1, cx + 4, sh_y + 2, C_TEE_M)
    draw_rect(px, cx - 3, hip_y - 2, cx + 3, hip_y - 1, C_TEE_S)
    # Subtle neckline shadow
    draw_rect(px, cx - 3, sh_y, cx + 3, sh_y, C_TEE_S)

    # Left & right open plaid flannel panels (slightly flared open at hips)
    draw_plaid_rect(px, cx - 8, sh_y, cx - 3, hip_y, ox=cx, oy=sh_y, shade=False)
    draw_plaid_rect(px, cx + 3, sh_y, cx + 8, hip_y, ox=cx, oy=sh_y, shade=False)
    # Shoulder caps & open lapel dark trim along inner edges
    draw_rect(px, cx - 9, sh_y + 1, cx - 8, hip_y - 1, C_FLAN_GD)
    draw_rect(px, cx + 8, sh_y + 1, cx + 9, hip_y - 1, C_FLAN_GD)
    draw_rect(px, cx - 3, sh_y + 1, cx - 3, hip_y, C_FLAN_GD)
    draw_rect(px, cx + 3, sh_y + 1, cx + 3, hip_y, C_FLAN_GD)
    # Flannel hem slight curve
    draw_rect(px, cx - 8, hip_y, cx - 3, hip_y + 1, C_FLAN_GD)
    draw_rect(px, cx + 3, hip_y, cx + 8, hip_y + 1, C_FLAN_GD)
    # Little pocket detail on right chest panel
    draw_rect(px, cx + 4, sh_y + 6, cx + 7, sh_y + 9, C_FLAN_PD)
    draw_rect(px, cx + 5, sh_y + 7, cx + 6, sh_y + 8, C_FLAN_PL)

    # --- 4. HEAD: LAVENDER BANDANA + SIDE-SWEPT CHESTNUT HAIR + EXPRESSIVE FACE ---
    # Slim neck
    draw_rect(px, cx - 2, sh_y - 3, cx + 2, sh_y, C_SKIN_M)
    draw_rect(px, cx - 2, sh_y - 2, cx + 2, sh_y - 2, C_SKIN_S)

    # Soft oval face (slightly slimmer than guest2)
    draw_rect(px, cx - 5, hy + 2, cx + 5, hy + 11, C_SKIN_M)
    draw_rect(px, cx - 6, hy + 4, cx + 6, hy + 10, C_SKIN_M)
    draw_rect(px, cx - 4, hy + 11, cx + 4, hy + 12, C_SKIN_M)
    draw_rect(px, cx - 3, hy + 12, cx + 3, hy + 12, C_SKIN_S)
    # Warm facial highlight
    draw_rect(px, cx - 4, hy + 4, cx + 4, hy + 9, C_SKIN_H)

    # Side-swept chestnut bangs & organic wavy front locks
    draw_rect(px, cx - 5, hy + 1, cx + 4, hy + 2, C_HAIR_M)
    draw_rect(px, cx - 1, hy + 2, cx + 5, hy + 3, C_HAIR_M)
    draw_rect(px, cx + 3, hy + 3, cx + 6, hy + 4, C_HAIR_D)
    draw_rect(px, cx - 6, hy + 2, cx - 5, hy + 5, C_HAIR_D)
    # Highlight strand on bangs
    draw_rect(px, cx, hy + 2, cx + 3, hy + 2, C_HAIR_H)
    # Subtle chestnut hair peeking behind left cheek/neck
    draw_rect(px, cx - 6, hy + 10, cx - 5, sh_y + 2, C_HAIR_D)
    # Organic S-wavy chestnut lock tumbling down over her right shoulder (viewer's right)
    draw_rect(px, cx + 5, hy + 9, cx + 7, hy + 12, C_HAIR_M)
    draw_rect(px, cx + 4, sh_y - 1, cx + 7, sh_y + 2, C_HAIR_M)
    draw_rect(px, cx + 5, sh_y, cx + 6, sh_y + 1, C_HAIR_H)
    draw_rect(px, cx + 5 + hair_sway, sh_y + 2, cx + 8 + hair_sway, sh_y + 5, C_HAIR_M)
    draw_rect(px, cx + 6 + hair_sway, sh_y + 3, cx + 7 + hair_sway, sh_y + 4, C_HAIR_H)
    draw_rect(px, cx + 4 + hair_sway, sh_y + 5, cx + 7 + hair_sway, sh_y + 7, C_HAIR_D)
    draw_rect(px, cx + 5 + hair_sway, sh_y + 6, cx + 6 + hair_sway, sh_y + 8, C_HAIR_M)
    px[cx + 5 + hair_sway, sh_y + 9] = C_HAIR_D

    # SIGNATURE LIGHT LAVENDER/LILAC BANDANA WITH SUBTLE DARK PAISLEY DOTS
    # Rounded dome across top of head
    draw_rect(px, cx - 5, hy - 2, cx + 5, hy + 1, C_BAND_M)
    draw_rect(px, cx - 4, hy - 3, cx + 4, hy - 1, C_BAND_H)
    draw_rect(px, cx - 6, hy - 1, cx + 6, hy + 2, C_BAND_M)
    # Bandana wrap down sides + iconic pointed headscarf wing on viewer's right!
    draw_rect(px, cx - 7, hy + 1, cx - 6, hy + 5, C_BAND_S)
    draw_rect(px, cx - 6, hy, cx - 5, hy + 3, C_BAND_H)
    draw_rect(px, cx + 5, hy, cx + 7, hy + 6, C_BAND_M)
    draw_rect(px, cx + 6, hy + 1, cx + 8, hy + 5, C_BAND_M)
    draw_rect(px, cx + 7, hy + 2, cx + 9, hy + 4, C_BAND_S)  # headscarf triangle corner!
    draw_rect(px, cx + 5, hy + 5, cx + 7, hy + 7, C_BAND_S)
    # Subtle dark paisley dots on the lavender bandana
    for bx, by in [
        (cx - 3, hy - 1),
        (cx + 1, hy - 2),
        (cx + 4, hy - 1),
        (cx + 5, hy + 1),
        (cx + 6, hy + 3),
        (cx - 5, hy + 1),
    ]:
        if 0 <= bx < 48 and 0 <= by < 64:
            px[bx, by] = C_BAND_DOT

    # --- 5. EXPRESSIVE FACE (eyes, brows, warm cheeks, pink/coral lips) ---
    ex_l = cx - 4 + (1 if facing_shift > 0 else 0)
    ex_r = cx + 2 + (1 if facing_shift > 0 else 0)
    ey = hy + 6

    if face_mode == "idle":
        # Defined chestnut eyebrows
        draw_rect(px, ex_l, ey - 1, ex_l + 2, ey - 1, C_HAIR_D)
        draw_rect(px, ex_r, ey - 1, ex_r + 2, ey - 1, C_HAIR_D)
        # Symmetric warm dark expressive eyes with soft lash outer corner
        px[ex_l, ey] = C_HAIR_D
        px[ex_l + 1, ey] = OUTLINE
        px[ex_l + 1, ey + 1] = OUTLINE
        px[ex_l + 2, ey + 1] = C_WHITE
        px[ex_r, ey + 1] = C_WHITE
        px[ex_r + 1, ey] = OUTLINE
        px[ex_r + 1, ey + 1] = OUTLINE
        px[ex_r + 2, ey] = C_HAIR_D
        # Warm rosy cheeks
        px[ex_l - 1, ey + 2] = C_CHEEK
        px[ex_r + 3, ey + 2] = C_CHEEK
        # Coral-pink playful smile
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = C_LIP
        px[cx - 1, ey + 4] = C_LIP_D
        px[cx + 1, ey + 4] = C_LIP_D
        px[cx + 2, ey + 3] = C_LIP
    elif face_mode == "blink":
        draw_rect(px, ex_l, ey - 1, ex_l + 2, ey - 1, C_HAIR_D)
        draw_rect(px, ex_r, ey - 1, ex_r + 2, ey - 1, C_HAIR_D)
        for x in (ex_l, ex_l + 1, ex_l + 2, ex_r, ex_r + 1, ex_r + 2):
            px[x, ey + 1] = OUTLINE
        px[ex_l - 1, ey + 2] = C_CHEEK
        px[ex_r + 3, ey + 2] = C_CHEEK
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = C_LIP
    elif face_mode == "hurt":
        # Wide shocked eyes
        draw_rect(px, ex_l, ey - 1, ex_l + 2, ey + 1, C_WHITE)
        draw_rect(px, ex_r, ey - 1, ex_r + 2, ey + 1, C_WHITE)
        px[ex_l + 1, ey] = OUTLINE
        px[ex_r + 1, ey] = OUTLINE
        # Shocked open mouth
        draw_rect(px, cx - 2, ey + 3, cx + 2, ey + 5, C_MOUTH_R)
        draw_rect(px, cx - 1, ey + 3, cx + 1, ey + 3, C_WHITE)
    elif face_mode == "brace":
        # Tight "> <" wince
        px[ex_l, ey] = OUTLINE
        px[ex_l + 1, ey + 1] = OUTLINE
        px[ex_l + 2, ey + 1] = OUTLINE
        px[ex_r, ey + 1] = OUTLINE
        px[ex_r + 1, ey + 1] = OUTLINE
        px[ex_r + 2, ey] = OUTLINE
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = C_LIP_D

    outlined = add_pixel_outline(im)
    opx = outlined.load()

    if fx_mode == "hurt_fx":
        for bx in (42, 45):
            for by in range(15, 22):
                opx[bx, by] = C_FX_L if by < 19 else C_FX_P
            opx[bx, 23] = C_FX_L
    elif fx_mode == "dust":
        for dx, dy in [(7, 58), (8, 57), (40, 58), (39, 57)]:
            opx[dx, dy] = C_FX_L

    return outlined


def draw_squished_defeat_frame(stage):
    """Draw defeat collapse frames 2, 3, 4 (squished under the falling detached paddle)."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()
    cx = 24

    if stage == 2:
        # Crouching down as paddle drops to y=28..36
        draw_rect(px, cx - 10, 56, cx - 5, 59, C_SHOE_M)
        draw_rect(px, cx - 10, 59, cx - 5, 59, C_SHOE_H)
        draw_rect(px, cx + 5, 56, cx + 10, 59, C_SHOE_M)
        draw_rect(px, cx + 5, 59, cx + 10, 59, C_SHOE_H)
        # Flannel torso + white tee center
        draw_plaid_rect(px, cx - 10, 46, cx + 10, 57, ox=cx, oy=46)
        draw_rect(px, cx - 3, 47, cx + 3, 56, C_TEE_H)
        # Arms braced on floor
        draw_rect(px, cx - 12, 52, cx - 10, 56, C_SKIN_M)
        draw_rect(px, cx + 10, 52, cx + 12, 56, C_SKIN_M)
        draw_rect(px, cx - 13, 56, cx - 9, 58, C_SKIN_H)
        draw_rect(px, cx + 9, 56, cx + 13, 58, C_SKIN_H)
        # Chestnut hair + lavender bandana + squished face
        draw_rect(px, cx + 5, 43, cx + 9, 53, C_HAIR_D)
        draw_rect(px, cx + 6, 44, cx + 8, 51, C_HAIR_M)
        draw_rect(px, cx - 6, 39, cx + 6, 47, C_SKIN_M)
        draw_rect(px, cx - 6, 37, cx + 6, 40, C_BAND_M)
        draw_rect(px, cx - 5, 36, cx + 5, 38, C_BAND_H)
        draw_rect(px, cx + 5, 38, cx + 8, 42, C_BAND_S)
        px[cx - 3, 37] = C_BAND_DOT
        px[cx + 2, 37] = C_BAND_DOT
        px[cx + 5, 39] = C_BAND_DOT
        draw_rect(px, cx - 5, 40, cx + 5, 41, C_HAIR_M)
        draw_rect(px, cx - 4, 43, cx - 2, 43, OUTLINE)
        draw_rect(px, cx + 2, 43, cx + 4, 43, OUTLINE)
        draw_rect(px, cx - 2, 45, cx + 2, 45, C_LIP_D)
    else:
        # Fully flattened on floor under paddle
        top_h = 50 if stage == 3 else 52
        # Hands & bare forearms sticking out sides
        draw_rect(px, cx - 16, 56, cx - 13, 59, C_SKIN_H)
        draw_rect(px, cx + 13, 56, cx + 16, 59, C_SKIN_H)
        draw_rect(px, cx - 13, 55, cx - 10, 59, C_SKIN_M)
        draw_rect(px, cx + 10, 55, cx + 13, 59, C_SKIN_M)
        # Flattened plaid shirt & white tee
        draw_plaid_rect(px, cx - 11, top_h + 3, cx + 11, 59, ox=cx, oy=top_h)
        draw_rect(px, cx - 3, top_h + 4, cx + 3, 59, C_TEE_H)
        # Flowing chestnut hair puddle on right
        draw_rect(px, cx + 6, top_h + 2, cx + 10, 59, C_HAIR_D)
        # Squished head + lavender bandana peeking out front
        draw_rect(px, cx - 6, top_h + 1, cx + 6, 59, C_SKIN_M)
        draw_rect(px, cx - 6, top_h, cx + 6, top_h + 2, C_BAND_M)
        draw_rect(px, cx - 5, top_h, cx + 5, top_h + 1, C_BAND_H)
        draw_rect(px, cx + 5, top_h + 1, cx + 8, top_h + 3, C_BAND_S)
        px[cx - 2, top_h + 1] = C_BAND_DOT
        px[cx + 3, top_h + 1] = C_BAND_DOT
        draw_rect(px, cx - 4, top_h + 4, cx - 2, top_h + 4, OUTLINE)
        draw_rect(px, cx + 2, top_h + 4, cx + 4, top_h + 4, OUTLINE)
        draw_rect(px, cx - 2, top_h + 6, cx + 2, top_h + 6, C_LIP_D)

    outlined = add_pixel_outline(im)
    if stage == 4:
        opx = outlined.load()
        for idx, gx in enumerate([33, 35, 37, 39]):
            top_g = 30 - (idx % 2) * 3
            for gy in range(top_g, 40):
                opx[gx, gy] = C_FX_L if gy < 35 else C_FX_P
    return outlined


def build_alina_body_sheet():
    SKINS_DIR.mkdir(parents=True, exist_ok=True)
    # 6 cols x 4 rows of 48x64 = 288x256 (exact match to sergey-body-sheet.json & guest2-body-sheet.json)
    sheet = Image.new("RGBA", (48 * 6, 64 * 4), (0, 0, 0, 0))

    # Row 0: IDLE (4 frames, paddle_top_y = [3, 3, 3, 3])
    idle_frames = [
        draw_standing_frame(3, body_dy=0, head_dy=0, face_mode="idle", hair_sway=0),
        draw_standing_frame(3, body_dy=1, head_dy=0, face_mode="idle", hair_sway=1),
        draw_standing_frame(3, body_dy=1, head_dy=1, face_mode="blink", hair_sway=0),
        draw_standing_frame(3, body_dy=0, head_dy=0, face_mode="idle", hair_sway=0),
    ]
    for i, fr in enumerate(idle_frames):
        sheet.alpha_composite(fr, (i * 48, 0))

    # Row 1: RUN (6 frames, paddle_top_y = [3,3,3,3,3,3], facing right — flipX handles left)
    run_poses = [
        ((-6, 0, 6, 0), 0, 0),
        ((-4, -3, 3, 0), -1, 1),
        ((-2, 0, 1, -2), 0, 0),
        ((6, 0, -6, 0), 0, -1),
        ((3, 0, -4, -3), -1, 0),
        ((1, -2, -2, 0), 0, 1),
    ]
    for i, (pose, bdy, sway) in enumerate(run_poses):
        fr = draw_standing_frame(
            3, body_dy=bdy, face_mode="idle", leg_pose=pose, facing_shift=1, hair_sway=sway
        )
        sheet.alpha_composite(fr, (i * 48, 64))

    # Row 2: HURT (4 frames, paddle_top_y = [5, 1, 2, 4])
    hurt_frames = [
        draw_standing_frame(5, body_dy=1, face_mode="hurt", hair_sway=1),
        draw_standing_frame(1, body_dy=-2, face_mode="hurt", leg_pose="hurt_jump", hair_sway=1, fx_mode="hurt_fx"),
        draw_standing_frame(2, body_dy=-1, face_mode="hurt", hair_sway=0, fx_mode="dust"),
        draw_standing_frame(4, body_dy=0, face_mode="brace", hair_sway=0),
    ]
    for i, fr in enumerate(hurt_frames):
        sheet.alpha_composite(fr, (i * 48, 128))

    # Row 3: DEFEAT (5 frames, paddle_top_y = [6, 13, 28, 40, 42])
    defeat_frames = [
        draw_standing_frame(6, body_dy=2, face_mode="hurt", leg_pose="wide_brace", hair_sway=1),
        draw_standing_frame(13, body_dy=5, face_mode="brace", leg_pose="wide_brace", hair_sway=1),
        draw_squished_defeat_frame(2),
        draw_squished_defeat_frame(3),
        draw_squished_defeat_frame(4),
    ]
    for i, fr in enumerate(defeat_frames):
        sheet.alpha_composite(fr, (i * 48, 192))

    sheet.save(SKINS_DIR / "alina-body-sheet.png")

    # Identical metadata geometry to guest2/sergey so detached paddle fits pixel-for-pixel!
    ref_meta = json.loads((SKINS_DIR / "guest2-body-sheet.json").read_text(encoding="utf-8"))
    (SKINS_DIR / "alina-body-sheet.json").write_text(json.dumps(ref_meta, indent=2), encoding="utf-8")

    # 3x preview for visual QA
    sc = 3
    prev = Image.new("RGBA", (288 * sc, 256 * sc), (24, 21, 44, 255))
    prev.alpha_composite(sheet.resize((288 * sc, 256 * sc), Image.NEAREST))
    prev.save(SKINS_DIR / "alina-body-preview.png")
    print("Built alina-body-sheet.png + JSON + preview.")


def build_alina_layered_portraits():
    """Generate 64x64 pseudo-pixel-art base + 5 emotion face overlays from ALINA.png."""
    PORTRAITS_ALINA_LAYERS.mkdir(parents=True, exist_ok=True)
    ref = Image.open(PHOTO_REF).convert("RGBA")  # 460x616

    # Tight square bust crop strictly below the orange text bar (y >= 78)
    # Centers Alina's face, lavender bandana, wavy chestnut hair, and grey-pink plaid shoulders
    cx0, cy0 = 100, 78
    crop_size = 276  # -> (100, 78, 376, 354)
    crop_box = (cx0, cy0, cx0 + crop_size, cy0 + crop_size)
    bust = ref.crop(crop_box).convert("RGBA")
    w, h = bust.size  # 276x276

    # Tight hand-traced silhouette polygon in original ALINA.png coordinates -> translated to crop
    poly_orig = [
        # Top of lavender bandana dome
        (248, 80), (266, 82), (284, 88), (304, 98), (322, 112),
        # Pointed bandana wing on viewer's right
        (341, 126), (331, 144), (337, 166), (330, 184),
        # Flowing wavy chestnut hair on right side
        (338, 198), (344, 224), (344, 248), (350, 266),
        # Right plaid flannel shoulder
        (368, 280), (376, 300), (376, 354),
        # Bottom edge
        (100, 354),
        # Left plaid flannel sleeve & shoulder
        (104, 344), (112, 310), (118, 284), (132, 262), (146, 254), (178, 254),
        # Raised hand & finger resting gently on cheek
        (184, 240), (192, 232), (202, 212), (208, 196),
        # Left cheek & left bandana tuck
        (202, 178), (192, 164), (189, 150), (196, 134),
        # Upper left bandana arc
        (202, 114), (212, 98), (228, 86),
    ]
    poly_crop = [(x - cx0, y - cy0) for (x, y) in poly_orig]

    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(poly_crop, fill=255)

    # Pixel-level edge cleanup: knock out any acoustic foam wall or right-side beige strip
    # that slips inside the polygon edge (preserving lavender bandana, warm skin, brown hair, plaid)
    bpx = bust.load()
    mpx = mask.load()
    for y in range(h):
        ox_y = y + cy0
        for x in range(w):
            if mpx[x, y] == 0:
                continue
            ox_x = x + cx0
            r, g, b, _ = bpx[x, y]
            sat = max(r, g, b) - min(r, g, b)

            # 1. Right-side beige vertical strip (x > 344, y < 276)
            if ox_x > 344 and ox_y < 276 and r > 170 and g > 160 and b > 130:
                mpx[x, y] = 0
                continue

            # 2. Cool-grey dark acoustic foam right along the outer border
            is_cool_foam = (r < 92 and g < 94 and b < 100 and sat < 14 and b >= r - 2)
            # Only apply foam removal near outer periphery (never inside face/white tee/hair core)
            if is_cool_foam:
                # Top / left of bandana & hair, or right of bandana/hair above shoulders
                if ox_y < 145 and (ox_x < 216 or ox_x > 304):
                    mpx[x, y] = 0
                    continue
                if 145 <= ox_y < 258 and (ox_x < 198 or ox_x > 332):
                    mpx[x, y] = 0
                    continue
                # Left shoulder top corner foam
                if 250 <= ox_y < 285 and ox_x < 130:
                    mpx[x, y] = 0
                    continue
                # Right shoulder top corner foam
                if 255 <= ox_y < 292 and ox_x > 352:
                    mpx[x, y] = 0
                    continue

    # Gently boost lavender chroma on bandana pixels so lilac hue survives 28-color quantization vividly
    for y in range(h):
        ox_y = y + cy0
        if ox_y > 192:
            continue
        for x in range(w):
            if mpx[x, y] == 0:
                continue
            r, g, b, a = bpx[x, y]
            # Cool light lavender bandana cloth (distinct from warm skin/brown hair)
            if b >= r - 4 and b >= g - 2 and b > 110 and (b - g) >= -2:
                nr = min(255, int(r * 0.96 + 8))
                ng = min(255, int(g * 0.90 + 4))
                nb = min(255, int(b * 1.06 + 14))
                bpx[x, y] = (nr, ng, nb, a)

    # Erode slightly by 1px via MinFilter then gentle blur for crisp non-haloed alpha edge
    mask = mask.filter(ImageFilter.MinFilter(3))
    mask = mask.filter(ImageFilter.GaussianBlur(radius=0.8))

    size = 64
    small_bust = bust.resize((size, size), Image.BILINEAR)
    small_mask = mask.resize((size, size), Image.BILINEAR)

    small_bust = ImageEnhance.Contrast(small_bust).enhance(1.14)
    small_bust = ImageEnhance.Color(small_bust).enhance(1.22)
    small_bust = ImageEnhance.Sharpness(small_bust).enhance(1.30)

    q_rgb = small_bust.convert("RGB").quantize(colors=30, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    qpx = q_rgb.load()
    smpx = small_mask.load()

    # Shift down by +5px so bandana top sits cleanly at y=6 inside the 64x64 frame
    fg_base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fgpx = fg_base.load()
    shift_y = 5
    for y in range(size):
        sy = y - shift_y
        if sy < 0 or sy >= size:
            continue
        for x in range(size):
            if smpx[x, sy] >= 128:
                fgpx[x, y] = qpx[x, sy]

    # Remove any isolated 1px stray alpha islands
    cleaned = fg_base.copy()
    cpx = cleaned.load()
    for y in range(1, size - 1):
        for x in range(1, size - 1):
            if fgpx[x, y][3] > 0:
                neighbors = sum(
                    1
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    if fgpx[x + dx, y + dy][3] > 0
                )
                if neighbors == 0:
                    cpx[x, y] = (0, 0, 0, 0)
    fg_base = cleaned
    fgpx = fg_base.load()

    base_outlined = add_pixel_outline(fg_base)
    base_outlined.save(PORTRAITS_ALINA_LAYERS / "base.png")

    def empty_layer():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Exact facial anchor points verified directly on 64x64 base.png luminance map:
    # Left eye pupil (27, 25), brow y=23; Right eye pupil (37, 24), brow y=22
    # Mouth coral lips center (32, 35) spanning x=29..35
    EL = (27, 25)
    ER = (37, 24)
    MX = 32
    MY = 35

    SKIN_L = (248, 214, 178, 255)   # bright sunlit left cheek/eye skin
    SKIN_M = (234, 192, 158, 255)   # mid warm skin
    SKIN_R = (210, 166, 138, 255)   # soft right-side shade
    BROW_COL = (68, 48, 32, 255)

    def cover_mouth(draw):
        draw.rectangle([MX - 4, MY - 1, MX + 1, MY + 2], fill=SKIN_L)
        draw.rectangle([MX + 2, MY - 1, MX + 4, MY + 2], fill=SKIN_R)
        draw.line([(MX + 1, MY - 1), (MX + 1, MY + 2)], fill=SKIN_M)

    def cover_eyes_and_brows(draw):
        # Cover exact original eye + eyebrow regions in base.png so NO double brows ever appear
        draw.rectangle([EL[0] - 2, EL[1] - 2, EL[0] + 2, EL[1] + 1], fill=SKIN_L)
        draw.rectangle([ER[0] - 2, ER[1] - 2, ER[0] + 1, ER[1] + 1], fill=SKIN_L)
        draw.rectangle([ER[0] + 2, ER[1] - 2, ER[0] + 2, ER[1] + 1], fill=SKIN_M)

    # 1. face-wait.png: subtle warm eye sparkle & tiny lip glint on her natural base face
    face_wait = empty_layer()
    fwd = ImageDraw.Draw(face_wait)
    fwd.point((EL[0] - 1, EL[1] - 1), fill=(255, 255, 255, 210))
    fwd.point((ER[0] - 1, ER[1]), fill=(255, 255, 255, 210))
    fwd.point((MX, MY), fill=(255, 224, 224, 145))
    face_wait.save(PORTRAITS_ALINA_LAYERS / "face-wait.png")

    # 2. face-crit-fail.png: shocked wide eyes, high worried brows, cool dread forehead wash, gasped mouth
    face_cf = empty_layer()
    fcpd = ImageDraw.Draw(face_cf)
    fcf_px = face_cf.load()
    cover_eyes_and_brows(fcpd)
    # Forehead dread blue tint clipped to foreground
    for y in range(6, 23):
        for x in range(18, 48):
            if fgpx[x, y][3] > 0:
                alpha = int((23 - y) / 17.0 * 115)
                fcf_px[x, y] = (46, 86, 188, alpha)
    # Left & right shocked eyes + worried angled brows
    for idx, (ex, ey) in enumerate([EL, ER]):
        fcpd.rectangle([ex - 2, ey - 1, ex + 2, ey + 1], fill=(250, 250, 255, 255), outline=OUTLINE)
        fcpd.point((ex, ey), fill=OUTLINE)
        if idx == 0:
            fcpd.line([(ex - 2, ey - 2), (ex + 2, ey - 3)], fill=BROW_COL)
        else:
            fcpd.line([(ex - 2, ey - 3), (ex + 2, ey - 2)], fill=BROW_COL)
    # Shocked open gasp mouth
    cover_mouth(fcpd)
    fcpd.rectangle([MX - 3, MY - 1, MX + 2, MY + 3], fill=(124, 28, 48, 255), outline=OUTLINE)
    fcpd.line([(MX - 2, MY), (MX + 1, MY)], fill=(248, 244, 252, 255))
    face_cf.save(PORTRAITS_ALINA_LAYERS / "face-crit-fail.png")

    # 3. face-poker.png: deadpan half-lidded flat eyes & flat coral mouth
    face_pk = empty_layer()
    fpkd = ImageDraw.Draw(face_pk)
    cover_eyes_and_brows(fpkd)
    for ex, ey in [EL, ER]:
        fpkd.line([(ex - 2, ey - 2), (ex + 2, ey - 2)], fill=BROW_COL)
        fpkd.line([(ex - 2, ey - 1), (ex + 2, ey - 1)], fill=(214, 174, 146, 255))
        fpkd.line([(ex - 2, ey), (ex + 2, ey)], fill=OUTLINE)
        fpkd.point((ex, ey + 1), fill=OUTLINE)
    cover_mouth(fpkd)
    fpkd.line([(MX - 3, MY), (MX + 3, MY)], fill=OUTLINE)
    fpkd.line([(MX - 2, MY + 1), (MX + 2, MY + 1)], fill=(196, 114, 118, 255))
    face_pk.save(PORTRAITS_ALINA_LAYERS / "face-poker.png")

    # 4. face-success.png: happy curved crescent eyes, warm rosy cheeks, bright joyful smile
    face_sc = empty_layer()
    fscd = ImageDraw.Draw(face_sc)
    cover_eyes_and_brows(fscd)
    for ex, ey in [EL, ER]:
        # Clean arched happy brow (no double brow!)
        fscd.line([(ex - 2, ey - 2), (ex + 2, ey - 2)], fill=BROW_COL)
        # Happy "^ ^" crescent eyes
        fscd.point((ex - 2, ey), fill=OUTLINE)
        fscd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fscd.point((ex + 2, ey), fill=OUTLINE)
        # Soft rosy blush below eyes
        fscd.line([(ex - 2, ey + 2), (ex + 2, ey + 2)], fill=(242, 138, 142, 210))
    cover_mouth(fscd)
    fscd.line([(MX - 3, MY - 1), (MX + 3, MY - 1)], fill=OUTLINE)
    fscd.rectangle([MX - 2, MY, MX + 2, MY + 1], fill=(252, 250, 255, 255))
    fscd.line([(MX - 3, MY), (MX - 3, MY + 1)], fill=OUTLINE)
    fscd.line([(MX + 3, MY), (MX + 3, MY + 1)], fill=OUTLINE)
    fscd.line([(MX - 2, MY + 2), (MX + 2, MY + 2)], fill=(198, 86, 98, 255))
    face_sc.save(PORTRAITS_ALINA_LAYERS / "face-success.png")

    # 5. face-crit-success.png: ecstatic joyful eyes, glowing rosy cheeks, huge beaming laugh
    face_cs = empty_layer()
    fcsd = ImageDraw.Draw(face_cs)
    cover_eyes_and_brows(fcsd)
    for ex, ey in [EL, ER]:
        fcsd.line([(ex - 2, ey - 2), (ex + 2, ey - 3)], fill=BROW_COL)
        fcsd.point((ex - 2, ey), fill=OUTLINE)
        fcsd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fcsd.point((ex + 2, ey), fill=OUTLINE)
        fcsd.rectangle([ex - 2, ey + 1, ex + 2, ey + 2], fill=(248, 132, 142, 225))
    cover_mouth(fcsd)
    fcsd.rectangle([MX - 4, MY - 1, MX + 3, MY + 3], fill=(204, 62, 84, 255), outline=OUTLINE)
    fcsd.line([(MX - 3, MY), (MX + 2, MY)], fill=(255, 252, 255, 255))
    fcsd.line([(MX - 2, MY + 1), (MX + 1, MY + 1)], fill=(255, 252, 255, 255))
    face_cs.save(PORTRAITS_ALINA_LAYERS / "face-crit-success.png")

    # Compose 3x preview sheet combining shared bg/fx + Alina base/face for visual QA!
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
        comp.alpha_composite(Image.open(PORTRAITS_ALINA_LAYERS / face_f).convert("RGBA"))
        for fxf in fx_fs:
            comp.alpha_composite(Image.open(PORTRAITS_SHARED / fxf).convert("RGBA"))
        # Save clean avatar thumbnail for menu skin card on index 0
        if i == 0:
            comp.save(PORTRAITS_ALINA / "avatar.png")
        sheet.alpha_composite(comp.resize((size * ps, size * ps), Image.NEAREST), (12 + i * (size * ps + 12), 12))
    sheet.save(PORTRAITS_ALINA / "portraits-preview.png")
    print("Built Alina layered portraits + avatar + preview sheet.")


if __name__ == "__main__":
    build_alina_body_sheet()
    build_alina_layered_portraits()
