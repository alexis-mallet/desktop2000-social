"""Deux reels clin d'œil à la sortie du 19/11 : faux écran de démarrage « Grand Theft Desktop » et téléchargement de 3 jours qui plante."""
import sys, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pix, sfx
from sfx import SR, place
from trials import text_box, F, YEL, NAVY, msn_ding, startup_chord, degauss

FPS, W, H = 30, 1080, 1920
IT = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'
ITB = '/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf'
B = pix.INTER_B


def fnt(p, s):
    return pix.font(p, s)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def grad_text(big, xy, text, f, c1, c2, anchor='mm', shadow=True):
    """texte avec dégradé vertical + ombre."""
    xy = (int(xy[0]), int(xy[1]))
    d0 = ImageDraw.Draw(big)
    bb = [int(v) for v in d0.textbbox(xy, text, font=f, anchor=anchor)]
    w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text((10 - (bb[0] - xy[0]) + 0, 10 - (bb[1] - xy[1])), text, font=f, fill=255, anchor=anchor)
    g = Image.new('RGB', (w, h))
    gd = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        gd.line([0, y, w, y], fill=tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(6))
        big.paste((0, 0, 0), (bb[0] - 10 + 8, bb[1] - 10 + 10), sh)
    big.paste(g, (bb[0] - 10, bb[1] - 10), mask)


def star(d, cx, cy, r, fill, outline):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline)
    d.line(pts + [pts[0]], fill=outline, width=5)


# ======================= R1 : écran de démarrage =======================
R1_DUR = 9.0


def R1_frame(t):
    big = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(big)
    if t < 0.6:  # allumage cathodique
        p = t / 0.6
        if p < 0.4:
            w = int(W * p / 0.4)
            d.line([W / 2 - w / 2, H / 2, W / 2 + w / 2, H / 2], fill=(255, 255, 255), width=6)
        else:
            h = int(H * (p - 0.4) / 0.6)
            d.rectangle([0, H / 2 - h / 2, W, H / 2 + h / 2], fill=(20, 20, 30))
        return big
    lt = t - 0.6
    # titre
    a = ease(lt / 0.5)
    if lt > 0:
        f1 = fnt(ITB, 74)
        txt = 'GRAND THEFT'
        n = int(len(txt) * ease(lt / 0.6))
        d.text((W / 2 - 330, 640), txt[:n], fill=(235, 235, 235), font=f1, anchor='ls')
    if lt > 0.5:
        sc = 1 + 0.25 * (1 - ease((lt - 0.5) / 0.25))
        grad_text(big, (W / 2 - 20, 790), 'DESKTOP', fnt(IT, int(170 * sc)), (255, 255, 255), (150, 190, 255))
    if lt > 0.9:
        grad_text(big, (W / 2 + 250, 920), '2000', fnt(IT, int(120 * (1 + 0.3 * (1 - ease((lt - 0.9) / 0.2))))), (255, 200, 60), (255, 110, 30))
    if lt > 1.2:
        d.text((W / 2, 1010), 'Édition « J\'ai attendu 20 ans »', fill=(170, 170, 185), font=fnt(B, 38), anchor='mm')
    # barre de chargement façon années 2000
    if lt > 1.4:
        x0, y0, x1, y1 = 340, 1150, 740, 1196
        d.rounded_rectangle([x0, y0, x1, y1], 10, outline=(180, 180, 190), width=4)
        pos = ((lt - 1.4) * 260) % (x1 - x0 + 120) - 100
        for k in range(3):
            bx = x0 + 10 + pos + k * 34
            if x0 + 6 < bx < x1 - 34:
                for yy in range(y0 + 10, y1 - 9):
                    tt = (yy - y0 - 10) / (y1 - y0 - 19)
                    c = (int(40 + 120 * (1 - abs(tt - .4) * 2)), int(90 + 120 * (1 - abs(tt - .4) * 2)), 255)
                    d.line([bx, yy, bx + 26, yy], fill=c)
    # étoiles de recherche
    if lt > 2.6:
        d.text((W / 2, 1360), 'Niveau de recherche :', fill=(220, 220, 230), font=fnt(B, 44), anchor='mm')
        for k in range(5):
            on = lt > 2.9 + k * 0.35
            cx = W / 2 - 2 * 130 + k * 130
            pop = 1 + 0.35 * max(0, 1 - (lt - 2.9 - k * 0.35) / 0.15) if on else 1
            star(d, cx, 1480, 52 * pop, (255, 210, 50) if on else (40, 40, 50), (255, 255, 255) if on else (90, 90, 100))
        if lt > 4.8:
            d.text((W / 2, 1600), 'MAMAN', fill=(255, 90, 80), font=fnt(IT, 96), anchor='mm')
    # textes réseaux
    if lt < 2.6:
        text_box(big, 'Le jeu le plus attendu du siècle sort le 19.', 230, 58)
    elif lt < 6.0:
        text_box(big, 'Version Desktop 2000 :', 230, 62)
    else:
        text_box(big, 'Raison : tu joues depuis 14 h et il est 3 h du matin.', 230, 56, bg=YEL)
    if lt > 7.2:
        d.rounded_rectangle([290, 1730, 790, 1810], 40, fill=NAVY)
        d.text((540, 1770), 'desktop2000.com', fill=(255, 255, 255), font=fnt(pix.INTER_XB, 46), anchor='mm')
    # balayage cathodique léger
    for y in range(0, H, 6):
        d.line([0, y, W, y], fill=(0, 0, 0), width=1)
    return big


