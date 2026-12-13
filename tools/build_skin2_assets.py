"""
Generate Stage-Skin-2 assets (character from skin2-ref.jpg in yellow polo):
1. 48x64 detached-paddle pixel-art spritesheet:
   - assets/sprites/skins/guest2-body-sheet.png
   - assets/sprites/skins/guest2-body-sheet.json
   - assets/sprites/skins/guest2-body-preview.png
2. 5-layer pseudo-pixel-art D20 portraits derived from skin2-ref.jpg:
   - assets/sprites/portraits/guest2/layers/{sergey-base -> base.png, face-*.png}
   - assets/sprites/portraits/guest2/portraits-preview.png
   (reuses shared bg-*.png and fx-*.png from assets/sprites/portraits/layers/!)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PHOTO_REF = ROOT / "skin2-ref.jpg"
SPRITES_DIR = ROOT / "assets" / "sprites"
SKINS_DIR = SPRITES_DIR / "skins"
PORTRAITS_SHARED = SPRITES_DIR / "portraits" / "layers"
PORTRAITS_G2 = SPRITES_DIR / "portraits" / "guest2"
PORTRAITS_G2_LAYERS = PORTRAITS_G2 / "layers"

OUTLINE = (19, 17, 34, 255)

# Color palette for Skin #2 (yellow polo, dark undershirt, black hair, warm skin, dark jeans)
C_HAIR_D = (28, 25, 38, 255)
C_HAIR_M = (46, 42, 60, 255)
C_HAIR_H = (72, 67, 90, 255)

C_SKIN_H = (248, 212, 182, 255)
C_SKIN_M = (232, 186, 152, 255)
C_SKIN_S = (196, 146, 114, 255)
C_CHEEK = (236, 148, 138, 255)

C_POLO_H = (255, 232, 112, 255)
C_POLO_M = (242, 196, 44, 255)
C_POLO_S = (196, 142, 20, 255)
C_POLO_D = (148, 102, 14, 255)

C_UNDER = (27, 46, 94, 255)      # deep navy rashguard base
C_UNDER_H = (48, 82, 152, 255)   # tight navy compression sheen
C_UNDER_S = (17, 29, 62, 255)    # navy shadow
C_PANTS_H = (62, 74, 108, 255)
C_PANTS_M = (44, 52, 80, 255)
C_PANTS_S = (30, 35, 56, 255)

C_SHOE_M = (46, 46, 62, 255)
C_SHOE_H = (176, 182, 204, 255)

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
    """Draw a clean 48x64 detached-paddle frame of Skin #2."""
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()

    cx = 24 + facing_shift
    # Raised fists anchor right underneath the detached paddle (y = paddle_top_y + 7..8)
    hand_y = paddle_top_y + 7
    sh_y = 29 + body_dy  # shoulder line
    hip_y = 46 + body_dy
    floor_y = 59

    # --- 1. LEGS & SHOES (heavier, sturdier stance matching fuller build) ---
    if leg_pose == "stand":
        # Left leg (wider)
        draw_rect(px, cx - 9, hip_y, cx - 2, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx - 8, hip_y, cx - 5, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx - 10, floor_y - 2, cx - 2, floor_y, C_SHOE_M)
        draw_rect(px, cx - 10, floor_y, cx - 2, floor_y, C_SHOE_H)
        # Right leg (wider)
        draw_rect(px, cx + 2, hip_y, cx + 9, floor_y - 2, C_PANTS_M)
        draw_rect(px, cx + 3, hip_y, cx + 6, floor_y - 3, C_PANTS_H)
        draw_rect(px, cx + 2, floor_y - 2, cx + 10, floor_y, C_SHOE_M)
        draw_rect(px, cx + 2, floor_y, cx + 10, floor_y, C_SHOE_H)
    elif leg_pose == "hurt_jump":
        draw_rect(px, cx - 10, hip_y - 2, cx - 3, floor_y - 5, C_PANTS_M)
        draw_rect(px, cx - 11, floor_y - 5, cx - 4, floor_y - 3, C_SHOE_M)
        draw_rect(px, cx + 3, hip_y - 2, cx + 10, floor_y - 4, C_PANTS_M)
        draw_rect(px, cx + 3, floor_y - 4, cx + 11, floor_y - 2, C_SHOE_M)
    elif leg_pose == "wide_brace":
        draw_line_thick(px, cx - 5, hip_y, cx - 10, floor_y - 2, C_PANTS_M, 2)
        draw_line_thick(px, cx + 5, hip_y, cx + 10, floor_y - 2, C_PANTS_M, 2)
        draw_rect(px, cx - 13, floor_y - 2, cx - 6, floor_y, C_SHOE_M)
        draw_rect(px, cx + 6, floor_y - 2, cx + 13, floor_y, C_SHOE_M)
    elif isinstance(leg_pose, tuple):
        lfx, lfy, rfx, rfy = leg_pose
        draw_line_thick(px, cx - 4, hip_y + 1, cx + lfx, floor_y - 2 + lfy, C_PANTS_S, 2)
        draw_rect(px, cx + lfx - 4, floor_y - 2 + lfy, cx + lfx + 3, floor_y + lfy, C_SHOE_M)
        draw_line_thick(px, cx + 4, hip_y + 1, cx + rfx, floor_y - 2 + rfy, C_PANTS_M, 2)
        draw_line_thick(px, cx + 4, hip_y + 1, cx + rfx, floor_y - 3 + rfy, C_PANTS_H, 1)
        draw_rect(px, cx + rfx - 3, floor_y - 2 + rfy, cx + rfx + 4, floor_y + rfy, C_SHOE_M)
        draw_rect(px, cx + rfx - 3, floor_y + rfy, cx + rfx + 4, floor_y + rfy, C_SHOE_H)

    # --- 2. RAISED ARMS (short yellow polo sleeves + tight dark rashguard/thermal long sleeves + fists) ---
    for side, fist_x in [(-1, 12), (1, 36)]:
        sx = cx + side * 11
        sy = sh_y + 3
        mid_x = int(round(sx * 0.52 + fist_x * 0.48))
        mid_y = int(round(sy * 0.50 + hand_y * 0.50))
        # Tight dark rashguard/thermal forearm sleeve all the way up to the wrist!
        draw_line_thick(px, mid_x, mid_y, fist_x, hand_y + 3, C_UNDER, 2)
        draw_line_thick(px, mid_x, mid_y - 1, fist_x, hand_y + 2, C_UNDER_H, 1)
        # Subtle dark cuff shadow right under fist
        draw_rect(px, fist_x - 2, hand_y + 3, fist_x + 2, hand_y + 4, C_UNDER_S)
        # Short yellow polo sleeve from shoulder to mid-arm
        draw_line_thick(px, sx, sy, mid_x, mid_y + 1, C_POLO_M, 2)
        draw_line_thick(px, sx, sy - 1, mid_x, mid_y, C_POLO_H, 1)
        # Raised fist holding bottom of detached paddle (x=10..14 and x=34..38)
        draw_rect(px, fist_x - 2, hand_y, fist_x + 2, hand_y + 2, C_SKIN_H)
        draw_rect(px, fist_x - 2, hand_y + 2, fist_x + 2, hand_y + 2, C_SKIN_S)

    # --- 3. LARGE ROUNDED FULL-FIGURED YELLOW POLO TORSO ---
    # Wider, rounder belly silhouette (22-24px wide across midsection!)
    draw_rect(px, cx - 11, sh_y, cx + 11, hip_y, C_POLO_M)
    draw_rect(px, cx - 12, sh_y + 3, cx + 12, hip_y - 2, C_POLO_M)
    # Soft belly highlight & broad shoulder highlight
    draw_rect(px, cx - 10, sh_y, cx + 10, sh_y + 2, C_POLO_H)
    draw_rect(px, cx - 7, sh_y + 7, cx + 5, hip_y - 4, C_POLO_H)
    # Rounded side & lower belly shadow folds
    draw_rect(px, cx - 12, sh_y + 4, cx - 11, hip_y - 2, C_POLO_S)
    draw_rect(px, cx + 11, sh_y + 4, cx + 12, hip_y - 2, C_POLO_S)
    draw_rect(px, cx - 11, hip_y - 2, cx + 11, hip_y, C_POLO_S)
    draw_rect(px, cx - 9, hip_y, cx + 9, hip_y + 1, C_POLO_D)
    # Tight dark rashguard crew-neck peeking out of open yellow polo collar
    draw_rect(px, cx - 4, sh_y - 1, cx + 4, sh_y + 4, C_UNDER)
    draw_rect(px, cx - 3, sh_y + 4, cx + 3, sh_y + 5, C_UNDER)
    draw_rect(px, cx - 2, sh_y + 1, cx + 2, sh_y + 3, C_UNDER_H)
    # Folded yellow polo collar flaps
    draw_rect(px, cx - 6, sh_y, cx - 4, sh_y + 3, C_POLO_H)
    draw_rect(px, cx + 4, sh_y, cx + 6, sh_y + 3, C_POLO_H)
    # Center polo placket
    draw_rect(px, cx - 1, sh_y + 6, cx + 1, sh_y + 11, C_POLO_S)
    px[cx, sh_y + 7] = C_POLO_D
    px[cx, sh_y + 10] = C_POLO_D

    # --- 4. HEAD (wider round cheeks, fuller chin, dark hair, distinctive narrow eyes!) ---
    hy = 15 + body_dy + head_dy
    # Fuller neck / chin transition
    draw_rect(px, cx - 5, sh_y - 2, cx + 5, sh_y, C_SKIN_S)
    # Broad, round friendly head (15px wide across cheeks!)
    draw_rect(px, cx - 7, hy + 3, cx + 7, hy + 11, C_SKIN_M)
    draw_rect(px, cx - 6, hy + 1, cx + 6, hy + 13, C_SKIN_M)
    # Soft round cheeks & double-chin contour
    draw_rect(px, cx - 6, hy + 4, cx + 5, hy + 9, C_SKIN_H)
    draw_rect(px, cx - 5, hy + 11, cx + 5, hy + 13, C_SKIN_S)
    draw_rect(px, cx - 3, hy + 12, cx + 3, hy + 13, C_SKIN_M)
    # Ears
    draw_rect(px, cx - 8, hy + 5, cx - 8, hy + 7, C_SKIN_S)
    draw_rect(px, cx + 8, hy + 5, cx + 8, hy + 7, C_SKIN_S)

    # Thick black hair with side bangs
    draw_rect(px, cx - 7, hy - 1, cx + 7, hy + 3, C_HAIR_D)
    draw_rect(px, cx - 6, hy - 2, cx + 6, hy + 2, C_HAIR_M)
    draw_rect(px, cx - 4, hy - 2, cx + 3, hy, C_HAIR_H)
    draw_rect(px, cx - 8, hy + 1, cx - 7, hy + 5, C_HAIR_D)
    draw_rect(px, cx + 7, hy + 1, cx + 8, hy + 5, C_HAIR_D)
    draw_rect(px, cx - 6, hy + 3, cx - 2, hy + 4, C_HAIR_D)
    draw_rect(px, cx + 2, hy + 3, cx + 6, hy + 4, C_HAIR_D)

    # Distinctive narrow eyes + expressive mouth
    ex_l = cx - 4 + (1 if facing_shift > 0 else 0)
    ex_r = cx + 2 + (1 if facing_shift > 0 else 0)
    ey = hy + 6
    if face_mode == "idle":
        # Expressive narrow horizontal eyes (3px wide x 1px tall, slight outer tilt)
        px[ex_l, ey] = OUTLINE
        px[ex_l + 1, ey] = OUTLINE
        px[ex_l + 2, ey + 1] = C_SKIN_S
        px[ex_r, ey + 1] = C_SKIN_S
        px[ex_r + 1, ey] = OUTLINE
        px[ex_r + 2, ey] = OUTLINE
        # Warm round cheeks
        px[ex_l, ey + 2] = C_CHEEK
        px[ex_r + 2, ey + 2] = C_CHEEK
        # Friendly knowing smile
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = OUTLINE
        px[cx - 3, ey + 3] = C_SKIN_S
        px[cx + 3, ey + 3] = C_SKIN_S
    elif face_mode == "blink":
        for x in (ex_l, ex_l + 1, ex_l + 2, ex_r, ex_r + 1, ex_r + 2):
            px[x, ey + 1] = OUTLINE
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = OUTLINE
    elif face_mode == "hurt":
        # Narrow shocked eyes (wide horizontally, tight 1-2px vertically, not big round anime eyes)
        draw_rect(px, ex_l - 1, ey, ex_l + 2, ey + 1, C_WHITE)
        draw_rect(px, ex_r, ey, ex_r + 3, ey + 1, C_WHITE)
        px[ex_l, ey] = OUTLINE
        px[ex_l + 1, ey] = OUTLINE
        px[ex_r + 1, ey] = OUTLINE
        px[ex_r + 2, ey] = OUTLINE
        draw_rect(px, cx - 2, ey + 3, cx + 2, ey + 5, C_MOUTH_R)
        draw_rect(px, cx - 1, ey + 3, cx + 1, ey + 3, C_WHITE)
    elif face_mode == "brace":
        # Tight narrow squint "> <"
        px[ex_l, ey] = OUTLINE
        px[ex_l + 1, ey + 1] = OUTLINE
        px[ex_l + 2, ey + 1] = OUTLINE
        px[ex_r, ey + 1] = OUTLINE
        px[ex_r + 1, ey + 1] = OUTLINE
        px[ex_r + 2, ey] = OUTLINE
        for mx in range(cx - 2, cx + 3):
            px[mx, ey + 4] = OUTLINE

    outlined = add_pixel_outline(im)
    opx = outlined.load()

    # Optional retro comic FX (matching Sergey's hurt/defeat exclamation & dust sparks!)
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
        # Crouching down as paddle drops to y=28..36 (fuller build + dark rashguard sleeves!)
        draw_rect(px, cx - 13, 56, cx - 6, 59, C_SHOE_M)
        draw_rect(px, cx + 6, 56, cx + 13, 59, C_SHOE_M)
        draw_rect(px, cx - 13, 46, cx + 13, 57, C_POLO_M)
        draw_rect(px, cx - 11, 46, cx + 11, 48, C_POLO_H)
        draw_rect(px, cx - 4, 47, cx + 4, 51, C_UNDER)
        # Dark rashguard arms + hands braced on floor
        draw_rect(px, cx - 14, 51, cx - 11, 56, C_UNDER)
        draw_rect(px, cx + 11, 51, cx + 14, 56, C_UNDER)
        draw_rect(px, cx - 14, 56, cx - 10, 58, C_SKIN_M)
        draw_rect(px, cx + 10, 56, cx + 14, 58, C_SKIN_M)
        # Wider round squished head + narrow squeezed eyes
        draw_rect(px, cx - 7, 38, cx + 7, 47, C_SKIN_M)
        draw_rect(px, cx - 7, 37, cx + 7, 40, C_HAIR_D)
        draw_rect(px, cx - 5, 42, cx - 2, 42, OUTLINE)
        draw_rect(px, cx + 2, 42, cx + 5, 42, OUTLINE)
        draw_rect(px, cx - 2, 45, cx + 2, 45, OUTLINE)
    else:
        # Fully flattened on floor under paddle (wide yellow polo + dark rashguard arms)
        top_h = 50 if stage == 3 else 52
        draw_rect(px, cx - 18, 56, cx - 14, 59, C_SKIN_M)
        draw_rect(px, cx + 14, 56, cx + 18, 59, C_SKIN_M)
        draw_rect(px, cx - 15, 55, cx - 12, 59, C_UNDER)
        draw_rect(px, cx + 12, 55, cx + 15, 59, C_UNDER)
        draw_rect(px, cx - 14, top_h + 3, cx + 14, 59, C_POLO_M)
        draw_rect(px, cx - 12, top_h + 3, cx + 12, top_h + 4, C_POLO_H)
        # Wide squished round head peeking out front + narrow eyes
        draw_rect(px, cx - 7, top_h, cx + 7, 59, C_SKIN_M)
        draw_rect(px, cx - 7, top_h, cx + 7, top_h + 2, C_HAIR_D)
        draw_rect(px, cx - 5, top_h + 4, cx - 2, top_h + 4, OUTLINE)
        draw_rect(px, cx + 2, top_h + 4, cx + 5, top_h + 4, OUTLINE)
        draw_rect(px, cx - 2, top_h + 6, cx + 2, top_h + 6, OUTLINE)

    outlined = add_pixel_outline(im)
    if stage == 4:
        # Gloom vertical anime lines on top right (matching Sergey's defeat frame 4!)
        opx = outlined.load()
        for idx, gx in enumerate([33, 35, 37, 39]):
            top_g = 30 - (idx % 2) * 3
            for gy in range(top_g, 40):
                opx[gx, gy] = C_FX_L if gy < 35 else C_FX_P
    return outlined


