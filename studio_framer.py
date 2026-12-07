import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = r'C:\Windows\Fonts'


def load_font(preferred_names, size):
    for name in preferred_names:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
        local_path = os.path.join(BASE_DIR, 'static', 'fonts', name)
        if os.path.exists(local_path):
            try:
                return ImageFont.truetype(local_path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def rounded_mask(size, radius):
    """Create a smooth 4x supersampled rounded rectangle alpha mask."""
    w, h = size
    scale = 4
    mask = Image.new('L', (w * scale, h * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, w * scale - 1, h * scale - 1], radius=radius * scale, fill=255)
    return mask.resize((w, h), Image.Resampling.LANCZOS)


def create_luxury_studio_bg(W=1920, H=1080):
    """Create a rich, clean obsidian-charcoal broadcast backdrop with subtle volumetric lighting."""
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]

    # Deep studio charcoal vignette (#050609 edges -> #111520 soft center)
    dx = (x - 0.5) * 1.45
    dy = (y - 0.45) * 1.45
    radial = np.exp(-(dx**2 + dy**2) * 1.9)

    r = 6 + 15 * radial
    g = 8 + 18 * radial
    b = 12 + 27 * radial

    # Warm subtle champagne-gold halo behind top masthead
    dx_h = (x - 0.5) * 2.2
    dy_h = (y - 0.05) * 5.0
    halo_top = np.exp(-(dx_h**2 + dy_h**2) * 2.4)
    r = r + 32 * halo_top
    g = g + 22 * halo_top
    b = b + 8 * halo_top

    # Subtle warm studio floor bounce behind bottom center frame
    dx_b = (x - 0.5) * 1.8
    dy_b = (y - 0.78) * 2.6
    halo_bot = np.exp(-(dx_b**2 + dy_b**2) * 3.0)
    r = r + 18 * halo_bot
    g = g + 12 * halo_bot
    b = b + 5 * halo_bot

    # Add ultra-fine micro-film-grain (amplitude ~1.5) to prevent gradient banding
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1.3, (H, W, 1))

    rgb = np.stack([r, g, b], axis=-1) + noise
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    bg = Image.fromarray(rgb, mode='RGB').convert('RGBA')

    # Subtle diagonal studio light beams (barely visible, ultra-clean architectural depth)
    beams = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    bd.polygon([(220, 0), (420, 0), (780, H), (520, H)], fill=(255, 255, 255, 4))
    bd.polygon([(1500, 0), (1700, 0), (1400, H), (1140, H)], fill=(255, 255, 255, 4))
    beams = beams.filter(ImageFilter.GaussianBlur(35))

    return Image.alpha_composite(bg, beams)


