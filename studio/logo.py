"""Logo-hommage « GTA VI » façon Y2K (création originale : chrome + WordArt bleu, pas les codes du vrai logo)."""
import math, random, subprocess, wave, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pix, sfx
from sfx import SR, place

IT = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'
ITB = '/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf'
F = pix.font


def text_mask(size, xy, text, f, anchor='mm'):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).text(xy, text, font=f, fill=255, anchor=anchor)
    return m


def vgrad(size, stops):
    w, h = size
    g = Image.new('RGB', size)
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            a, ca = stops[i]
            b, cb = stops[i + 1]
            if a <= t <= b:
                u = (t - a) / max(1e-6, b - a)
                d.line([0, y, w, y], fill=tuple(int(ca[k] * (1 - u) + cb[k] * u) for k in range(3)))
                break
    return g


CHROME = [(0, (255, 255, 255)), (0.42, (190, 200, 215)), (0.5, (70, 80, 100)), (0.62, (160, 170, 190)), (1, (245, 248, 255))]
AQUA = [(0, (230, 250, 255)), (0.45, (90, 200, 255)), (0.52, (20, 90, 220)), (1, (120, 230, 255))]


def layer(size, xy, text, f, stops, outline=(10, 20, 60), ow=10, glow=None, extrude=0):
    m = text_mask(size, xy, text, f)
    base = Image.new('RGBA', size, (0, 0, 0, 0))
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(28))
        base.paste(glow + (255,), (0, 0), g)
    # relief (extrusion vers le bas-droite)
    for k in range(extrude, 0, -1):
        sh = Image.new('L', size, 0)
        sh.paste(m, (k, k))
        base.paste((8, 18, 50, 255), (0, 0), sh)
    om = m.filter(ImageFilter.MaxFilter(ow * 2 + 1)) if ow else m
    base.paste(outline + (255,), (0, 0), om)
    base.paste(vgrad(size, stops), (0, 0), m)
    return base, m


