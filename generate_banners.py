from PIL import Image, ImageDraw, ImageFont
import os

img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
os.makedirs(img_dir, exist_ok=True)

def draw_banner(filename, width, height, title, subtitle, date_text, prize_text, bg_gradient_colors):
    im = Image.new('RGB', (width, height), bg_gradient_colors[0])
    draw = ImageDraw.Draw(im)
    
    # Draw vertical gradient
    for y in range(height):
        ratio = y / height
        r = int(bg_gradient_colors[0][0] * (1 - ratio) + bg_gradient_colors[1][0] * ratio)
        g = int(bg_gradient_colors[0][1] * (1 - ratio) + bg_gradient_colors[1][1] * ratio)
        b = int(bg_gradient_colors[0][2] * (1 - ratio) + bg_gradient_colors[1][2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
        
    # Draw border
    border_color = (217, 119, 6) # Amber gold
    draw.rectangle([2, 2, width-3, height-3], outline=border_color, width=2)
    draw.rectangle([6, 6, width-7, height-7], outline=(80, 20, 20), width=1)
    
    font = ImageFont.load_default()
    
    if width < 250: # Skyscraper
        draw.text((width//2, 40), "[ REKLAM ]", fill=(245, 158, 11), font=font, anchor="mm")
        draw.text((width//2, 90), title, fill=(255, 255, 255), font=font, anchor="mm")
        draw.text((width//2, 130), subtitle, fill=(234, 179, 8), font=font, anchor="mm")
        draw.text((width//2, 210), "ACILIS:", fill=(156, 163, 175), font=font, anchor="mm")
        draw.text((width//2, 240), date_text, fill=(239, 68, 68), font=font, anchor="mm")
        draw.text((width//2, 330), "ODUL HAVUZU", fill=(245, 158, 11), font=font, anchor="mm")
        draw.text((width//2, 360), prize_text, fill=(250, 204, 21), font=font, anchor="mm")
        
        # CTA Button
        draw.rectangle([20, height - 90, width - 20, height - 40], fill=(220, 38, 38), outline=(252, 211, 77), width=2)
        draw.text((width//2, height - 65), "HEMEN KAYDOL", fill=(255, 255, 255), font=font, anchor="mm")
    else: # Header banner
        draw.text((40, 25), "[ ONE CIKAN SPONSOR SUNUCU ]", fill=(245, 158, 11), font=font)
        draw.text((40, 50), title + " - " + subtitle, fill=(255, 255, 255), font=font)
        draw.text((40, 75), f"Acilis: {date_text} | Odul: {prize_text}", fill=(250, 204, 21), font=font)
        
        draw.rectangle([width - 220, 35, width - 40, 85], fill=(220, 38, 38), outline=(252, 211, 77), width=2)
        draw.text((width - 130, 60), "SUNUCUYA GIT >>", fill=(255, 255, 255), font=font, anchor="mm")
        
    save_path = os.path.join(img_dir, filename)
    im.save(save_path)
    print(f"Saved: {save_path}")

draw_banner('left_banner.png', 160, 600, 'EJDER2 GLOBAL', '1-99 OLDSCHOOL', 'BU CUMA 21:00', '500.000 TL', [(40, 10, 15), (15, 15, 25)])
draw_banner('right_banner.png', 160, 600, 'ASTRA2 PRIME', '1-105 ORTA EMEK', 'PAZAR 20:00', '350.000 TL', [(15, 25, 45), (10, 10, 20)])
draw_banner('header_banner.png', 970, 120, 'EJDER2 GLOBAL EMEK SUNUCUSU', '500.000 TL Nakit Turnuva Odullu', 'Cuma 21:00', '500.000 TL', [(35, 10, 15), (15, 15, 30)])