def draw_luxury_bezel(canvas, box, radius=18):
    """
    Draw a multi-layered executive monitor frame around box=(x1, y1, x2, y2):
    - Deep floating drop shadow
    - Subtle warm gold ambient rim glow
    - 8px dark brushed-titanium outer chassis
    - 2px metallic champagne-gold gradient edge with top specular highlight
    - 2px recessed matte-black inner groove
    """
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1

    # 1. Floating soft drop shadow + faint gold rim aura
    shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([x1 - 12, y1 + 4, x2 + 12, y2 + 24], radius=radius + 14, fill=(0, 0, 0, 200))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas = Image.alpha_composite(canvas, shadow)

    aura = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    ad.rounded_rectangle([x1 - 8, y1 - 8, x2 + 8, y2 + 8], radius=radius + 10, outline=(217, 119, 6, 42), width=6)
    aura = aura.filter(ImageFilter.GaussianBlur(10))
    canvas = Image.alpha_composite(canvas, aura)

    # 2. Outer dark anodized chassis (extends 8px outside box)
    pad_outer = 8
    ch_w, ch_h = w + pad_outer * 2, h + pad_outer * 2
    chassis = Image.new('RGBA', (ch_w, ch_h), (0, 0, 0, 0))

    # Subtle vertical sheen on dark titanium bezel (#1E2330 -> #0E1118)
    cy = np.linspace(0, 1, ch_h)[:, None]
    cx = np.linspace(0, 1, ch_w)[None, :]
    sheen = 0.6 * (1.0 - cy) + 0.4 * (1.0 - cx)
    cr = (14 + 20 * sheen).astype(np.uint8)
    cg = (17 + 23 * sheen).astype(np.uint8)
    cb = (25 + 30 * sheen).astype(np.uint8)
    ca = np.full((ch_h, ch_w), 255, dtype=np.uint8)
    chassis_img = Image.fromarray(np.stack([cr, cg, cb, ca], axis=-1), mode='RGBA')

    # Mask chassis to rounded ring (outer radius + pad_outer, inner hole at pad_outer)
    scale = 2
    c_mask = Image.new('L', (ch_w * scale, ch_h * scale), 0)
    cmd = ImageDraw.Draw(c_mask)
    cmd.rounded_rectangle([0, 0, ch_w * scale - 1, ch_h * scale - 1], radius=(radius + pad_outer) * scale, fill=255)
    cmd.rounded_rectangle(
        [pad_outer * scale, pad_outer * scale, ch_w * scale - 1 - pad_outer * scale, ch_h * scale - 1 - pad_outer * scale],
        radius=radius * scale,
        fill=0
    )
    chassis_img.putalpha(c_mask.resize((ch_w, ch_h), Image.Resampling.LANCZOS))
    canvas.paste(chassis_img, (x1 - pad_outer, y1 - pad_outer), chassis_img)

    # 3. Champagne-gold metallic trim line on the outer & inner edge of chassis
    # Outer thin gold specular line (2px)
    gold_ring = Image.new('RGBA', (ch_w, ch_h), (0, 0, 0, 0))
    gx = np.linspace(0, 1, ch_w)[None, :]
    gy = np.linspace(0, 1, ch_h)[:, None]
    # Specular metallic reflections across diagonal
    diag = gx * 0.6 + gy * 0.4
    spec = 0.5 + 0.5 * np.cos(diag * math.pi * 2.5 - 0.5)
    gr = (165 + 88 * spec).astype(np.uint8)
    gg = (118 + 98 * spec).astype(np.uint8)
    gb = (32 + 78 * spec).astype(np.uint8)
    ga = np.full((ch_h, ch_w), 255, dtype=np.uint8)
    gold_img = Image.fromarray(np.stack([gr, gg, gb, ga], axis=-1), mode='RGBA')

    # Outer 2px gold border + inner 2px gold hairline
    g_mask = Image.new('L', (ch_w * scale, ch_h * scale), 0)
    gmd = ImageDraw.Draw(g_mask)
    # Outer edge 2px
    gmd.rounded_rectangle([0, 0, ch_w * scale - 1, ch_h * scale - 1], radius=(radius + pad_outer) * scale, fill=255)
    gmd.rounded_rectangle([4, 4, ch_w * scale - 5, ch_h * scale - 5], radius=(radius + pad_outer - 2) * scale, fill=0)
    # Inner edge 2px right next to video
    in_off = (pad_outer - 3) * scale
    gmd.rounded_rectangle([in_off, in_off, ch_w * scale - 1 - in_off, ch_h * scale - 1 - in_off], radius=(radius + 3) * scale, fill=255)
    in_off2 = (pad_outer - 1) * scale
    gmd.rounded_rectangle([in_off2, in_off2, ch_w * scale - 1 - in_off2, ch_h * scale - 1 - in_off2], radius=(radius + 1) * scale, fill=0)

    gold_img.putalpha(g_mask.resize((ch_w, ch_h), Image.Resampling.LANCZOS))
    canvas.paste(gold_img, (x1 - pad_outer, y1 - pad_outer), gold_img)

    # 4. Crisp 1px top specular glass shine along top edge
    shine = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    shd = ImageDraw.Draw(shine)
    shd.line([(x1 + radius, y1 - pad_outer + 1), (x2 - radius, y1 - pad_outer + 1)], fill=(255, 250, 220, 140), width=1)
    canvas = Image.alpha_composite(canvas, shine)

    return canvas