def R1_audio():
    n = int(R1_DUR * SR)
    fx = np.zeros(n)
    place(fx, sfx.thump(), 0.0, 0.8)
    place(fx, degauss(1.0), 0.05, 0.35)
    place(fx, sfx.whoosh(0.3), 0.55, 0.5)
    place(fx, sfx.boom(), 1.1, 0.5)
    place(fx, sfx.thump(), 1.5, 0.7)
    place(fx, startup_chord(), 1.9, 1.0)
    for k in range(5):
        place(fx, sfx.blip(660 * 2 ** (k / 5), 0.1), 0.6 + 2.9 + k * 0.35, 0.6)
    place(fx, sfx.boom(), 0.6 + 4.8, 0.8)
    mu = np.zeros(n)
    bed = sfx.chiptune(R1_DUR - 2.2, bpm=100, prog=((45, 'min'), (43, 'maj'), (41, 'maj'), (40, 'maj')))
    place(mu, bed, 2.2, 0.22)
    place(mu, sfx.end_chord(57), R1_DUR - 1.6, 0.7)
    return fx + mu


# ======================= R2 : 3 jours de téléchargement =======================
R2_DUR = 15.0
FILE = 'GRAND_THEFT_DESKTOP_VF_COMPLET.iso'
# (t, jour, %, vitesse, restant, sources, légende)
KEYS = [
    (0.0, 1, 0.0, '4,2 Ko/s', '13 jours', 3),
    (2.5, 1, 3.1, '4,8 Ko/s', '11 jours', 4),
    (2.6, 2, 17.1, '0,0 Ko/s', '∞', 0),
    (4.6, 2, 17.1, '5,1 Ko/s', '8 jours', 6),
    (7.2, 3, 92.0, '6,0 Ko/s', '1 jour', 8),
    (9.0, 3, 99.9, '0,1 Ko/s', '41 jours', 1),
]
CAPS = [
    (0.0, 2.6, 'Jour 1. Télécharger le jeu le plus attendu… en 56k.'),
    (2.6, 4.6, 'Jour 2. Quelqu\'un décroche le téléphone.'),
    (4.6, 7.2, 'On relance. On ne touche plus à rien.'),
    (7.2, 9.0, 'Jour 3. 92 %. On y croit.'),
    (9.0, 10.8, '99,9 %. Plus qu\'un morceau.'),
]
CRASH = 10.8


def state_at(t):
    k = max(i for i, kk in enumerate(KEYS) if kk[0] <= t)
    a = KEYS[k]
    b = KEYS[min(k + 1, len(KEYS) - 1)]
    p = a[2] if b is a or b[2] <= a[2] else a[2] + (b[2] - a[2]) * ease((t - a[0]) / max(0.01, b[0] - a[0]))
    if a[3] == '0,0 Ko/s':
        p = a[2]
    return a[1], p, a[3], a[4], a[5]


