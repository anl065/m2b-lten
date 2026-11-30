from PIL import Image, ImageDraw, ImageFont
import os

img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
os.makedirs(img_dir, exist_ok=True)
font_impact = r'C:\Windows\Fonts\impact.ttf'
font_arial_bd = r'C:\Windows\Fonts\arialbd.ttf'

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

def draw_text_with_shadow(draw, pos, text, font, fill, shadow_fill=(0,0,0), offset=(2,2), anchor=None):
    x, y = pos
    draw.text((x + offset[0], y + offset[1]), text, fill=shadow_fill, font=font, anchor=anchor)
    draw.text((x, y), text, fill=fill, font=font, anchor=anchor)

def create_skyscraper(filename, bg_path, title_main, title_sub, server_type, tags, date_str, prize_amount, btn_text, theme_color):
    W, H = 210, 700
    
    if os.path.exists(bg_path):
        bg = Image.open(bg_path).convert('RGBA')
        ratio = max(W / bg.width, H / bg.height)
        new_size = (int(bg.width * ratio), int(bg.height * ratio))
        bg = bg.resize(new_size, Image.Resampling.LANCZOS)
        left = (bg.width - W) // 2
        top = max(0, min(bg.height - H, (bg.height - H) // 3))
        im = bg.crop((left, top, left + W, top + H))
    else:
        im = Image.new('RGBA', (W, H), (15, 12, 18, 255))
        
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay)
    
    for y in range(H):
        alpha = int(45 + 30 * (y / H))
        draw_ov.line([(0, y), (W, y)], fill=(6, 8, 14, alpha))
        
    draw_ov.rectangle([15, 175, W - 15, 290], fill=(8, 10, 16, 125), outline=(217, 119, 6, 90))
    draw_ov.rectangle([20, 310, W - 20, 385], fill=(8, 10, 16, 130), outline=(220, 38, 38, 100))
    draw_ov.rectangle([15, 410, W - 15, 490], fill=(8, 10, 16, 140), outline=(245, 158, 11, 140))
    
    im = Image.alpha_composite(im, overlay).convert('RGB')
    draw = ImageDraw.Draw(im)
    
    border_gold = (245, 158, 11)
    border_inner = (185, 28, 28)
    draw.rectangle([1, 1, W-2, H-2], outline=border_gold, width=2)
    draw.rectangle([4, 4, W-5, H-5], outline=border_inner, width=1)
    
    f_title1 = get_font(font_impact, 30)
    f_title2 = get_font(font_impact, 22)
    f_type = get_font(font_arial_bd, 13)
    f_tag = get_font(font_arial_bd, 11)
    f_date_lbl = get_font(font_arial_bd, 11)
    f_date = get_font(font_impact, 24)
    f_prize_lbl = get_font(font_arial_bd, 11)
    f_prize = get_font(font_impact, 28)
    f_btn = get_font(font_impact, 20)
    
    draw_text_with_shadow(draw, (W//2, 60), title_main, f_title1, (255, 255, 255), shadow_fill=(0,0,0), offset=(2,2), anchor="mm")
    draw_text_with_shadow(draw, (W//2, 95), title_sub, f_title2, theme_color, shadow_fill=(0,0,0), offset=(2,2), anchor="mm")
    
    type_box = [25, 125, W - 25, 158]
    draw.rectangle(type_box, fill=(25, 12, 18), outline=theme_color, width=1)
    draw.text((W//2, 141), server_type, fill=(255, 255, 255), font=f_type, anchor="mm")
    
    y_tag = 195
    for tag in tags:
        draw.text((W//2, y_tag), tag, fill=(241, 245, 249), font=f_tag, anchor="mm")
        y_tag += 23
        
    draw.text((W//2, 330), "BÜYÜK AÇILIŞ:", fill=(203, 213, 225), font=f_date_lbl, anchor="mm")
    draw_text_with_shadow(draw, (W//2, 360), date_str, f_date, (239, 68, 68), shadow_fill=(0,0,0), offset=(2,2), anchor="mm")
    
    draw.text((W//2, 430), "TURNUVA ÖDÜLÜ", fill=(251, 191, 36), font=f_prize_lbl, anchor="mm")
    draw_text_with_shadow(draw, (W//2, 462), prize_amount, f_prize, (253, 224, 71), shadow_fill=(0,0,0), offset=(2,2), anchor="mm")
    
    btn_rect = [18, H - 75, W - 18, H - 22]
    draw.rectangle(btn_rect, fill=(220, 38, 38), outline=border_gold, width=2)
    draw.rectangle([btn_rect[0]+2, btn_rect[1]+2, btn_rect[2]-2, btn_rect[1]+16], fill=(248, 113, 113))
    draw_text_with_shadow(draw, (W//2, H - 48), btn_text, f_btn, (255, 255, 255), shadow_fill=(120, 10, 10), offset=(1,1), anchor="mm")
    
    out_path = os.path.join(img_dir, filename)
    im.save(out_path, quality=95)
    print(f"Generated: {out_path}")

def create_header_banner(filename, bg_path):
    W, H = 1200, 140
    if os.path.exists(bg_path):
        bg = Image.open(bg_path).convert('RGBA')
        ratio = max(W / bg.width, H / bg.height)
        new_size = (int(bg.width * ratio), int(bg.height * ratio))
        bg = bg.resize(new_size, Image.Resampling.LANCZOS)
        left = (bg.width - W) // 2
        top = (bg.height - H) // 2
        im = bg.crop((left, top, left + W, top + H))
    else:
        im = Image.new('RGBA', (W, H), (15, 12, 18, 255))
        
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay)
    for x in range(W):
        ratio = x / W
        alpha = int(180 + 40 * abs(0.5 - ratio))
        draw_ov.line([(x, 0), (x, H)], fill=(6, 8, 14, alpha))
        
    im = Image.alpha_composite(im, overlay).convert('RGB')
    draw = ImageDraw.Draw(im)
    
    border_gold = (245, 158, 11)
    draw.rectangle([1, 1, W-2, H-2], outline=border_gold, width=2)
    draw.rectangle([4, 4, W-5, H-5], outline=(153, 27, 27), width=1)
    
    f_badge = get_font(font_arial_bd, 13)
    f_title = get_font(font_impact, 34)
    f_sub = get_font(font_arial_bd, 15)
    f_btn = get_font(font_impact, 22)
    
    draw_text_with_shadow(draw, (40, 22), "⚔️ ÖNE ÇIKAN VIP SPONSOR SUNUCU ⚔️", f_badge, (251, 191, 36), offset=(1,1))
    draw_text_with_shadow(draw, (40, 48), "EJDER2 GLOBAL  •  1-99 OLDSCHOOL EMEK", f_title, (255, 255, 255), offset=(2,2))
    draw_text_with_shadow(draw, (40, 95), "🏆 500.000 TL Nakit Turnuva Ödüllü  |  Açılış: Bu Cuma 21:00  |  Simyasız & Kuşaksız", f_sub, (253, 224, 71), offset=(1,1))
    
    btn_rect = [W - 270, 38, W - 40, H - 38]
    draw.rectangle(btn_rect, fill=(220, 38, 38), outline=border_gold, width=2)
    draw.rectangle([btn_rect[0]+2, btn_rect[1]+2, btn_rect[2]-2, btn_rect[1]+16], fill=(248, 113, 113))
    draw_text_with_shadow(draw, ((btn_rect[0] + btn_rect[2])//2, (btn_rect[1] + btn_rect[3])//2), "SUNUCUYA GİT ➜", f_btn, (255, 255, 255), offset=(1,1), anchor="mm")
    
    out_path = os.path.join(img_dir, filename)
    im.save(out_path, quality=95)
    print(f"Generated: {out_path}")

if __name__ == '__main__':
    create_skyscraper(
        'left_banner.png', 'knight_fire.jpg',
        'EJDER2', 'GLOBAL', '1-99 OLDSCHOOL',
        ['✦ SİMYASIZ & KUŞAKSIZ', '✦ LEGAL SATIŞ AKTİF', '✦ AI HİLE KORUMASI', '✦ 2008 EMEK RUHU'],
        'BU CUMA 21:00', '500.000 TL', 'HEMEN OYNA ➜', (245, 158, 11)
    )
    create_skyscraper(
        'right_banner.png', 'dark_mage.jpg',
        'ASTRA2', 'PRIME', '1-105 ORTA EMEK',
        ['✦ YENİ NESİL ZİNDAN', '✦ DERECE SİSTEMİ', '✦ OTOMATİK ETKİNLİK', '✦ KUSURSUZ HASAR'],
        'PAZAR 20:00', '350.000 TL', 'KAYDOL & İNDİR ➜', (249, 115, 22)
    )
    create_header_banner('header_banner.png', 'bg_dark_fantasy.jpg')