def draw_executive_header(canvas, brand_left="M2", brand_right="MANŞET", subtitle="Ö Z E L   R Ö P O R T A J"):
    """Draw a clean, balanced, luxury broadcast masthead with ONLY M2MANŞET (no .net, no clutter)."""
    W, H = canvas.size
    cx = W // 2

    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Soft dark top header scrim (fades seamlessly downwards)
    for y in range(135):
        alpha = int(165 * (1.0 - (y / 135.0) ** 1.8))
        od.line([(0, y), (W, y)], fill=(5, 7, 12, alpha))

    # Symmetrical tapering gold hairline wings flanking the centered title
    # Left wing: x=166 -> x=cx-245; Right wing: x=cx+245 -> x=1754
    wing_y = 50
    for x in range(166, cx - 235):
        t = (x - 166) / max(1, (cx - 235 - 166))
        a = int(175 * (t ** 1.6))
        od.line([(x, wing_y), (x, wing_y + 1)], fill=(234, 179, 8, a))

    for x in range(cx + 235, W - 166):
        t = 1.0 - (x - (cx + 235)) / max(1, (W - 166 - (cx + 235)))
        a = int(175 * (t ** 1.6))
        od.line([(x, wing_y), (x, wing_y + 1)], fill=(234, 179, 8, a))

    # Subtle diamond endpoints next to the center title
    for dx_pos in (cx - 230, cx + 230):
        od.polygon(
            [(dx_pos, wing_y - 4), (dx_pos + 4, wing_y), (dx_pos, wing_y + 4), (dx_pos - 4, wing_y)],
            fill=(253, 224, 71, 210)
        )

    canvas = Image.alpha_composite(canvas, overlay)
    draw = ImageDraw.Draw(canvas)

    # Typography
    f_brand = load_font(['segoeuib.ttf', 'bahnschrift.ttf', 'arialbd.ttf'], 54)
    f_sub = load_font(['seguisb.ttf', 'segoeui.ttf', 'arialbd.ttf'], 14)

    w_left = draw.textlength(brand_left, font=f_brand)
    w_right = draw.textlength(brand_right, font=f_brand)
    total_w = w_left + w_right
    text_x = cx - total_w / 2
    brand_y = 14

    # Soft shadow behind title
    draw.text((text_x + 2, brand_y + 3), brand_left, font=f_brand, fill=(0, 0, 0, 215))
    draw.text((text_x + w_left + 2, brand_y + 3), brand_right, font=f_brand, fill=(0, 0, 0, 215))

    # Crisp Platinum White "M2"
    draw.text((text_x, brand_y), brand_left, font=f_brand, fill=(248, 250, 252, 255))

    # Metallic Champagne-Gold Gradient for "MANŞET"
    tw_int = int(math.ceil(w_right)) + 10
    th_int = 75
    txt_mask = Image.new('L', (tw_int, th_int), 0)
    tmd = ImageDraw.Draw(txt_mask)
    tmd.text((0, 0), brand_right, font=f_brand, fill=255)

    gy = np.linspace(0, 1, th_int)[:, None]
    gx = np.linspace(0, 1, tw_int)[None, :]
    shine = 0.7 * (1.0 - gy) + 0.3 * np.sin(gx * math.pi)
    mr = np.clip(215 + 40 * shine, 0, 255).astype(np.uint8)
    mg = np.clip(145 + 75 * shine, 0, 255).astype(np.uint8)
    mb = np.clip(25 + 65 * shine, 0, 255).astype(np.uint8)
    gold_txt = Image.fromarray(np.stack([mr, mg, mb, np.full((th_int, tw_int), 255, dtype=np.uint8)], axis=-1), mode='RGBA')
    gold_txt.putalpha(txt_mask)
    canvas.paste(gold_txt, (int(text_x + w_left), brand_y), gold_txt)

    # Clean wide-tracked subtitle
    if subtitle:
        draw.text((cx, 94), subtitle, font=f_sub, fill=(180, 192, 210, 230), anchor="mm")

    return canvas


