"""
Build all Stage 1 game assets for Dicefest Arkanoid:
1. Detached Sergey sprite sheet (48x64) without baked paddle + metadata JSON
2. 9-slice / 3-part pixel-art paddle sprites extracted from canonical backup
3. 3D-projected spinning pixel-art D20 ball spritesheet (13x13, 12 frames)
4. 5 static pseudo-pixel-art Sergey emotion portraits from sergey-agrikolov.webp
   (wait, crit-fail, poker, success, crit-success)
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BACKUP_SHEET = ROOT / "assets" / "sprites" / "backup" / "sergey-sheet.png"
PHOTO_REF = ROOT / "sergey-agrikolov.webp"
OUT_DIR = ROOT / "assets" / "sprites"
PORTRAITS_DIR = OUT_DIR / "portraits"

OUTLINE = (19, 17, 34, 255)


def build_detached_sergey_and_paddle():
    """Remove baked paddle from canonical 48x64 backup sheet and export clean paddle parts."""
    src = Image.open(BACKUP_SHEET).convert("RGBA")
    body = src.copy()
    px = body.load()

    # Exact detected paddle top Y per frame in backup 48x64 sheet
    frame_defs = [
        ("idle", 0, [3, 3, 3, 3], True),
        ("run", 1, [3, 3, 3, 3, 3, 3], True),
        ("hurt", 2, [5, 1, 2, 4], True),
        ("defeat", 3, [6, 13, 28, 40, 42], False),
    ]

    # Export exact paddle parts from idle frame 0 (x=5..42, y=3..11 -> 38x9)
    # Note: bottom row y=9..11 at x=9..15 and x=33..39 has Sergey's fists in frame 0,
    # whereas x=16..32 has pure uninterrupted paddle!
    # Wait: let's inspect defeat frame 2 (col=2, row=3, top=28) which has ZERO fists overlapping!
    defeat_f2_ox = 2 * 48
    defeat_f2_oy = 3 * 64 + 28
    clean_paddle = src.crop((defeat_f2_ox + 5, defeat_f2_oy, defeat_f2_ox + 43, defeat_f2_oy + 9))
    clean_paddle.save(OUT_DIR / "paddle-full.png")

    # Split into left cap (8x9), seamless center tile (8x9), right cap (8x9)
    paddle_left = clean_paddle.crop((0, 0, 8, 9))
    paddle_mid = clean_paddle.crop((15, 0, 23, 9))
    paddle_right = clean_paddle.crop((30, 0, 38, 9))
    paddle_left.save(OUT_DIR / "paddle-left.png")
    paddle_mid.save(OUT_DIR / "paddle-mid.png")
    paddle_right.save(OUT_DIR / "paddle-right.png")

    # Erase baked paddle pixels in every frame of body sheet
    frame_paddle_offsets = {}
    origin_y_px = 60  # origin.y = 0.9375 * 64 = 60

    for anim_name, row, top_ys, has_fists in frame_defs:
        offsets = []
        for col, top_y in enumerate(top_ys):
            ox = col * 48
            oy = row * 64
            # In defeat frames 0 and 1, Sergey still has raised hands touching bottom of paddle
            fists_on_paddle = has_fists or (anim_name == "defeat" and col in (0, 1))

            for dy in range(9):
                y = top_y + dy
                if y < 0 or y >= 64:
                    continue
                for x in range(5, 43):
                    # Preserve Sergey's raised fists (x=9..15 and x=33..39 at dy=6,7,8)
                    if fists_on_paddle and dy >= 6 and ((9 <= x <= 15) or (33 <= x <= 39)):
                        # Clean corner paddle pixels just outside the fist rounded corners
                        if dy == 6 and x in (9, 15, 33, 39):
                            px[ox + x, oy + y] = (0, 0, 0, 0)
                        continue
                    px[ox + x, oy + y] = (0, 0, 0, 0)

            # Ensure crisp top outline on fists if fists are present
            if fists_on_paddle:
                outline_y = top_y + 6
                for fx_start, fx_end in [(10, 14), (34, 38)]:
                    if 0 <= outline_y < 64:
                        for x in range(fx_start, fx_end + 1):
                            # Keep existing outline or reinforce if skin is directly below
                            if px[ox + x, oy + outline_y][3] == 0 and px[ox + x, oy + outline_y + 1][3] > 0:
                                px[ox + x, oy + outline_y] = OUTLINE

            # Paddle center Y relative to feet origin (y=60)
            paddle_center_y = top_y + 4.5
            offsets.append(round(paddle_center_y - origin_y_px, 2))
        frame_paddle_offsets[anim_name] = offsets

    body.save(OUT_DIR / "sergey-body-sheet.png")

    meta = {
        "frameWidth": 48,
        "frameHeight": 64,
        "defaultScale": 2.0,
        "columns": 6,
        "rows": 4,
        "origin": {"x": 0.5, "y": 0.9375},
        "paddle": {
            "offsetX": 0,
            "offsetY": -52.5,
            "baseWidth": 54,
            "minWidth": 30,
            "maxWidth": 84,
            "height": 9,
            "capWidth": 8,
            "frameOffsetsY": frame_paddle_offsets,
        },
        "animations": {
            "idle": {"row": 0, "frames": [0, 1, 2, 3], "frameRate": 6, "repeat": -1},
            "run": {"row": 1, "frames": [6, 7, 8, 9, 10, 11], "frameRate": 11, "repeat": -1},
            "hurt": {"row": 2, "frames": [12, 13, 14, 15], "frameRate": 9, "repeat": 0},
            "defeat": {"row": 3, "frames": [18, 19, 20, 21, 22], "frameRate": 7, "repeat": 0},
        },
    }
    (OUT_DIR / "sergey-body-sheet.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Build a 3x labeled preview sheet for visual inspection
    scale = 3
    preview = Image.new("RGBA", (288 * scale, 256 * scale + 60), (24, 21, 44, 255))
    scaled_body = body.resize((288 * scale, 256 * scale), Image.NEAREST)
    preview.alpha_composite(scaled_body, (0, 0))
    # Paste paddle parts at bottom of preview
    pad_scaled = clean_paddle.resize((38 * scale, 9 * scale), Image.NEAREST)
    preview.alpha_composite(pad_scaled, (16, 256 * scale + 16))
    l_s = paddle_left.resize((8 * scale, 9 * scale), Image.NEAREST)
    m_s = paddle_mid.resize((8 * scale, 9 * scale), Image.NEAREST)
    r_s = paddle_right.resize((8 * scale, 9 * scale), Image.NEAREST)
    preview.alpha_composite(l_s, (160, 256 * scale + 16))
    preview.alpha_composite(m_s, (192, 256 * scale + 16))
    preview.alpha_composite(r_s, (224, 256 * scale + 16))
    preview.save(OUT_DIR / "sergey-body-preview.png")
    print("Built sergey-body-sheet.png, metadata JSON, and 3-part paddle.")


def build_d20_ball_sheet():
    """Render a crisp 3D-projected rotating icosahedron (d20) pixel-art spritesheet with facet ridges."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw_verts = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    for x, y, z in raw_verts:
        l = math.sqrt(x * x + y * y + z * z)
        verts.append((x / l, y / l, z / l))

    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]

    # Dicefest vibrant crystal-indigo/cyan d20 shading ramp + crisp facet ridge color
    ramp = [
        (64, 42, 132, 255),    # deepest shadow facet
        (94, 68, 184, 255),    # shadow facet
        (132, 104, 232, 255),  # mid violet
        (174, 148, 255, 255),  # bright lavender
        (220, 208, 255, 255),  # high specular
        (250, 246, 255, 255),  # peak highlight
    ]
    ridge_col = (52, 34, 108, 255)
    light = (-0.42, -0.58, 0.70)
    ll = math.sqrt(sum(c * c for c in light))
    light = tuple(c / ll for c in light)

    frame_size = 16
    num_frames = 12
    sheet = Image.new("RGBA", (frame_size * num_frames, frame_size), (0, 0, 0, 0))

    radius = 6.35
    center = (frame_size - 1) / 2.0

    def rot_xyz(v, ax, ay, az):
        x, y, z = v
        cx, sx = math.cos(ax), math.sin(ax)
        y, z = y * cx - z * sx, y * sx + z * cx
        cy, sy = math.cos(ay), math.sin(ay)
        x, z = x * cy + z * sy, -x * sy + z * cy
        cz, sz = math.cos(az), math.sin(az)
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x, y, z)

    def sign(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    def point_in_tri(pt, v1, v2, v3):
        d1 = sign(pt, v1, v2)
        d2 = sign(pt, v2, v3)
        d3 = sign(pt, v3, v1)
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        return not (has_neg and has_pos)

    for fi in range(num_frames):
        t = fi / num_frames
        ay = t * (2.0 * math.pi / 5.0) * 2.0
        ax = 0.38 + 0.25 * math.sin(t * 2.0 * math.pi)
        az = 0.18 * math.cos(t * 2.0 * math.pi)

        rverts = [rot_xyz(v, ax, ay, az) for v in verts]

        vis_faces = []
        for idx, (i0, i1, i2) in enumerate(faces):
            v0, v1, v2 = rverts[i0], rverts[i1], rverts[i2]
            e1 = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
            e2 = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
            nx = e1[1] * e2[2] - e1[2] * e2[1]
            ny = e1[2] * e2[0] - e1[0] * e2[2]
            nz = e1[0] * e2[1] - e1[1] * e2[0]
            cx = (v0[0] + v1[0] + v2[0]) / 3.0
            cy = (v0[1] + v1[1] + v2[1]) / 3.0
            cz = (v0[2] + v1[2] + v2[2]) / 3.0
            if nx * cx + ny * cy + nz * cz < 0:
                nx, ny, nz = -nx, -ny, -nz
            nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / nl, ny / nl, nz / nl

            if nz > 0.0:
                dot = nx * light[0] + ny * light[1] + nz * light[2]
                norm_d = max(0.0, min(1.0, (dot + 0.30) / 1.25))
                if idx % 2 == 0:
                    norm_d = min(1.0, norm_d + 0.08)
                c_idx = min(len(ramp) - 1, int(norm_d * len(ramp)))
                p0 = (center + v0[0] * radius, center + v0[1] * radius)
                p1 = (center + v1[0] * radius, center + v1[1] * radius)
                p2 = (center + v2[0] * radius, center + v2[1] * radius)
                vis_faces.append((cz, p0, p1, p2, ramp[c_idx], idx))

        vis_faces.sort(key=lambda item: item[0])

        frame = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
        fpx = frame.load()
        face_id_map = [[-1] * frame_size for _ in range(frame_size)]

        for y in range(1, frame_size - 1):
            for x in range(1, frame_size - 1):
                # Keep silhouette tight and polyhedral without stray 1px corner spikes
                if (x - center) ** 2 + (y - center) ** 2 > (radius + 0.15) ** 2:
                    continue
                pt = (float(x), float(y))
                chosen_color = None
                chosen_id = -1
                for _, p0, p1, p2, col, fid in vis_faces:
                    if point_in_tri(pt, p0, p1, p2):
                        chosen_color = col
                        chosen_id = fid
                if chosen_color is not None:
                    fpx[x, y] = chosen_color
                    face_id_map[y][x] = chosen_id

        # Darken subtle facet ridge pixels where adjacent triangles meet so facets clearly pop!
        outlined = frame.copy()
        opx = outlined.load()
        for y in range(1, frame_size - 1):
            for x in range(1, frame_size - 1):
                fid = face_id_map[y][x]
                if fid != -1:
                    # If right or bottom neighbor belongs to a different front facet, draw subtle ridge
                    if (face_id_map[y][x + 1] != -1 and face_id_map[y][x + 1] != fid) or (
                        face_id_map[y + 1][x] != -1 and face_id_map[y + 1][x] != fid
                    ):
                        r, g, b, a = fpx[x, y]
                        opx[x, y] = (
                            int(r * 0.62 + ridge_col[0] * 0.38),
                            int(g * 0.62 + ridge_col[1] * 0.38),
                            int(b * 0.62 + ridge_col[2] * 0.38),
                            255,
                        )

        # Crisp 1px dark outer outline
        for y in range(frame_size):
            for x in range(frame_size):
                if fpx[x, y][3] == 0:
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < frame_size and 0 <= ny < frame_size and fpx[nx, ny][3] > 0:
                            opx[x, y] = OUTLINE
                            break

        # Golden engraved d20 number glint on front-most triangle center
        best_face = max(vis_faces, key=lambda item: item[0])
        _, p0, p1, p2, _, _ = best_face
        gx = int(round((p0[0] + p1[0] + p2[0]) / 3.0))
        gy = int(round((p0[1] + p1[1] + p2[1]) / 3.0))
        if 3 <= gx < frame_size - 3 and 3 <= gy < frame_size - 3 and fpx[gx, gy][3] > 0:
            opx[gx, gy] = (255, 224, 102, 255)
            if fpx[gx + 1, gy][3] > 0:
                opx[gx + 1, gy] = (255, 242, 166, 255)

        sheet.alpha_composite(outlined, (fi * frame_size, 0))

    sheet.save(OUT_DIR / "d20-ball-sheet.png")
    meta = {
        "frameWidth": frame_size,
        "frameHeight": frame_size,
        "frames": num_frames,
        "frameRate": 14,
        "radius": 7.0,
    }
    (OUT_DIR / "d20-ball-sheet.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    prev = Image.new("RGBA", (frame_size * num_frames * 4 + 24, frame_size * 4 + 24), (24, 21, 44, 255))
    prev.alpha_composite(sheet.resize((frame_size * num_frames * 4, frame_size * 4), Image.NEAREST), (12, 12))
    prev.save(OUT_DIR / "d20-ball-preview.png")
    print("Built d20-ball-sheet.png (16x16, 12 frames).")


def build_sergey_portraits():
    """
    Generate 5 static pseudo-pixel-art portraits (64x64 native, saved cleanly at 64x64)
    derived from sergey-agrikolov.webp with distinct emotions for the D20 popup:
      - sergey-wait.png
      - sergey-crit-fail.png
      - sergey-poker.png
      - sergey-success.png
      - sergey-crit-success.png
    """
    PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)
    ref = Image.open(PHOTO_REF).convert("RGBA")

    # Crop bust around Sergey's head, beard, navy lapels, lavender shirt & purple tie
    # In 467x815 photo: head is roughly x=190..335, y=88..300; shoulders/tie extend to y=420
    # Let's make a clean square bust crop centered on Sergey's head & upper chest!
    crop_box = (118, 92, 398, 372)  # 280x280 square
    bust = ref.crop(crop_box).convert("RGBA")

    # Clean the dark video caption rectangle on top-left of his forehead/hair
    # In original coords, caption bar was roughly x=100..366, y=90..130
    # In bust coords (offset -118, -92), that's x=0..248, y=0..38.
    # Let's replace background outside Sergey's silhouette with clean thematic arcade backdrop
    # and softly paint clean dark-brown hair tones over the tiny subtitle overlap on his hair!
    bpx = bust.load()
    w, h = bust.size  # 280x280

    # First, create a clean foreground mask for Sergey (head + hair + shoulders/suit + tie)
    # Using elliptical head + trapezoid torso mask refined by color
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    # Head + hair ellipse (center ~(148, 108), rx=68, ry=92)
    md.ellipse((78, 16, 218, 206), fill=255)
    # Neck + shoulders / suit jacket
    md.polygon([
        (10, 280), (18, 198), (74, 166), (222, 166), (268, 204), (275, 280)
    ], fill=255)
    # Left raised pointing hand/arm is around x=0..95, y=170..280 - keep torso crisp & symmetrical
    # Clean away the bright beige bookshelf strips leaking inside the top corners of the ellipse
    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.5))

    # Paint over subtitle text in top-left of bust (y=0..38, x=0..180) with hair tones where hair is
    # Hair color sample from his clean right hair side (~x=175, y=52)
    hair_dark = (68, 52, 42)
    hair_mid = (94, 74, 58)
    hair_hi = (118, 96, 76)
    for y in range(0, 42):
        for x in range(0, 230):
            r, g, b, _ = bpx[x, y]
            # Detect subtitle box (either very dark gray box or bright white text letters inside y<38)
            is_white_text = r > 170 and g > 170 and b > 170 and y < 38 and x < 195
            is_dark_caption = (abs(r - g) < 12 and abs(g - b) < 12 and r < 85) and y < 38 and x < 195
            if is_white_text or is_dark_caption:
                # Inside hair oval -> fill with textured brown hair; outside -> let background mask handle
                dx = (x - 148) / 68.0
                dy = (y - 96) / 86.0
                if dx * dx + dy * dy <= 1.0:
                    # Subtle hair strand variation
                    strand = ((x * 7 + y * 3) % 11) / 11.0
                    c = hair_dark if strand < 0.45 else (hair_mid if strand < 0.8 else hair_hi)
                    bpx[x, y] = (*c, 255)

    # Also refine background mask by knocking out bright neutral bookshelf colors near edges
    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = bpx[x, y]
            # Bookshelf white/cream background near upper half outside face core
            if y < 188:
                dx = (x - 144) / 58.0
                dy = (y - 108) / 86.0
                dist = dx * dx + dy * dy
                if dist > 0.68 and r > 140 and g > 135 and b > 120 and abs(r - b) < 42:
                    mpx[x, y] = 0
                if dist > 0.82 and (x < 88 or x > 198):
                    mpx[x, y] = 0

    # Downsample bust + mask to 64x64 crisp pseudo-pixel-art!
    size = 64
    small_bust = bust.resize((size, size), Image.BILINEAR)
    small_mask = mask.resize((size, size), Image.BILINEAR)

    # Enhance contrast & color slightly so facial features pop at 64x64
    small_bust = ImageEnhance.Contrast(small_bust).enhance(1.18)
    small_bust = ImageEnhance.Color(small_bust).enhance(1.12)
    small_bust = ImageEnhance.Sharpness(small_bust).enhance(1.4)

    # Posterize / quantize to crisp retro 28-color palette for true pseudo-pixel-art look
    q_rgb = small_bust.convert("RGB").quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    qpx = q_rgb.load()
    smpx = small_mask.load()

    # Build clean foreground sprite (64x64 RGBA with transparent BG + 1px dark outline)
    fg_base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fgpx = fg_base.load()
    for y in range(size):
        for x in range(size):
            if smpx[x, y] >= 120:
                fgpx[x, y] = qpx[x, y]

    # Add 1px pixel-art dark outline around silhouette
    def add_outline(img):
        out = img.copy()
        ipx = img.load()
        opx = out.load()
        for y in range(size):
            for x in range(size):
                if ipx[x, y][3] == 0:
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < size and 0 <= ny < size and ipx[nx, ny][3] > 0:
                            opx[x, y] = OUTLINE
                            break
        return out

    # Helper to make themed pixel backdrop
    def make_backdrop(top_c, bot_c, accent_c=None, rays=False, vignette=False):
        bg = Image.new("RGBA", (size, size), (0, 0, 0, 255))
        d = ImageDraw.Draw(bg)
        for y in range(size):
            t = y / (size - 1)
            # Stepped pixel gradient (6 bands) for retro look
            tb = round(t * 5) / 5.0
            r = int(top_c[0] * (1 - tb) + bot_c[0] * tb)
            g = int(top_c[1] * (1 - tb) + bot_c[1] * tb)
            b = int(top_c[2] * (1 - tb) + bot_c[2] * tb)
            d.line([(0, y), (size - 1, y)], fill=(r, g, b, 255))
        if rays and accent_c:
            cx, cy = 34, 28
            for angle_deg in range(0, 360, 30):
                rad = math.radians(angle_deg)
                x2 = cx + int(math.cos(rad) * 56)
                y2 = cy + int(math.sin(rad) * 56)
                d.line([(cx, cy), (x2, y2)], fill=accent_c, width=2)
        if vignette:
            bpx2 = bg.load()
            for y in range(size):
                for x in range(size):
                    dx = (x - 32) / 32.0
                    dy = (y - 32) / 32.0
                    if dx * dx + dy * dy > 0.72:
                        r, g, b, a = bpx2[x, y]
                        bpx2[x, y] = (int(r * 0.7), int(g * 0.7), int(b * 0.7), 255)
        return bg

    def draw_sparkle(draw, cx, cy, col, big=False):
        draw.point((cx, cy), fill=(255, 255, 255, 255))
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            draw.point((cx + dx, cy + dy), fill=col)
        if big:
            for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                draw.point((cx + dx, cy + dy), fill=col)

    def draw_frame_border(img, border_col):
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, size - 1, size - 1], outline=OUTLINE)
        d.rectangle([1, 1, size - 2, size - 2], outline=border_col)

    # Locate key facial anchors in 64x64 bust coordinates!
    # In 280x280 bust: left eye ~(120, 128), right eye ~(166, 134), mouth ~(142, 168)
    # Scaled * (64/280 = 0.2286):
    # Left eye ~(27, 29), Right eye ~(38, 30), Mouth ~(32, 38)
    # Let's refine emotion pixel edits carefully on copies of fg_base!

    def tint_fg(img, r_mul, g_mul, b_mul, top_blue_shock=False):
        out = img.copy()
        opx = out.load()
        for y in range(size):
            for x in range(size):
                r, g, b, a = opx[x, y]
                if a == 0:
                    continue
                nr = min(255, int(r * r_mul))
                ng = min(255, int(g * g_mul))
                nb = min(255, int(b * b_mul))
                if top_blue_shock and y < 29:
                    f = (29 - y) / 29.0 * 0.45
                    nr = int(nr * (1 - f) + 56 * f)
                    ng = int(ng * (1 - f) + 92 * f)
                    nb = int(nb * (1 - f) + 178 * f)
                opx[x, y] = (nr, ng, nb, a)
        return out

    # 1. WAIT (neutral ironic focus, directly honoring photo)
    layers_dir = PORTRAITS_DIR / "layers"
    layers_dir.mkdir(parents=True, exist_ok=True)

    # Save clean base Sergey portrait layer (transparent background + 1px dark outline)
    base_outlined = add_outline(fg_base)
    base_outlined.save(layers_dir / "sergey-base.png")

    # Helper for crisp transparent overlay layers
    def empty_layer():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # --- BACKGROUNDS (seamless 64x64, without border so CSS animates/rotates cleanly) ---
    wait_bg = make_backdrop((44, 34, 88), (24, 19, 52), vignette=True)
    wait_bg.save(layers_dir / "bg-wait.png")

    cf_bg = make_backdrop((112, 24, 44), (48, 14, 28), accent_c=(164, 38, 62, 255), rays=True)
    cf_bg.save(layers_dir / "bg-crit-fail.png")

    pk_bg = make_backdrop((54, 58, 76), (30, 32, 46), vignette=True)
    pk_bg.save(layers_dir / "bg-poker.png")

    sc_bg = make_backdrop((28, 102, 92), (20, 48, 62), vignette=True)
    sc_bg.save(layers_dir / "bg-success.png")

    cs_bg = make_backdrop((124, 62, 188), (64, 28, 122), accent_c=(244, 192, 66, 255), rays=True)
    cs_bg.save(layers_dir / "bg-crit-success.png")

    # --- FACE EMOTION OVERLAY LAYERS (transparent PNG: only eyes, brows, mouth, blush/tint) ---
    # Wait face: subtle eye glint only (preserves Sergey's real photo expression)
    face_wait = empty_layer()
    fwd = ImageDraw.Draw(face_wait)
    fwd.point((26, 29), fill=(255, 255, 255, 190))
    fwd.point((37, 30), fill=(255, 255, 255, 190))
    face_wait.save(layers_dir / "face-wait.png")

    # Crit Fail face: wide shocked eyes + worried brows + open shock mouth + forehead shock shadow
    face_cf = empty_layer()
    fcpd = ImageDraw.Draw(face_cf)
    # Soft blue shock wash across forehead pixels where Sergey exists
    fg_src_px = fg_base.load()
    fcf_px = face_cf.load()
    for y in range(6, 27):
        for x in range(16, 48):
            if fg_src_px[x, y][3] > 0:
                alpha = int((27 - y) / 21.0 * 115)
                fcf_px[x, y] = (46, 86, 188, alpha)
    for ex, ey in [(27, 29), (38, 30)]:
        fcpd.rectangle([ex - 2, ey - 2, ex + 2, ey + 2], fill=(248, 248, 255, 255), outline=OUTLINE)
        fcpd.point((ex, ey), fill=(19, 17, 34, 255))
        fcpd.line([(ex - 2, ey - 4), (ex + 2, ey - 3)], fill=(54, 36, 26, 255))
    fcpd.rectangle([30, 39, 35, 43], fill=(116, 26, 44, 255), outline=OUTLINE)
    fcpd.line([(31, 40), (34, 40)], fill=(244, 238, 248, 255))
    face_cf.save(layers_dir / "face-crit-fail.png")

    # Poker face: flat eyelids, flat brows, neutral straight mouth
    face_pk = empty_layer()
    fpkd = ImageDraw.Draw(face_pk)
    for ex, ey in [(27, 29), (38, 30)]:
        fpkd.line([(ex - 2, ey - 2), (ex + 2, ey - 2)], fill=(58, 40, 30, 255))
        fpkd.rectangle([ex - 2, ey - 1, ex + 2, ey + 1], fill=(224, 200, 184, 255))
        fpkd.line([(ex - 2, ey), (ex + 2, ey)], fill=OUTLINE)
        fpkd.point((ex, ey + 1), fill=(26, 22, 34, 255))
    fpkd.line([(29, 40), (35, 40)], fill=OUTLINE)
    face_pk.save(layers_dir / "face-poker.png")

    # Success face: happy crinkling eyes, warm blush, bright smile
    face_sc = empty_layer()
    fscd = ImageDraw.Draw(face_sc)
    for ex, ey in [(27, 29), (38, 30)]:
        fscd.line([(ex - 2, ey - 3), (ex + 2, ey - 3)], fill=(62, 42, 30, 255))
        fscd.point((ex - 2, ey), fill=OUTLINE)
        fscd.line([(ex - 1, ey - 1), (ex + 1, ey - 1)], fill=OUTLINE)
        fscd.point((ex + 2, ey), fill=OUTLINE)
        fscd.line([(ex - 1, ey + 2), (ex + 1, ey + 2)], fill=(238, 142, 134, 220))
    fscd.line([(29, 39), (36, 39)], fill=OUTLINE)
    fscd.rectangle([30, 40, 35, 41], fill=(248, 246, 252, 255))
    fscd.line([(30, 42), (35, 42)], fill=OUTLINE)
    face_sc.save(layers_dir / "face-success.png")

    # Crit Success face: ecstatic ^ ^ eyes, rosy cheeks, huge beaming smile
    face_cs = empty_layer()
    fcsd = ImageDraw.Draw(face_cs)
    for ex, ey in [(27, 29), (38, 30)]:
        fcsd.line([(ex - 2, ey - 4), (ex + 2, ey - 4)], fill=(64, 44, 30, 255))
        fcsd.point((ex - 2, ey), fill=OUTLINE)
        fcsd.point((ex - 1, ey - 1), fill=OUTLINE)
        fcsd.point((ex, ey - 2), fill=OUTLINE)
        fcsd.point((ex + 1, ey - 1), fill=OUTLINE)
        fcsd.point((ex + 2, ey), fill=OUTLINE)
        fcsd.rectangle([ex - 2, ey + 2, ex + 1, ey + 3], fill=(246, 134, 136, 235))
    fcsd.rectangle([29, 38, 36, 43], fill=(196, 56, 76, 255), outline=OUTLINE)
    fcsd.line([(30, 39), (35, 39)], fill=(255, 252, 255, 255))
    fcsd.line([(30, 40), (35, 40)], fill=(255, 252, 255, 255))
    face_cs.save(layers_dir / "face-crit-success.png")

    # --- FX OVERLAY LAYERS (independent animated particles/icons per outcome) ---
    # Wait FX: floating pixel "?"
    fx_wait = empty_layer()
    wd = ImageDraw.Draw(fx_wait)
    q_col = (214, 194, 255, 255)
    for px_x, px_y in [(52, 8), (53, 7), (54, 7), (55, 8), (55, 9), (54, 10), (53, 11), (53, 13)]:
        wd.point((px_x, px_y), fill=q_col)
    fx_wait.save(layers_dir / "fx-wait.png")

    # Crit Fail FX 1: red shock marks (blink/flash)
    fx_cf_shock = empty_layer()
    fcs1 = ImageDraw.Draw(fx_cf_shock)
    fcs1.line([(6, 8), (11, 13)], fill=(255, 118, 132, 255), width=2)
    fcs1.line([(12, 6), (14, 11)], fill=(255, 118, 132, 255), width=1)
    fcs1.line([(5, 15), (10, 16)], fill=(255, 118, 132, 255), width=1)
    fx_cf_shock.save(layers_dir / "fx-crit-fail-shock.png")

    # Crit Fail FX 2: blue comic sweat drop (slides down temple!)
    fx_cf_sweat = empty_layer()
    fcs2 = ImageDraw.Draw(fx_cf_sweat)
    for sx, sy in [
        (48, 16), (48, 17),
        (47, 18), (48, 18), (49, 18),
        (46, 19), (47, 19), (48, 19), (49, 19), (50, 19),
        (46, 20), (47, 20), (48, 20), (49, 20), (50, 20),
        (47, 21), (48, 21), (49, 21),
    ]:
        fcs2.point((sx, sy), fill=(112, 216, 255, 255))
    fcs2.point((47, 19), fill=(242, 252, 255, 255))
    fx_cf_sweat.save(layers_dir / "fx-crit-fail-sweat.png")

    # Poker FX: deadpan "..."
    fx_pk = empty_layer()
    fpfx = ImageDraw.Draw(fx_pk)
    for dx in (47, 51, 55):
        fpfx.rectangle([dx, 10, dx + 1, 11], fill=(196, 202, 224, 255))
    fx_pk.save(layers_dir / "fx-poker.png")

    # Success FX: emerald & warm sparkles (split into 2 layers for alternating twinkle!)
    fx_sc1 = empty_layer()
    draw_sparkle(ImageDraw.Draw(fx_sc1), 11, 12, (124, 255, 212, 255), big=True)
    draw_sparkle(ImageDraw.Draw(fx_sc1), 55, 28, (255, 244, 168, 255), big=False)
    fx_sc1.save(layers_dir / "fx-success-1.png")

    fx_sc2 = empty_layer()
    draw_sparkle(ImageDraw.Draw(fx_sc2), 53, 14, (124, 255, 212, 255), big=False)
    draw_sparkle(ImageDraw.Draw(fx_sc2), 10, 30, (164, 255, 232, 255), big=False)
    fx_sc2.save(layers_dir / "fx-success-2.png")

    # Crit Success FX: golden celebratory stars (2 alternating twinkling/floating layers!)
    fx_cs1 = empty_layer()
    fcsa = ImageDraw.Draw(fx_cs1)
    draw_sparkle(fcsa, 10, 11, (255, 224, 92, 255), big=True)
    draw_sparkle(fcsa, 56, 26, (255, 246, 178, 255), big=False)
    draw_sparkle(fcsa, 14, 42, (164, 244, 255, 255), big=False)
    fx_cs1.save(layers_dir / "fx-crit-success-1.png")

    fx_cs2 = empty_layer()
    fcsb = ImageDraw.Draw(fx_cs2)
    draw_sparkle(fcsb, 54, 10, (255, 224, 92, 255), big=True)
    draw_sparkle(fcsb, 8, 28, (255, 246, 178, 255), big=False)
    draw_sparkle(fcsb, 52, 40, (255, 168, 240, 255), big=False)
    fx_cs2.save(layers_dir / "fx-crit-success-2.png")

    # Also compose flat fallback previews from the exact same layers!
    composed_defs = [
        ("sergey-wait.png", wait_bg, base_outlined, face_wait, [fx_wait], (132, 102, 224, 255)),
        ("sergey-crit-fail.png", cf_bg, base_outlined, face_cf, [fx_cf_shock, fx_cf_sweat], (238, 72, 98, 255)),
        ("sergey-poker.png", pk_bg, base_outlined, face_pk, [fx_pk], (132, 140, 172, 255)),
        ("sergey-success.png", sc_bg, base_outlined, face_sc, [fx_sc1, fx_sc2], (68, 224, 172, 255)),
        ("sergey-crit-success.png", cs_bg, base_outlined, face_cs, [fx_cs1, fx_cs2], (255, 212, 74, 255)),
    ]
    for fname, bg_l, body_l, face_l, fx_list, bcol in composed_defs:
        comp = bg_l.copy()
        comp.alpha_composite(body_l)
        comp.alpha_composite(face_l)
        for fxl in fx_list:
            comp.alpha_composite(fxl)
        draw_frame_border(comp, bcol)
        comp.save(PORTRAITS_DIR / fname)

    # Build a 3x contact sheet of all 5 portraits for visual inspection
    names = [d[0] for d in composed_defs]
    ps = 3
    sheet = Image.new("RGBA", ((size * ps + 12) * len(names) + 12, size * ps + 24), (20, 17, 36, 255))
    for i, nm in enumerate(names):
        im = Image.open(PORTRAITS_DIR / nm).convert("RGBA")
        im_s = im.resize((size * ps, size * ps), Image.NEAREST)
        sheet.alpha_composite(im_s, (12 + i * (size * ps + 12), 12))
    sheet.save(PORTRAITS_DIR / "portraits-preview.png")
    print("Built 5 layered Sergey portraits (bg, base, face, fx) + flat previews.")


