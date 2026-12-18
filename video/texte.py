# Bandeau de texte sur pastille pleine, en PNG transparent 1080x1920 (texte coupé en lignes s'il est trop long).
import sys
from PIL import Image, ImageDraw, ImageFont
text, theme, out = sys.argv[1], sys.argv[2], sys.argv[3]
import os
# Police libre (Inter, OFL) : paquet fonts-inter sur Ubuntu ; repli sur DejaVu.
FONTS = [os.environ.get('POLICE', ''), '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
         '/usr/share/fonts/truetype/inter/Inter-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
font = ImageFont.truetype(next(f for f in FONTS if f and os.path.exists(f)), 66)
img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
fg, bg = ((0, 0, 0), (255, 255, 255)) if theme == 'dark' else ((255, 255, 255), (0, 0, 0))
words, lines = text.split(), ['']
for w_ in words:
    trial = (lines[-1] + ' ' + w_).strip()
    if d.textlength(trial, font=font) > 900 and lines[-1]: lines.append(w_)
    else: lines[-1] = trial
y = 560
for line in lines:
    l, t, r, b = d.textbbox((0, 0), line, font=font); w, h = r - l, b - t
    x = (1080 - w) // 2
    d.rounded_rectangle((x - 40, y - 30, x + w + 40, y + h + 34), radius=(h + 64) // 2, fill=bg)
    d.text((x - l, y - t), line, font=font, fill=fg)
    y += h + 84
img.save(out)
