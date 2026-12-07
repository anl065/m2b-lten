import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = r'C:\Windows\Fonts'

# Font helper with graceful fallbacks (works on Windows and Linux/Render)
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


def create_studio_background(W=1920, H=1080):
    """Build a luxury dark executive studio background with subtle depth and ambient rim-lighting."""
    # Vertical gradient from deep obsidian to dark slate
    y_grad = np.linspace(0, 1, H)[:, None]
    x_grad = np.linspace(0, 1, W)[None, :]

    # Base RGB (#07090F -> #0D111C)
    r = 7 + 7 * np.sin(y_grad * math.pi)
    g = 9 + 8 * np.sin(y_grad * math.pi)
    b = 15 + 14 * np.sin(y_grad * math.pi)

    # Top-center warm gold ambient spotlight
    dx_top = (x_grad - 0.5) * 1.6
    dy_top = (y_grad - 0.08) * 2.2
    spot_gold = np.exp(-(dx_top**2 + dy_top**2) * 3.2)
    r = r + 38 * spot_gold
    g = g + 24 * spot_gold
    b = b + 6 * spot_gold

    # Subtle bottom-left and bottom-right crimson/amber studio rim glow
    dx_bl = (x_grad - 0.12) * 1.8
    dy_bl = (y_grad - 0.85) * 2.2
    spot_bl = np.exp(-(dx_bl**2 + dy_bl**2) * 4.5)

    dx_br = (x_grad - 0.88) * 1.8
    dy_br = (y_grad - 0.85) * 2.2
    spot_br = np.exp(-(dx_br**2 + dy_br**2) * 4.5)

    r = r + 26 * (spot_bl + spot_br)
    g = g + 7 * (spot_bl + spot_br)
    b = b + 10 * (spot_bl + spot_br)

    rgb = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    bg = Image.fromarray(rgb, mode='RGB').convert('RGBA')

    # Subtle architectural grid pattern overlay
    grid = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    step = 64
    for x in range(0, W, step):
        gd.line([(x, 0), (x, H)], fill=(255, 255, 255, 5), width=1)
    for y in range(0, H, step):
        gd.line([(0, y), (W, y)], fill=(255, 255, 255, 5), width=1)

    return Image.alpha_composite(bg, grid)