def extract_3cam_panels(source_img):
    """Auto-detect and cleanly crop the 3 camera windows from a 2-over-1 interview screenshot."""
    im = source_img.convert('RGB')
    w, h = im.size
    arr = np.array(im)

    mid_y_search = arr[int(h * 0.42):int(h * 0.58), int(w * 0.25), :].mean(axis=1)
    split_y = int(h * 0.42) + int(np.argmin(mid_y_search))

    top_slice = arr[:split_y, :, :].mean(axis=2)
    top_y_prof = top_slice[:, int(w * 0.25)]
    y_top = next((i for i, v in enumerate(top_y_prof) if v > 15), 4)

    y_top_end = split_y - 2
    for i in range(split_y - 1, max(0, split_y - 20), -1):
        if top_slice[i, int(w * 0.25)] > 15:
            y_top_end = i
            break

    mid_x_prof = top_slice[int((y_top + y_top_end) / 2), int(w * 0.45):int(w * 0.55)]
    split_x = int(w * 0.45) + int(np.argmin(mid_x_prof))

    x_tl_start = next((i for i in range(0, 30) if top_slice[int((y_top + y_top_end) / 2), i] > 15), 4)
    x_tl_end = split_x - 3
    x_tr_start = split_x + 3
    x_tr_end = w - next((i for i in range(0, 30) if top_slice[int((y_top + y_top_end) / 2), w - 1 - i] > 15), 4)

    bot_slice = arr[split_y + 2:, :int(w * 0.82), :].mean(axis=2)
    bot_mid_y = bot_slice.shape[0] // 2
    bot_x_nz = np.where(bot_slice[bot_mid_y, :] > 12)[0]
    if len(bot_x_nz) > 50:
        x_b_start = int(bot_x_nz[0]) + 2
        x_b_end = int(bot_x_nz[-1]) - 2
    else:
        x_b_start = int(w * 0.25)
        x_b_end = int(w * 0.75)

    bot_center_x = (x_b_start + x_b_end) // 2
    bot_y_nz = np.where(bot_slice[:, bot_center_x] > 12)[0]
    if len(bot_y_nz) > 50:
        y_b_start = split_y + 2 + int(bot_y_nz[0]) + 2
        y_b_end = split_y + 2 + int(bot_y_nz[-1]) - 2
    else:
        y_b_start = split_y + 4
        y_b_end = h - 4

    pad = 4
    cam1 = im.crop((x_tl_start + pad, y_top + pad, x_tl_end - pad, y_top_end - pad))
    cam2 = im.crop((x_tr_start + pad, y_top + pad, x_tr_end - pad, y_top_end - pad))
    cam3 = im.crop((x_b_start + pad, y_b_start + pad, x_b_end - pad, y_b_end - pad))

    return cam1, cam2, cam3


def fit_and_grade_cam(cam_img, target_size, radius=18):
    """Resize camera feed smoothly, enhance clarity, add subtle edge vignette, and round corners."""
    tw, th = target_size
    cw, ch = cam_img.size
    ratio = max(tw / cw, th / ch)
    nw, nh = int(round(cw * ratio)), int(round(ch * ratio))
    resized = cam_img.resize((nw, nh), Image.Resampling.LANCZOS)

    left = (nw - tw) // 2
    top = (nh - th) // 2
    cropped = resized.crop((left, top, left + tw, top + th))

    # Crisp studio sharpness & color balance
    cropped = ImageEnhance.Sharpness(cropped).enhance(1.25)
    cropped = ImageEnhance.Contrast(cropped).enhance(1.06)
    cropped = ImageEnhance.Color(cropped).enhance(1.05)

    # Subtle 10% cinematic vignette inside the monitor edges
    vx = np.linspace(-1, 1, tw)[None, :]
    vy = np.linspace(-1, 1, th)[:, None]
    vig = 1.0 - 0.12 * np.clip((vx**2 + vy**2) - 0.55, 0, 1.5)
    arr = np.array(cropped, dtype=np.float32) * vig[..., None]
    graded = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGB').convert('RGBA')

    graded.putalpha(rounded_mask((tw, th), radius))
    return graded