def p2p_window(big, t):
    d = ImageDraw.Draw(big)
    x0, y0, x1, y1 = 40, 520, 1040, 1420
    d.rectangle([x0 + 14, y0 + 16, x1 + 14, y1 + 16], fill=(15, 30, 70))
    d.rectangle([x0, y0, x1, y1], fill=(236, 233, 216), outline=(0, 60, 160), width=4)
    for i in range(64):
        d.line([x0 + 4, y0 + 4 + i, x1 - 4, y0 + 4 + i], fill=(int(10 + i * .6), int(80 + i * 1.2), int(200 + i * .5)))
    d.text((x0 + 30, y0 + 36), 'Téléchargements (P2P)', fill=(255, 255, 255), font=fnt(B, 38), anchor='lm')
    d.rounded_rectangle([x1 - 60, y0 + 14, x1 - 18, y0 + 56], 6, fill=(220, 70, 50), outline=(255, 255, 255), width=2)
    d.text((x1 - 39, y0 + 35), 'X', fill=(255, 255, 255), font=fnt(pix.INTER_XB, 28), anchor='mm')
    day, p, spd, rest, src = state_at(t)
    # nom du fichier
    d.rectangle([x0 + 24, y0 + 90, x1 - 24, y0 + 200], fill=(255, 255, 255), outline=(127, 157, 185), width=2)
    d.text((x0 + 44, y0 + 120), 'Nom du fichier', fill=(110, 110, 110), font=fnt(B, 28))
    d.text((x0 + 44, y0 + 155), FILE, fill=(10, 10, 10), font=fnt(B, 34))
    # barre en morceaux
    bx0, by0, bx1, by1 = x0 + 24, y0 + 240, x1 - 24, y0 + 330
    d.rectangle([bx0, by0, bx1, by1], fill=(30, 30, 30), outline=(0, 0, 0), width=3)
    r = random.Random(5)
    nch = 60
    got = int(nch * p / 100)
    order = list(range(nch))
    r.shuffle(order)
    have = set(order[:got])
    if p >= 99.9:
        have = set(range(nch)) - {37}
    cw = (bx1 - bx0 - 6) / nch
    for i in range(nch):
        if i in have:
            d.rectangle([bx0 + 3 + i * cw, by0 + 3, bx0 + 3 + (i + 1) * cw - 1, by1 - 3], fill=(40, 170, 255))
        elif p >= 99.9 and i == 37 and int(t * 4) % 2:
            d.rectangle([bx0 + 3 + i * cw, by0 + 3, bx0 + 3 + (i + 1) * cw - 1, by1 - 3], fill=(240, 60, 50))
    d.text((W / 2, by1 + 50), f'{p:.1f} %'.replace('.', ','), fill=(10, 28, 77), font=fnt(pix.INTER_XB, 64), anchor='mm')
    # stats
    rows = [('Vitesse', spd), ('Temps restant', rest), ('Sources', str(src))]
    for i, (k, v) in enumerate(rows):
        yy = y0 + 470 + i * 120
        d.rectangle([x0 + 24, yy, x1 - 24, yy + 100], fill=(255, 255, 255), outline=(127, 157, 185), width=2)
        d.text((x0 + 50, yy + 50), k, fill=(90, 90, 90), font=fnt(B, 40), anchor='lm')
        col = (200, 30, 30) if v in ('0,0 Ko/s', '∞', '0', '41 jours', '0,1 Ko/s') else (10, 10, 10)
        d.text((x1 - 50, yy + 50), v, fill=col, font=fnt(pix.INTER_XB, 48), anchor='rm')
    # pastille du jour
    d.rounded_rectangle([x1 - 300, y0 + 90 - 70, x1 - 24, y0 + 90 - 10], 30, fill=YEL)
    d.text((x1 - 162, y0 + 50), f'JOUR {day}', fill=(10, 10, 10), font=fnt(pix.INTER_XB, 40), anchor='mm')


def desk_bg():
    im = pix.canvas(180, 320)
    pix.dither(im, (0, 0, 180, 230), 'B', 'C', 'grad')
    dd = pix.pdraw(im)
    dd.ellipse([-80, 190, 260, 420], fill=pix.P['O'])
    pix.dither(im, (0, 260, 180, 320), 'O', 'F', 'grad')
    return im.resize((W, H), Image.NEAREST)


BG2 = None


