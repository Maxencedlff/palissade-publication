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
# Une ligne si ça tient, sinon deux lignes équilibrées (coupure après un point si possible).
words = text.split()
if d.textlength(text, font=font) <= 900 or len(words) < 2:
    lines = [text]
else:
    def cost(i):
        a_, b_ = ' '.join(words[:i]), ' '.join(words[i:])
        return max(d.textlength(a_, font=font), d.textlength(b_, font=font)) - (120 if words[i - 1][-1] in '.:?!' else 0)
    i = min(range(1, len(words)), key=cost)
    lines = [' '.join(words[:i]), ' '.join(words[i:])]
boxes = [d.textbbox((0, 0), line, font=font) for line in lines]
lh = max(b[3] - b[1] for b in boxes); gap = 18
w = max(b[2] - b[0] for b in boxes); h = lh * len(lines) + gap * (len(lines) - 1)
x0, y0 = (1080 - w) // 2, int(__import__('os').environ.get('HAUT', 330))
d.rounded_rectangle((x0 - 44, y0 - 34, x0 + w + 44, y0 + h + 38), radius=min(56, (h + 72) // 2), fill=bg)
for i, (line, b) in enumerate(zip(lines, boxes)):
    lw = b[2] - b[0]
    d.text(((1080 - lw) // 2 - b[0], y0 + i * (lh + gap) - b[1]), line, font=font, fill=fg)
img.save(out)