# Balanced Executive 1920x1080 Geometry (leaves M2MANSET dragon crest, side M2 banners, center M2 pillar & floor completely unclipped!)
W, H = 1920, 1080
CAM_W, CAM_H = 668, 376
GAP_X = 144
GAP_Y = 24
LEFT_X = (W - (CAM_W * 2 + GAP_X)) // 2  # 220
RIGHT_X = LEFT_X + CAM_W + GAP_X         # 1032
TOP_Y = 258
BOT_X = (W - CAM_W) // 2                 # 626
BOT_Y = TOP_Y + CAM_H + GAP_Y            # 658

BOX_CAM1 = (LEFT_X, TOP_Y, LEFT_X + CAM_W, TOP_Y + CAM_H)
BOX_CAM2 = (RIGHT_X, TOP_Y, RIGHT_X + CAM_W, TOP_Y + CAM_H)
BOX_CAM3 = (BOT_X, BOT_Y, BOT_X + CAM_W, BOT_Y + CAM_H)

EPIC_BG_PATH = os.path.join(BASE_DIR, 'static', 'images', 'epic_studio_bg_1920x1080.png')


def load_epic_background():
    if os.path.exists(EPIC_BG_PATH):
        return Image.open(EPIC_BG_PATH).convert('RGBA').resize((W, H), Image.Resampling.LANCZOS)
    canvas = create_luxury_studio_bg(W, H)
    return draw_executive_header(canvas)


def build_framed_interview(source_path, output_path, subtitle=None, site_domain=None):
    src = Image.open(source_path)
    cam1_raw, cam2_raw, cam3_raw = extract_3cam_panels(src)

    canvas = load_epic_background()
    if subtitle and subtitle.strip() and subtitle.strip() != "Ö Z E L   R Ö P O R T A J":
        draw = ImageDraw.Draw(canvas)
        f_sub = load_font(['seguisb.ttf', 'segoeui.ttf', 'arialbd.ttf'], 15)
        draw.text((W // 2, 224), subtitle.strip(), font=f_sub, fill=(253, 224, 71, 235), anchor="mm")

    for box, cam_raw in [(BOX_CAM1, cam1_raw), (BOX_CAM2, cam2_raw), (BOX_CAM3, cam3_raw)]:
        canvas = draw_luxury_bezel(canvas, box, radius=16)
        cam_ready = fit_and_grade_cam(cam_raw, (CAM_W, CAM_H), radius=16)
        canvas.paste(cam_ready, (box[0], box[1]), cam_ready)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert('RGB').save(output_path, quality=96)
    return output_path


def build_transparent_obs_overlay(output_path, subtitle=None, site_domain=None):
    """Build a 1920x1080 transparent PNG overlay for OBS Studio / Premiere Pro with 3 camera cutouts."""
    canvas = load_epic_background()

    for box in (BOX_CAM1, BOX_CAM2, BOX_CAM3):
        canvas = draw_luxury_bezel(canvas, box, radius=16)

    alpha = canvas.split()[3]
    alpha_np = np.array(alpha)

    cut_mask_total = Image.new('L', (W, H), 0)
    cam_hole = rounded_mask((CAM_W, CAM_H), 16)
    for box in (BOX_CAM1, BOX_CAM2, BOX_CAM3):
        cut_mask_total.paste(cam_hole, (box[0], box[1]))

    hole_np = np.array(cut_mask_total)
    new_alpha = np.clip(alpha_np.astype(np.int16) - hole_np.astype(np.int16), 0, 255).astype(np.uint8)
    canvas.putalpha(Image.fromarray(new_alpha, mode='L'))

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path, format='PNG')
    return output_path


if __name__ == '__main__':
    src_img = r'C:\Users\pc\.gemini\antigravity\brain\10ead6bf-4c9b-496d-9cd4-c21adcae6e5d\.user_uploaded\media_1796659968975_8e24798b.jpg'
    out_framed = os.path.join(BASE_DIR, 'static', 'images', 'roportaj_manset_framed.png')
    out_obs = os.path.join(BASE_DIR, 'static', 'images', 'm2manset_obs_overlay_1920x1080.png')

    build_framed_interview(src_img, out_framed)
    build_transparent_obs_overlay(out_obs)
    print("Generated:", out_framed)
    print("Generated OBS overlay:", out_obs)
