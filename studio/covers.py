from PIL import Image, ImageDraw
import pix
from trials import F, YEL, NAVY
def cover(path, kicker, title, hl):
    im = Image.new('RGB', (1080, 1350), (14, 18, 48))
    d = ImageDraw.Draw(im)
    for y in range(0, 1350, 6): d.line([0, y, 1080, y], fill=(18, 24, 60))
    d.rounded_rectangle([340, 250, 740, 320], 35, fill=YEL)
    d.text((540, 285), kicker, font=F(40), fill=(10, 10, 10), anchor='mm')
    f = F(88); y = 420
    words = title.split(' '); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > 900: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    for ln in lines:
        x = 540 - d.textlength(ln, font=f) / 2
        for w in ln.split(' '):
            d.text((x, y), w, font=f, fill=YEL if w.lower().strip(',.') in hl else (255, 255, 255))
            x += d.textlength(w + ' ', font=f)
        y += 108
    d.text((540, 1180), 'Swipe →', font=F(48), fill=(180, 190, 230), anchor='mm')
    im.save(path, quality=92)
cover('out/car_chambre_cover.jpg', 'ÉDITION 2005', 'Si ta chambre ressemblait à ça, t’as grandi en 2005', ('chambre', '2005'))
cover('out/car_ete_cover.jpg', 'ÉTÉ 2005', 'Les étés de ton enfance tenaient dans ces photos', ('étés',))