def draw_metallic_frame_layer(canvas, box, radius=16, border_w=3):
    """Draw outer drop shadow, metallic gold/amber border, and precision corner brackets around box=(x1,y1,x2,y2)."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1

    # 1. Soft shadow behind frame
    shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([x1 - 4, y1 + 6, x2 + 4, y2 + 12], radius=radius + 4, fill=(0, 0, 0, 175))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    canvas = Image.alpha_composite(canvas, shadow)

    # 2. Outer metallic gold gradient ring
    ring = Image.new('RGBA', (w + border_w * 2, h + border_w * 2), (0, 0, 0, 0))
    rw, rh = ring.size

    # Diagonal gold gradient (#FDE68A -> #D97706 -> #92400E -> #FBBF24)
    gx = np.linspace(0, 1, rw)[None, :]
    gy = np.linspace(0, 1, rh)[:, None]
    diag = (gx * 0.65 + gy * 0.35)
    wave = 0.5 + 0.5 * np.cos(diag * math.pi * 2.0)

    rr = (175 + 75 * wave).astype(np.uint8)
    gg = (110 + 95 * wave).astype(np.uint8)
    bb = (18 + 55 * wave).astype(np.uint8)
    aa = np.full((rh, rw), 255, dtype=np.uint8)
    grad_img = Image.fromarray(np.stack([rr, gg, bb, aa], axis=-1), mode='RGBA')

    # Mask to rounded rectangle ring
    ring_mask = Image.new('L', (rw * 2, rh * 2), 0)
    rmd = ImageDraw.Draw(ring_mask)
    rmd.rounded_rectangle([0, 0, rw * 2 - 1, rh * 2 - 1], radius=(radius + border_w) * 2, fill=255)
    rmd.rounded_rectangle(
        [border_w * 2, border_w * 2, rw * 2 - 1 - border_w * 2, rh * 2 - 1 - border_w * 2],
        radius=radius * 2,
        fill=0
    )
    ring_mask = ring_mask.resize((rw, rh), Image.Resampling.LANCZOS)
    grad_img.putalpha(ring_mask)

    canvas.paste(grad_img, (x1 - border_w, y1 - border_w), grad_img)

    # 3. Precision corner accent ticks (subtle luxury broadcast detail)
    draw = ImageDraw.Draw(canvas)
    arm = 22
    off = border_w + 4
    tick_col = (253, 224, 71, 220)
    # Top-left
    draw.line([(x1 - off, y1 - off + arm), (x1 - off, y1 - off), (x1 - off + arm, y1 - off)], fill=tick_col, width=2)
    # Top-right
    draw.line([(x2 + off - arm, y1 - off), (x2 + off, y1 - off), (x2 + off, y1 - off + arm)], fill=tick_col, width=2)
    # Bottom-left
    draw.line([(x1 - off, y2 + off - arm), (x1 - off, y2 + off), (x1 - off + arm, y2 + off)], fill=tick_col, width=2)
    # Bottom-right
    draw.line([(x2 + off - arm, y2 + off), (x2 + off, y2 + off), (x2 + off, y2 + off - arm)], fill=tick_col, width=2)

    return canvas


def draw_header_and_decor(canvas, brand_left="M2", brand_right="MANŞET", subtitle="ÖZEL RÖPORTAJ  •  SEKTÖR ANALİZİ", site_domain="M2MANŞET.NET"):
    W, H = canvas.size
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Top header glass bar (y: 0..118)
    od.rectangle([0, 0, W, 118], fill=(9, 12, 20, 225))
    # Subtle highlight at very top
    od.line([(0, 0), (W, 0)], fill=(255, 255, 255, 22), width=2)

    # Bottom hairline gradient of header (gold center fading out)
    for x in range(W):
        dist = abs(x - W / 2) / (W / 2)
        alpha = int(210 * max(0.08, 1.0 - dist**1.5))
        od.line([(x, 117), (x, 119)], fill=(245, 158, 11, alpha))

    # Left Header Pill: ● ÖZEL YAYIN
    pill_l = [160, 38, 370, 78]
    od.rounded_rectangle(pill_l, radius=20, fill=(22, 16, 24, 220), outline=(220, 38, 38, 170), width=1)
    od.ellipse([180, 52, 192, 64], fill=(239, 68, 68, 255))

    # Right Header Pill: M2MANŞET.NET
    pill_r = [W - 380, 38, W - 160, 78]
    od.rounded_rectangle(pill_r, radius=20, fill=(16, 20, 32, 220), outline=(217, 119, 6, 150), width=1)

    # Side Decorative Business Studio Cards flanking the bottom camera
    left_card = [166, 610, 530, 1024]
    right_card = [1390, 610, 1754, 1024]

    for card in (left_card, right_card):
        od.rounded_rectangle(card, radius=14, fill=(12, 16, 26, 175), outline=(255, 255, 255, 18), width=1)
        # Subtle gold top accent line inside card
        od.line([(card[0] + 24, card[1] + 1), (card[2] - 24, card[1] + 1)], fill=(245, 158, 11, 160), width=2)

    # Audio equalizer bars inside right studio card
    eq_x0 = 1452
    eq_y_mid = 855
    heights = [18, 34, 52, 28, 64, 42, 74, 38, 56, 24, 46, 20]
    for idx, bh in enumerate(heights):
        bx = eq_x0 + idx * 21
        col = (245, 158, 11, 180) if idx % 2 == 0 else (220, 38, 38, 170)
        od.rounded_rectangle([bx, eq_y_mid - bh // 2, bx + 10, eq_y_mid + bh // 2], radius=4, fill=col)

    # Diamond emblem behind brand center
    cx = W // 2
    canvas = Image.alpha_composite(canvas, overlay)
    draw = ImageDraw.Draw(canvas)

    # Fonts
    f_brand = load_font(['segoeuib.ttf', 'bahnschrift.ttf', 'arialbd.ttf'], 52)
    f_sub = load_font(['seguisb.ttf', 'bahnschrift.ttf', 'arialbd.ttf'], 14)
    f_pill = load_font(['seguisb.ttf', 'bahnschrift.ttf', 'arialbd.ttf'], 15)
    f_card_title = load_font(['segoeuib.ttf', 'bahnschrift.ttf', 'arialbd.ttf'], 22)
    f_card_sub = load_font(['segoeui.ttf', 'arial.ttf'], 15)
    f_footer = load_font(['seguisb.ttf', 'segoeui.ttf', 'arial.ttf'], 13)

    # Brand text centered in header (with subtle gold shield crest on left)
    w_left = draw.textlength(brand_left, font=f_brand)
    w_right = draw.textlength(brand_right, font=f_brand)
    crest_gap = 38
    total_w = crest_gap + w_left + w_right
    start_x = cx - total_w / 2
    brand_y = 18

    # Mini luxury geometric crest next to M2MANŞET
    cr_x = int(start_x + 12)
    cr_y = 48
    draw.polygon([(cr_x, cr_y - 16), (cr_x + 15, cr_y), (cr_x, cr_y + 16), (cr_x - 15, cr_y)], fill=(217, 119, 6, 230), outline=(253, 224, 71, 255))
    draw.polygon([(cr_x, cr_y - 8), (cr_x + 7, cr_y), (cr_x, cr_y + 8), (cr_x - 7, cr_y)], fill=(15, 18, 28, 240))

    text_x = start_x + crest_gap
    # Shadow
    draw.text((text_x + 2, brand_y + 2), brand_left, font=f_brand, fill=(0, 0, 0, 210))
    draw.text((text_x + w_left + 2, brand_y + 2), brand_right, font=f_brand, fill=(0, 0, 0, 210))
    # Foreground: Platinum White + Metallic Gold
    draw.text((text_x, brand_y), brand_left, font=f_brand, fill=(248, 250, 252, 255))
    draw.text((text_x + w_left, brand_y), brand_right, font=f_brand, fill=(251, 191, 36, 255))

    # Header subtitle centered under brand
    draw.text((cx, 92), subtitle, font=f_sub, fill=(148, 163, 184, 240), anchor="mm")

    # Left & Right Header Pills Text
    draw.text((274, 58), "ÖZEL YAYIN", font=f_pill, fill=(248, 250, 252, 240), anchor="mm")
    draw.text((W - 270, 58), site_domain, font=f_pill, fill=(251, 191, 36, 240), anchor="mm")

    # Left Studio Card Content
    lx_mid = (left_card[0] + left_card[2]) // 2
    # Small diamond crest
    draw.polygon([(lx_mid, 680), (lx_mid + 18, 698), (lx_mid, 716), (lx_mid - 18, 698)], outline=(251, 191, 36, 230), fill=(30, 20, 18, 220))
    draw.text((lx_mid, 745), "M2MANŞET", font=f_card_title, fill=(248, 250, 252, 245), anchor="mm")
    draw.text((lx_mid, 773), "YAYIN MASASI", font=f_sub, fill=(251, 191, 36, 230), anchor="mm")
    draw.line([(lx_mid - 65, 798), (lx_mid + 65, 798)], fill=(255, 255, 255, 35), width=1)
    draw.text((lx_mid, 832), "Kurucu & Geliştirici", font=f_card_sub, fill=(203, 213, 225, 220), anchor="mm")
    draw.text((lx_mid, 858), "Röportajları", font=f_card_sub, fill=(203, 213, 225, 220), anchor="mm")
    draw.text((lx_mid, 902), "Sektör & Sunucu", font=f_card_sub, fill=(148, 163, 184, 200), anchor="mm")
    draw.text((lx_mid, 926), "Analizleri", font=f_card_sub, fill=(148, 163, 184, 200), anchor="mm")
    draw.text((lx_mid, 978), "HD STÜDYO KAYDI", font=f_sub, fill=(239, 68, 68, 220), anchor="mm")

    # Right Studio Card Content
    rx_mid = (right_card[0] + right_card[2]) // 2
    draw.text((rx_mid, 695), "CANLI SES & GÖRÜNTÜ", font=f_sub, fill=(251, 191, 36, 230), anchor="mm")
    draw.text((rx_mid, 730), "RESMİ MEDYA", font=f_card_title, fill=(248, 250, 252, 245), anchor="mm")
    draw.text((rx_mid, 758), "PORTALI", font=f_card_title, fill=(248, 250, 252, 245), anchor="mm")
    draw.line([(rx_mid - 65, 788), (rx_mid + 65, 788)], fill=(255, 255, 255, 35), width=1)
    draw.text((rx_mid, 935), site_domain, font=f_pill, fill=(251, 191, 36, 240), anchor="mm")
    draw.text((rx_mid, 965), "Tarafsız Metin2 Haberleri", font=f_card_sub, fill=(148, 163, 184, 210), anchor="mm")

    # Footer micro bar
    draw.text((cx, 1060), f"{site_domain}  •  METİN2 SEKTÖRÜ ÖZEL RÖPORTAJ & YAYIN PORTALI", font=f_footer, fill=(100, 116, 139, 220), anchor="mm")

    return canvas


def extract_3cam_panels(source_img):
    """Auto-detect or crop the 3 camera windows cleanly from a standard 2-over-1 interview screenshot."""
    im = source_img.convert('RGB')
    w, h = im.size
    arr = np.array(im)

    # Check if this matches the 2-over-1 broadcast layout (black bottom-left / bottom-right corners)
    # Find vertical split between top and bottom rows
    mid_y_search = arr[int(h * 0.42):int(h * 0.58), int(w * 0.25), :].mean(axis=1)
    split_y = int(h * 0.42) + int(np.argmin(mid_y_search))

    # Top row bounds
    top_slice = arr[:split_y, :, :].mean(axis=2)
    # Find top y edge
    top_y_prof = top_slice[:, int(w * 0.25)]
    y_top = next((i for i, v in enumerate(top_y_prof) if v > 15), 4)
    # Find top-bottom y edge
    y_top_end = split_y - 2
    for i in range(split_y - 1, max(0, split_y - 20), -1):
        if top_slice[i, int(w * 0.25)] > 15:
            y_top_end = i
            break

    # Find horizontal gap in top row around center
    mid_x_prof = top_slice[int((y_top + y_top_end) / 2), int(w * 0.45):int(w * 0.55)]
    split_x = int(w * 0.45) + int(np.argmin(mid_x_prof))

    x_tl_start = next((i for i in range(0, 30) if top_slice[int((y_top + y_top_end) / 2), i] > 15), 4)
    x_tl_end = split_x - 3
    x_tr_start = split_x + 3
    x_tr_end = w - next((i for i in range(0, 30) if top_slice[int((y_top + y_top_end) / 2), w - 1 - i] > 15), 4)

    # Bottom row panel bounds (avoid bottom-right editor preview by checking x up to 0.82*w)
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

    # Slight inner safety trim (3px) to eliminate edge compression artifacts
    pad = 3
    cam1 = im.crop((x_tl_start + pad, y_top + pad, x_tl_end - pad, y_top_end - pad))
    cam2 = im.crop((x_tr_start + pad, y_top + pad, x_tr_end - pad, y_top_end - pad))
    cam3 = im.crop((x_b_start + pad, y_b_start + pad, x_b_end - pad, y_b_end - pad))

    return cam1, cam2, cam3


def fit_and_enhance_cam(cam_img, target_size, radius=16):
    """Resize camera image cleanly to target_size (cover crop), enhance crispness, and apply rounded alpha mask."""
    tw, th = target_size
    cw, ch = cam_img.size
    ratio = max(tw / cw, th / ch)
    nw, nh = int(round(cw * ratio)), int(round(ch * ratio))
    resized = cam_img.resize((nw, nh), Image.Resampling.LANCZOS)

    left = (nw - tw) // 2
    top = (nh - th) // 2
    cropped = resized.crop((left, top, left + tw, top + th))

    # Crisp studio enhancement
    cropped = ImageEnhance.Sharpness(cropped).enhance(1.22)
    cropped = ImageEnhance.Contrast(cropped).enhance(1.05)
    cropped = ImageEnhance.Color(cropped).enhance(1.04)

    rgba = cropped.convert('RGBA')
    rgba.putalpha(rounded_mask((tw, th), radius))
    return rgba


# Geometry constants for 1920x1080 2-over-1 Executive Layout
W, H = 1920, 1080
CAM_W, CAM_H = 772, 434
GAP_X = 44
GAP_Y = 30
LEFT_X = (W - (CAM_W * 2 + GAP_X)) // 2  # 166
RIGHT_X = LEFT_X + CAM_W + GAP_X         # 982
TOP_Y = 136
BOT_X = (W - CAM_W) // 2                 # 574
BOT_Y = TOP_Y + CAM_H + GAP_Y            # 600

BOX_CAM1 = (LEFT_X, TOP_Y, LEFT_X + CAM_W, TOP_Y + CAM_H)
BOX_CAM2 = (RIGHT_X, TOP_Y, RIGHT_X + CAM_W, TOP_Y + CAM_H)
BOX_CAM3 = (BOT_X, BOT_Y, BOT_X + CAM_W, BOT_Y + CAM_H)


def build_framed_interview(source_path, output_path, subtitle="ÖZEL RÖPORTAJ  •  SEKTÖR ANALİZİ", site_domain="M2MANŞET.NET"):
    src = Image.open(source_path)
    cam1_raw, cam2_raw, cam3_raw = extract_3cam_panels(src)

    canvas = create_studio_background(W, H)
    canvas = draw_header_and_decor(canvas, subtitle=subtitle, site_domain=site_domain)

    for box, cam_raw in [(BOX_CAM1, cam1_raw), (BOX_CAM2, cam2_raw), (BOX_CAM3, cam3_raw)]:
        canvas = draw_metallic_frame_layer(canvas, box, radius=16, border_w=3)
        cam_ready = fit_and_enhance_cam(cam_raw, (CAM_W, CAM_H), radius=16)
        canvas.paste(cam_ready, (box[0], box[1]), cam_ready)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert('RGB').save(output_path, quality=96)
    return output_path


def build_transparent_obs_overlay(output_path, subtitle="ÖZEL RÖPORTAJ  •  SEKTÖR ANALİZİ", site_domain="M2MANŞET.NET"):
    """Build a 1920x1080 transparent PNG overlay for OBS Studio / Premiere Pro with 3 camera cutouts."""
    canvas = create_studio_background(W, H)
    canvas = draw_header_and_decor(canvas, subtitle=subtitle, site_domain=site_domain)

    for box in (BOX_CAM1, BOX_CAM2, BOX_CAM3):
        canvas = draw_metallic_frame_layer(canvas, box, radius=16, border_w=3)

    # Punch out transparent rounded rectangles inside each camera frame
    alpha = canvas.split()[3]
    alpha_np = np.array(alpha)

    cut_mask_total = Image.new('L', (W, H), 0)
    cam_hole = rounded_mask((CAM_W, CAM_H), 16)
    for box in (BOX_CAM1, BOX_CAM2, BOX_CAM3):
        cut_mask_total.paste(cam_hole, (box[0], box[1]))

    hole_np = np.array(cut_mask_total)
    # Subtract hole alpha from canvas alpha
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