def build_skin2_body_sheet():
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

    # Row 1: RUN (6 frames, exact same paddle_top_y = [3,3,3,3,3,3], facing right — flipX handles left)
    run_poses = [
        ((-7, 0, 7, 0), 0),
        ((-5, -3, 3, 0), -1),
        ((-2, 0, 1, -2), 0),
        ((7, 0, -7, 0), 0),
        ((3, 0, -5, -3), -1),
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

    sheet.save(SKINS_DIR / "guest2-body-sheet.png")

    # Identical metadata geometry to Sergey so detached paddle fits pixel-for-pixel!
    sergey_meta = json.loads((SPRITES_DIR / "sergey-body-sheet.json").read_text(encoding="utf-8"))
    (SKINS_DIR / "guest2-body-sheet.json").write_text(json.dumps(sergey_meta, indent=2), encoding="utf-8")

    # 3x preview for visual QA
    sc = 3
    prev = Image.new("RGBA", (288 * sc, 256 * sc), (24, 21, 44, 255))
    prev.alpha_composite(sheet.resize((288 * sc, 256 * sc), Image.NEAREST))
    prev.save(SKINS_DIR / "guest2-body-preview.png")
    print("Built guest2-body-sheet.png + JSON + preview.")


def build_skin2_layered_portraits():
    """Generate 64x64 pseudo-pixel-art base + 5 emotion face overlays from skin2-ref.jpg."""
    PORTRAITS_G2_LAYERS.mkdir(parents=True, exist_ok=True)
    ref = Image.open(PHOTO_REF).convert("RGBA")  # 409x418

    # Tight square bust crop around face, hair, and bright yellow polo shoulders (above board game boxes)
    # Head center ~(216, 114), eyes ~(198,106) & (242,111), mouth ~(216,146)
    crop_box = (72, 16, 356, 300)  # 284x284
    bust = ref.crop(crop_box).convert("RGBA")
    w, h = bust.size  # 284x284

    # Clean foreground silhouette mask (head + hair + yellow polo shoulders, excluding bookshelves & game boxes)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    # Head & dark hair oval (center ~(146, 102), rx=66, ry=84)
    md.ellipse((78, 14, 214, 194), fill=255)
    # Wide yellow polo shoulders/torso
    md.polygon([
        (0, 284), (6, 210), (54, 162), (236, 162), (278, 210), (284, 284)
    ], fill=255)

    # Knock out bookshelf background pixels & board-game box edges outside face/polo colors
    bpx = bust.load()
    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = bpx[x, y]
            is_yellow_polo = (r > 135 and g > 105 and b < 95 and (r - b) > 55)
            is_dark_shirt = (y > 165 and 95 < x < 190 and r < 75 and g < 75 and b < 85)
            # Bottom-left blue Cascadia box (x<72, y>228) & bottom-right Harmonies box (x>192, y>238)
            if y > 226 and x < 78 and b > r:
                mpx[x, y] = 0
                continue
            if y > 168 and not is_yellow_polo and not is_dark_shirt:
                # Outside head/neck and not yellow polo -> check if bright shelf or game box
                dx = (x - 146) / 60.0
                dy = (y - 110) / 86.0
                if dx * dx + dy * dy > 0.95:
                    mpx[x, y] = 0
            if y <= 168:
                dx = (x - 146) / 64.0
                dy = (y - 102) / 82.0
                if dx * dx + dy * dy > 0.78 and r > 120 and g > 115 and b > 105 and abs(r - b) < 35:
                    mpx[x, y] = 0

    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.2))

    size = 64
    small_bust = bust.resize((size, size), Image.BILINEAR)
    small_mask = mask.resize((size, size), Image.BILINEAR)

    small_bust = ImageEnhance.Contrast(small_bust).enhance(1.16)
    small_bust = ImageEnhance.Color(small_bust).enhance(1.14)
    small_bust = ImageEnhance.Sharpness(small_bust).enhance(1.35)

    q_rgb = small_bust.convert("RGB").quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    qpx = q_rgb.load()
    smpx = small_mask.load()

    # Shift slightly down (+3px) so head sits cleanly centered inside 64x64 frame
    fg_base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fgpx = fg_base.load()
    shift_y = 3
    for y in range(size):
        sy = y - shift_y
        if sy < 0 or sy >= size:
            continue
        for x in range(size):
            if smpx[x, sy] >= 120:
                fgpx[x, y] = qpx[x, sy]

    # Fill any tiny gap at bottom-left/right where board game boxes were cropped with yellow polo color
    for y in range(52, 64):
        for x in range(8, 56):
            if fgpx[x, y][3] == 0 and fgpx[x, y - 1][3] > 0:
                fgpx[x, y] = fgpx[x, y - 1]

    base_outlined = add_pixel_outline(fg_base)
    base_outlined.save(PORTRAITS_G2_LAYERS / "base.png")

    def empty_layer():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Exact facial anchor points in 64x64 (after +3px vertical shift):
    # In 284x284 crop: left eye (126, 90), right eye (170, 95), mouth (144, 130)
    # Scaled * (64/284 = 0.2253) + (0, 3):
    # Left eye ~(28, 23), Right eye ~(38, 24), Mouth ~(32, 32)
    EL = (28, 23)
    ER = (38, 24)
    MY = 32

    # 1. face-wait.png: tiny natural eye sparkle
    face_wait = empty_layer()
    fwd = ImageDraw.Draw(face_wait)
    fwd.point((EL[0], EL[1]), fill=(255, 255, 255, 190))
    fwd.point((ER[0], ER[1]), fill=(255, 255, 255, 190))
    face_wait.save(PORTRAITS_G2_LAYERS / "face-wait.png")

    # 2. face-crit-fail.png: shocked NARROW almond eyes (preserving natural narrow eye shape!), forehead shock wash, open shocked mouth
    face_cf = empty_layer()
    fcpd = ImageDraw.Draw(face_cf)
    fcf_px = face_cf.load()
    for y in range(6, 22):
        for x in range(18, 48):
            if fgpx[x, y][3] > 0:
                alpha = int((22 - y) / 16.0 * 110)
                fcf_px[x, y] = (46, 86, 188, alpha)
    for ex, ey in [EL, ER]:
        # Narrow horizontal shocked eye (5px wide x 3px tall including outline, 1px white slit!)
        fcpd.rectangle([ex - 2, ey - 1, ex + 2, ey + 1], fill=(248, 248, 255, 255), outline=OUTLINE)
        fcpd.point((ex, ey), fill=(19, 17, 34, 255))
        fcpd.line([(ex - 2, ey - 3), (ex + 2, ey - 2)], fill=(34, 30, 44, 255))
    fcpd.rectangle([30, MY - 1, 35, MY + 3], fill=(116, 26, 44, 255), outline=OUTLINE)
    fcpd.line([(31, MY), (34, MY)], fill=(244, 238, 248, 255))
    face_cf.save(PORTRAITS_G2_LAYERS / "face-crit-fail.png")

    # 3. face-poker.png: ultra-narrow deadpan slits & straight flat mouth
    face_pk = empty_layer()
    fpkd = ImageDraw.Draw(face_pk)
    for ex, ey in [EL, ER]:
        fpkd.line([(ex - 2, ey - 2), (ex + 2, ey - 2)], fill=(34, 30, 44, 255))
        fpkd.line([(ex - 2, ey - 1), (ex + 2, ey - 1)], fill=(224, 186, 158, 255))
        fpkd.line([(ex - 2, ey), (ex + 2, ey)], fill=OUTLINE)
    fpkd.line([(29, MY + 1), (36, MY + 1)], fill=OUTLINE)
    face_pk.save(PORTRAITS_G2_LAYERS / "face-poker.png")

    # 4. face-success.png: happy narrow crescent eyes, warm blush, bright smile
    face_sc = empty_layer()
    fscd = ImageDraw.Draw(face_sc)
    for ex, ey in [EL, ER]:
        fscd.line([(ex - 2, ey - 2), (ex + 2, ey - 2)], fill=(36, 32, 46, 255))
        fscd.point((ex - 2, ey), fill=OUTLINE)
        fscd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fscd.point((ex + 2, ey), fill=OUTLINE)
        fscd.line([(ex - 2, ey + 1), (ex + 2, ey + 1)], fill=(238, 142, 134, 200))
    fscd.line([(29, MY), (36, MY)], fill=OUTLINE)
    fscd.rectangle([30, MY + 1, 35, MY + 2], fill=(248, 246, 252, 255))
    fscd.line([(30, MY + 3), (35, MY + 3)], fill=OUTLINE)
    face_sc.save(PORTRAITS_G2_LAYERS / "face-success.png")

    # 5. face-crit-success.png: ecstatic narrow curved happy eyes, rosy cheeks, huge beaming smile
    face_cs = empty_layer()
    fcsd = ImageDraw.Draw(face_cs)
    for ex, ey in [EL, ER]:
        fcsd.line([(ex - 2, ey - 3), (ex + 2, ey - 3)], fill=(36, 32, 46, 255))
        fcsd.point((ex - 2, ey), fill=OUTLINE)
        fcsd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fcsd.point((ex + 2, ey), fill=OUTLINE)
        fcsd.rectangle([ex - 2, ey + 1, ex + 2, ey + 2], fill=(246, 134, 136, 225))
    fcsd.rectangle([29, MY - 1, 36, MY + 4], fill=(196, 56, 76, 255), outline=OUTLINE)
    fcsd.line([(30, MY), (35, MY)], fill=(255, 252, 255, 255))
    fcsd.line([(30, MY + 1), (35, MY + 1)], fill=(255, 252, 255, 255))
    face_cs.save(PORTRAITS_G2_LAYERS / "face-crit-success.png")

    # Compose 3x preview sheet combining shared bg/fx + guest2 base/face for visual QA!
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
        comp.alpha_composite(Image.open(PORTRAITS_G2_LAYERS / face_f).convert("RGBA"))
        for fxf in fx_fs:
            comp.alpha_composite(Image.open(PORTRAITS_SHARED / fxf).convert("RGBA"))
        # Save clean avatar thumbnail for menu skin card on index 0
        if i == 0:
            comp.save(PORTRAITS_G2 / "avatar.png")
        sheet.alpha_composite(comp.resize((size * ps, size * ps), Image.NEAREST), (12 + i * (size * ps + 12), 12))
    sheet.save(PORTRAITS_G2 / "portraits-preview.png")
    print("Built Skin #2 layered portraits + avatar + preview sheet.")


if __name__ == "__main__":
    build_skin2_body_sheet()
    build_skin2_layered_portraits()