def build_bonus_brick_sprites():
    """
    Generate crisp pixel-art bonus brick sprites at native 24x11 (2x pixel density
    matching Sergey 48x64@2x -> 48x22 on screen):
      - brick-multiball.png   (emerald frame + twin violet d20 icons + '+')
      - brick-wide-paddle.png (cyan-teal frame + mini purple paddle + expand arrows)
    """
    bw, bh = 24, 11

    def make_beveled_base(fill, light, dark, rim):
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Outer dark pixel outline
        d.rectangle([0, 0, bw - 1, bh - 1], fill=OUTLINE)
        # Inner colored rim / highlight frame
        d.rectangle([1, 1, bw - 2, bh - 2], fill=fill)
        # Top & left specular highlight
        d.line([(1, 1), (bw - 2, 1)], fill=light)
        d.line([(1, 1), (1, bh - 2)], fill=light)
        # Bottom & right shadow bevel
        d.line([(1, bh - 2), (bw - 2, bh - 2)], fill=dark)
        d.line([(bw - 2, 2), (bw - 2, bh - 2)], fill=dark)
        # Recessed dark inner emblem bay so icons pop cleanly
        d.rectangle([3, 2, bw - 4, bh - 3], fill=rim)
        return im

    # 1. MULTIBALL BRICK (+d20): rich emerald casing + pair of tiny crystal-violet d20 dice + gold '+'
    mb = make_beveled_base(
        fill=(22, 163, 74, 255),
        light=(134, 239, 172, 255),
        dark=(15, 92, 48, 255),
        rim=(13, 56, 38, 255),
    )
    mpx = mb.load()

    def draw_mini_d20(cx, cy):
        # 5x5 faceted pixel diamond/hex d20
        pts = [
            (cx, cy - 2, (242, 234, 255, 255)),
            (cx - 1, cy - 1, (220, 202, 255, 255)),
            (cx, cy - 1, (255, 224, 102, 255)),
            (cx + 1, cy - 1, (166, 134, 252, 255)),
            (cx - 2, cy, (184, 158, 255, 255)),
            (cx - 1, cy, (142, 112, 236, 255)),
            (cx, cy, (124, 94, 220, 255)),
            (cx + 1, cy, (94, 68, 184, 255)),
            (cx + 2, cy, (76, 52, 156, 255)),
            (cx - 1, cy + 1, (94, 68, 184, 255)),
            (cx, cy + 1, (82, 56, 166, 255)),
            (cx + 1, cy + 1, (64, 42, 132, 255)),
            (cx, cy + 2, (56, 38, 118, 255)),
        ]
        for x, y, col in pts:
            if 0 <= x < bw and 0 <= y < bh:
                mpx[x, y] = col

    # Gold '+' on the left (x=5..7, y=4..6)
    plus_col = (254, 240, 138, 255)
    for x, y in [(6, 4), (6, 5), (6, 6), (5, 5), (7, 5)]:
        mpx[x, y] = plus_col
    # Two mini d20 dice side by side!
    draw_mini_d20(12, 5)
    draw_mini_d20(18, 5)

    mb_out = mb.resize((bw * 2, bh * 2), Image.NEAREST)
    mb_out.save(OUT_DIR / "brick-multiball.png")

    # 2. WIDE PADDLE BRICK (<->): vibrant cyan-teal casing + mini Sergey purple paddle + bright expand arrows
    wp = make_beveled_base(
        fill=(14, 165, 233, 255),
        light=(186, 230, 253, 255),
        dark=(7, 89, 133, 255),
        rim=(14, 46, 78, 255),
    )
    wpx = wp.load()
    # Left expand arrow '<' at x=4..6, y=3..7
    arr_hi = (254, 240, 138, 255)
    arr_mid = (250, 204, 21, 255)
    for x, y in [(4, 5), (5, 4), (5, 5), (5, 6), (6, 3), (6, 7)]:
        wpx[x, y] = arr_hi if y <= 5 else arr_mid
    # Right expand arrow '>' at x=17..19, y=3..7
    for x, y in [(19, 5), (18, 4), (18, 5), (18, 6), (17, 3), (17, 7)]:
        wpx[x, y] = arr_hi if y <= 5 else arr_mid
    # Mini purple Sergey paddle in center (x=8..15, y=4..6)
    for x in range(8, 16):
        wpx[x, 4] = (236, 224, 255, 255)  # highlight
        wpx[x, 5] = (148, 118, 240, 255)  # mid purple
        wpx[x, 6] = (86, 62, 168, 255)    # shadow
    wpx[8, 5] = (184, 158, 255, 255)
    wpx[15, 5] = (184, 158, 255, 255)

    wp_out = wp.resize((bw * 2, bh * 2), Image.NEAREST)
    wp_out.save(OUT_DIR / "brick-wide-paddle.png")

    # Save 3x preview of both bonus bricks
    prev = Image.new("RGBA", (bw * 2 * 3 * 2 + 48, bh * 2 * 3 + 32), (20, 17, 36, 255))
    prev.alpha_composite(mb_out.resize((bw * 6, bh * 6), Image.NEAREST), (16, 16))
    prev.alpha_composite(wp_out.resize((bw * 6, bh * 6), Image.NEAREST), (bw * 6 + 32, 16))
    prev.save(OUT_DIR / "bonus-bricks-preview.png")
    print("Built pixel-art bonus bricks: brick-multiball.png & brick-wide-paddle.png.")


if __name__ == "__main__":
    build_detached_sergey_and_paddle()
    build_d20_ball_sheet()
    build_sergey_portraits()
    build_bonus_brick_sprites()