def build_logo(size=(1080, 1080), shine=None, scale=1.0, cy=None):
    W, H = size
    cy = cy or H // 2
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    gta, mg = layer(size, (W // 2, cy - 170), 'GRAND THEFT', F(IT, int(118 * scale)), CHROME, ow=7, glow=(120, 170, 255), extrude=8)
    vi, mv = layer(size, (W // 2, cy + 10), 'DESKTOP', F(IT, int(190 * scale)), AQUA, ow=10, glow=(60, 200, 255), extrude=14)
    ORANGE = [(0, (255, 240, 170)), (0.45, (255, 180, 40)), (0.52, (220, 90, 10)), (1, (255, 200, 80))]
    k2, mk = layer(size, (W // 2 + 210, cy + 190), '2000', F(IT, int(150 * scale)), ORANGE, ow=8, glow=(255, 140, 40), extrude=10)
    out.alpha_composite(gta)
    out.alpha_composite(vi)
    out.alpha_composite(k2)
    mv = mv.copy(); mv.paste(255, (0, 0), mk)
    if shine is not None:  # reflet qui balaie le chrome
        band = Image.new('L', size, 0)
        bd = ImageDraw.Draw(band)
        x = int(-300 + shine * (W + 600))
        bd.polygon([(x, 0), (x + 90, 0), (x - 350, H), (x - 440, H)], fill=200)
        band = band.filter(ImageFilter.GaussianBlur(10))
        both = Image.composite(Image.new('L', size, 255), Image.new('L', size, 0), mg)
        both.paste(255, (0, 0), mv)
        from PIL import ImageChops
        m = ImageChops.multiply(band, both)
        out.paste((255, 255, 255, 255), (0, 0), m)
    return out


def sparkle(d, cx, cy, r, a=255):
    c = (255, 255, 255)
    d.line([cx - r, cy, cx + r, cy], fill=c, width=4)
    d.line([cx, cy - r, cx, cy + r], fill=c, width=4)
    d.line([cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45], fill=c, width=3)
    d.line([cx - r * .45, cy + r * .45, cx + r * .45, cy - r * .45], fill=c, width=3)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=c)


def background(size, t=0.0):
    W, H = size
    bg = vgrad(size, [(0, (2, 4, 30)), (0.6, (10, 30, 90)), (1, (20, 70, 160))]).convert('RGBA')
    d = ImageDraw.Draw(bg)
    r = random.Random(3)
    for _ in range(140):
        x, y = r.randint(0, W), r.randint(0, int(H * .75))
        tw = 0.5 + 0.5 * math.sin(t * 4 + x)
        s = r.choice([1, 2, 2, 3])
        c = int(140 + 115 * tw)
        d.rectangle([x, y, x + s, y + s], fill=(c, c, 255))
    # sol en grille façon années 2000
    hz = int(H * .78)
    for k in range(14):
        y = hz + (k / 14) ** 2 * (H - hz)
        d.line([0, y, W, y], fill=(70, 160, 255), width=2)
    for k in range(-12, 13):
        d.line([W / 2 + k * 40, hz, W / 2 + k * 260 + (t * 40 % 40), H], fill=(70, 160, 255), width=2)
    for y in range(0, H, 4):
        d.line([0, y, W, y], fill=(0, 0, 0, 40))
    return bg


def still():
    size = (1080, 1080)
    img = background(size)
    img.alpha_composite(build_logo(size, shine=0.55, cy=470))
    d = ImageDraw.Draw(img)
    sparkle(d, 300, 300, 46)
    sparkle(d, 860, 640, 34)
    d.text((540, 960), 'ÉDITION RÉTRO 2004', fill=(220, 235, 255), font=F(pix.INTER_XB, 46), anchor='mm')
    img.convert('RGB').save('out/logo_grand_theft_desktop.png')


def video(dur=6.0, fps=30):
    W, H = 1080, 1920
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'gv_logo.mp4'], stdin=subprocess.PIPE)
    for i in range(int(dur * fps)):
        t = i / fps
        frame = background((W, H), t)
        if t < 0.5:  # allumage
            blk = Image.new('RGBA', (W, H), (0, 0, 0, 255))
            dd = ImageDraw.Draw(blk)
            p0 = t / 0.5
            if p0 < 0.4:
                w = int(W * p0 / 0.4)
                dd.line([W / 2 - w / 2, H / 2, W / 2 + w / 2, H / 2], fill=(255, 255, 255), width=6)
                frame = blk
            else:
                h = int(H * (p0 - 0.4) / 0.6)
                m = Image.new('L', (W, H), 255)
                ImageDraw.Draw(m).rectangle([0, H / 2 - h / 2, W, H / 2 + h / 2], fill=0)
                frame.paste((0, 0, 0, 255), (0, 0), m)
        else:
            lt = t - 0.5
            sc = 1.0 + 0.6 * max(0, 1 - lt / 0.25) ** 2
            sh = (lt - 1.2) / 1.0 if 1.2 < lt < 2.2 else ((lt - 3.6) / 1.0 if 3.6 < lt < 4.6 else None)
            logo = build_logo((W, H), shine=sh, scale=sc, cy=860)
            if lt < 0.25:
                a = int(255 * lt / 0.25)
                logo.putalpha(Image.eval(logo.getchannel('A'), lambda v: v * a // 255))
            frame.alpha_composite(logo)
            d = ImageDraw.Draw(frame)
            for k, (x, y, r0) in enumerate([(250, 560, 50), (860, 1120, 38), (820, 520, 28)]):
                ph = (lt * 1.3 + k * 0.4) % 1.6
                if ph < 0.5:
                    sparkle(d, x, y, r0 * math.sin(ph / 0.5 * math.pi))
            if lt > 0.8:
                d.text((540, 1330), 'ÉDITION RÉTRO 2004', fill=(220, 235, 255), font=F(pix.INTER_XB, 50), anchor='mm')
            if lt > 4.6:
                d.rounded_rectangle([290, 1680, 790, 1760], 40, fill=pix.NAVY)
                d.text((540, 1720), 'desktop2000.com', fill=(255, 255, 255), font=F(pix.INTER_XB, 46), anchor='mm')
        p.stdin.write(frame.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    n = int(dur * SR)
    a = np.zeros(n)
    place(a, sfx.thump(), 0.0, 0.8)
    place(a, sfx.whoosh(0.4), 0.3, 0.7)
    place(a, sfx.boom(), 0.55, 1.0)
    for tt in (1.7, 4.1):
        place(a, sfx.whoosh(0.5) * 0.6, tt, 0.6)
        place(a, sfx.ding(), tt + 0.3, 0.5)
    from trials import startup_chord
    place(a, startup_chord(), 0.6, 1.0)
    bed = sfx.chiptune(dur - 1.0, bpm=100, prog=((45, 'min'), (43, 'maj'), (41, 'maj'), (43, 'maj')))
    bed[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
    place(a, bed, 1.0, 0.25)
    a = a / np.abs(a).max() * 0.95
    w = wave.open('ga_logo.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'gv_logo.mp4', '-i', 'ga_logo.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'out/logo_grand_theft_desktop.mp4'], check=True)


if __name__ == '__main__':
    still()
    if len(sys.argv) > 1:
        video()