def R2_frame(t):
    global BG2
    if BG2 is None:
        BG2 = desk_bg()
    if t < CRASH:
        big = BG2.copy()
        p2p_window(big, t)
        for a, b, c in CAPS:
            if a <= t < b:
                text_box(big, c, 230, 60, bg=YEL if 'décroche' in c or '99,9' in c else (255, 255, 255))
        if 2.6 <= t < 3.2:  # coupure : secousse
            r = random.Random(int(t * 30))
            out = Image.new('RGB', big.size)
            out.paste(big, (r.randint(-18, 18), r.randint(-18, 18)))
            big = out
        return big
    g = t - CRASH
    if g < 2.4:  # écran bleu de plantage (texte générique)
        big = Image.new('RGB', (W, H), (0, 0, 170))
        d = ImageDraw.Draw(big)
        d.rectangle([380, 560, 700, 620], fill=(170, 170, 170))
        d.text((540, 590), 'ERREUR', fill=(0, 0, 170), font=fnt(pix.INTER_XB, 46), anchor='mm')
        lines = ['Une erreur fatale est survenue.', '', 'Le morceau 37 sur 60 est introuvable.', 'La dernière source s\'est déconnectée.', '',
                 '* Appuie sur une touche pour pleurer.', '* CTRL+ALT+SUPPR pour tout reprendre', '  depuis le début.']
        for i, ln in enumerate(lines):
            d.text((90, 700 + i * 70), ln, fill=(255, 255, 255), font=fnt('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 34))
        if int(g * 2) % 2 == 0:
            d.text((540, 1400), 'Appuie sur une touche _', fill=(255, 255, 255), font=fnt('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 40), anchor='mm')
        text_box(big, '…et là, ça plante.', 230, 70, bg=YEL)
        return big
    # chute
    big = BG2.copy()
    p2p_window(big, 0.0)
    d = ImageDraw.Draw(big)
    ov = Image.new('RGB', big.size, (10, 28, 77))
    big = Image.blend(big, ov, 0.55)
    text_box(big, '3 jours. Retour à 0\u00a0%.', 700, 80, bg=YEL, maxw=1000)
    text_box(big, 'Le jeu le plus attendu se joue enfin le 19. Toi, tu l\'aurais eu en 2004 ?', 1000, 52)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([290, 1730, 790, 1810], 40, fill=NAVY)
    d.text((540, 1770), 'desktop2000.com', fill=(255, 255, 255), font=fnt(pix.INTER_XB, 46), anchor='mm')
    return big


def R2_audio():
    n = int(R2_DUR * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    place(fx, sfx.screech(0.9) * 0.6, 0.0, 0.6)
    place(fx, sfx.training(1.6) * 0.5, 0.9, 0.25)
    place(fx, sfx.click(), 2.6, 0.9)
    place(fx, sfx.boom(), 2.6, 0.7)
    place(fx, sfx.blip(300, 0.25), 2.7, 0.6)
    place(fx, sfx.screech(0.9) * 0.6, 4.6, 0.5)
    place(fx, sfx.ding(), 7.2, 0.5)
    for k in range(6):
        place(fx, sfx.blip(880, 0.05), 9.0 + k * 0.3, 0.35)
    place(fx, sfx.boom(), CRASH, 1.0)
    place(fx, sfx.sq(110, 0.6, 0.5) * sfx.env(int(0.6 * SR), 0.005, 0.2) * 0.3, CRASH + 0.05, 0.8)
    place(fx, sfx.thump(), CRASH + 2.4, 0.8)
    bed = sfx.chiptune(CRASH, bpm=96, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj')))
    bed[-int(0.05 * SR):] *= 0
    place(mu, bed, 0, 0.2)
    place(mu, sfx.end_chord(45), CRASH + 2.5, 0.6)
    return fx + mu


def render(name, fr, au, dur, checks=None):
    if checks:
        for tt in checks:
            fr(tt).resize((360, 640)).save(f'gc_{name}_{tt:05.2f}.png')
        return
    a = au()
    a = a / max(1e-6, np.abs(a).max()) * 0.95
    w = wave.open(f'ga_{name}.wav', 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', f'gv_{name}.mp4'], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        p.stdin.write(fr(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'gv_{name}.mp4', '-i', f'ga_{name}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'out/{name}.mp4'], check=True)
    print(name, 'ok')


if __name__ == '__main__':
    which = sys.argv[1]
    ch = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    if which == 'R1':
        render('gtd_demarrage', R1_frame, R1_audio, R1_DUR, ch)
    else:
        render('gtd_telechargement', R2_frame, R2_audio, R2_DUR, ch)
