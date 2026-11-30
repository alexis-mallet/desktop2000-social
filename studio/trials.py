"""8 trial reels, 8 formats différents. Usage : python3 trials.py T1 [t1,t2,...]"""
import sys, json, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
import pix, sfx
from pix import P, pdraw, sprite, dither, ptext, card, CW, CH, CURSOR, FLAG, mascot, win_frame
from sfx import SR, place

FPS = 30
W, H = 1080, 1920
SW, SH, K = 180, 320, 6
XB = pix.INTER_XB
NAVY = pix.NAVY
YEL = pix.YEL


def F(size, path=XB):
    return pix.font(path, size)


def snap(t, f=12):
    return math.floor(t * f) / f


# ---------- texte style « réseaux » ----------
def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=f) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def text_box(big, text, y, size=62, fg=(10, 10, 10), bg=(255, 255, 255), maxw=900, anchor='top', alpha=1.0, hl=()):
    d = ImageDraw.Draw(big)
    f = F(size)
    lines = wrap(d, text, f, maxw)
    lh = int(size * 1.22)
    h = lh * len(lines)
    y0 = y if anchor == 'top' else (y - h // 2 if anchor == 'mid' else y - h)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        yy = y0 + i * lh
        d.rounded_rectangle([540 - w / 2 - 26, yy - 8, 540 + w / 2 + 26, yy + lh + 4], 18, fill=bg)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = 540 - w / 2
        yy = y0 + i * lh
        for word in ln.split(' '):
            col = YEL if word.strip('.,!?«»').lower() in hl else fg
            d.text((x, yy + lh / 2 - 2), word, fill=col, font=f, anchor='lm')
            x += d.textlength(word + ' ', font=f)
    return y0 + h


def pixel_bg(col1='B', col2='b'):
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), col1, col2, 'grad')
    return im


def hill_desktop():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, 230), 'B', 'C', 'grad')
    d = pdraw(im)
    d.ellipse([-80, 190, 260, 420], fill=P['O'])
    dither(im, (0, 260, SW, SH), 'O', 'F', 'grad')
    d.ellipse([-80, 190, 260, 420], outline=P['F'])
    d.rectangle([0, SH - 14, SW, SH], fill=P['b'])
    d.line([0, SH - 14, SW, SH - 14], fill=P['C'])
    d.rectangle([1, SH - 12, 30, SH - 2], fill=P['O'], outline=P['F'])
    ptext(im, (15, SH - 7), 'start', 'W', 11, 'mm')
    return im


pix.DEFER_ON[0] = True


def up(im):
    big = im.resize((SW * K, SH * K), Image.NEAREST)
    pix.flush_text(big, K)
    return big


def shake_img(big, t, amp=14, seed=0):
    r = random.Random(int(t * 30) + seed)
    dx, dy = r.randint(-amp, amp), r.randint(-amp, amp)
    out = Image.new('RGB', big.size, (0, 0, 0))
    out.paste(big, (dx, dy))
    return out


# ---------- sons en plus ----------
def keyclick():
    return sfx.click() * 0.6


def tick():
    return sfx.blip(1500, 0.03) * 0.8


def floppy_seek(d=1.6):
    out = np.zeros(int(d * SR))
    t = 0.05
    r = random.Random(4)
    while t < d - 0.2:
        n = r.randint(3, 9)
        for k in range(n):
            f = r.choice([180, 220, 260])
            x = sfx.sq(f, 0.022, 0.5) * sfx.env(int(0.022 * SR), 0.001, 0.01) * 0.5
            place(out, sfx.bp(x, 100, 3000), t)
            t += 0.03
        t += r.uniform(0.08, 0.2)
    return out


def hdd_crunch(d=1.6):
    out = np.zeros(int(d * SR))
    r = random.Random(9)
    t = 0.03
    while t < d - 0.05:
        place(out, sfx.click() * r.uniform(0.5, 1.0), t)
        t += r.choice([0.02, 0.03, 0.05, 0.09, 0.14])
    hum = sfx.bp(np.random.default_rng(1).standard_normal(len(out)), 80, 400) * 0.05
    return out + hum


def degauss(d=1.4):
    tt = sfx.t_(d)
    x = np.sin(2 * np.pi * 50 * tt) * 0.8 + 0.4 * np.sign(np.sin(2 * np.pi * 100 * tt))
    x *= np.exp(-tt * 2.6) * (1 + 0.3 * np.sin(2 * np.pi * 7 * tt))
    th = sfx.thump()
    x[:len(th)] += th * 0.8
    return sfx.bp(x, 40, 2000) * 0.9


def msn_ding():
    a = sfx.t_(0.18)
    b = sfx.t_(0.32)
    x1 = np.sin(2 * np.pi * 988 * a) * np.exp(-a * 10)
    x2 = np.sin(2 * np.pi * 1319 * b) * np.exp(-b * 7)
    return np.concatenate([x1, x2]) * 0.45


def startup_chord():
    out = np.zeros(int(2.0 * SR))
    for i, m in enumerate([60, 64, 67, 72, 76]):
        n = sfx.tri(sfx.NOTE(m), 2.0 - i * 0.12) * 0.12 * np.exp(-sfx.t_(2.0 - i * 0.12) * 1.5)
        place(out, n, i * 0.12)
    return out


# =====================================================================
# T1 — Faux chat MSN
# =====================================================================
T1_SEQ = [  # (texte, début frappe, pause avant effacement)
    ("Thomas, je voulais te dire un truc", 1.0, 0.45),
    ("en fait depuis le ciné je", 4.5, 0.35),
    ("tu fais quoi samedi ?", 7.7, 0.45),
]
CH_T, DEL_T = 0.055, 0.022
T1_SEND = 10.55


def t1_typing(t):
    """texte dans la zone de saisie, et liste des instants de frappe."""
    for txt, st, pause in T1_SEQ:
        te = st + len(txt) * CH_T
        de = te + pause + len(txt) * DEL_T
        if st <= t < te:
            return txt[:int((t - st) / CH_T) + 1]
        if te <= t < te + pause:
            return txt
        if te + pause <= t < de:
            return txt[:max(0, len(txt) - int((t - te - pause) / DEL_T) - 1)]
    if 10.0 <= t < T1_SEND:
        return 'lol'[:int((t - 10.0) / 0.1) + 1]
    return ''


def T1_frame(t):
    big = up(hill_desktop())
    d = ImageDraw.Draw(big)
    x0, y0, x1, y1 = 60, 560, 1020, 1480
    d.rectangle([x0 + 12, y0 + 14, x1 + 12, y1 + 14], fill=(20, 40, 90))
    d.rectangle([x0, y0, x1, y1], fill=(236, 233, 216), outline=(0, 60, 160), width=4)
    for i in range(70):
        c = (int(10 + i * 0.6), int(80 + i * 1.2), int(200 + i * 0.5))
        d.line([x0 + 4, y0 + 4 + i, x1 - 4, y0 + 4 + i], fill=c)
    d.text((x0 + 70, y0 + 38), 'Thomas - Conversation', fill=(255, 255, 255), font=F(38, pix.INTER_B), anchor='lm')
    # petit bonhomme MSN (générique)
    d.ellipse([x0 + 18, y0 + 18, x0 + 52, y0 + 52], fill=(90, 190, 90), outline=(255, 255, 255), width=2)
    d.rounded_rectangle([x1 - 60, y0 + 16, x1 - 18, y0 + 58], 6, fill=(220, 70, 50), outline=(255, 255, 255), width=2)
    d.text((x1 - 39, y0 + 37), 'X', fill=(255, 255, 255), font=F(28), anchor='mm')
    # horloge
    mins = 12 + int(min(10, max(0, (t - 1.0) / (T1_SEND - 1.0) * 10)))
    d.rounded_rectangle([x1 - 230, y0 + 90, x1 - 30, y0 + 150], 12, fill=NAVY)
    d.text((x1 - 130, y0 + 120), f'21:{mins:02d}', fill=YEL, font=F(44), anchor='mm')
    # zone messages
    d.rectangle([x0 + 24, y0 + 90, x1 - 250, y1 - 260], fill=(255, 255, 255), outline=(127, 157, 185), width=2)
    yy = y0 + 110
    msgs = [('Thomas dit :', "t'es là ?")]
    if t >= T1_SEND:
        msgs.append(('Léa dit :', 'lol'))
    if t >= T1_SEND + 1.3:
        msgs.append(('Thomas dit :', 'mdr'))
    for who, m in msgs:
        d.text((x0 + 44, yy), who, fill=(110, 110, 110), font=F(32, pix.INTER_B))
        d.text((x0 + 64, yy + 42), m, fill=(10, 10, 10), font=F(46, pix.INTER_B))
        yy += 120
    # indicateur de frappe
    typed = t1_typing(t)
    if typed and t < T1_SEND:
        d.text((x0 + 30, y1 - 240), 'Léa est en train d\'écrire un message...', fill=(90, 90, 90), font=F(30, pix.INTER_B))
    # zone de saisie
    d.rectangle([x0 + 24, y1 - 190, x1 - 250, y1 - 30], fill=(255, 255, 255), outline=(127, 157, 185), width=2)
    lines = wrap(d, typed, F(40, pix.INTER_B), 640) if typed else ['']
    for i, ln in enumerate(lines[-3:]):
        d.text((x0 + 44, y1 - 176 + i * 48), ln, fill=(10, 10, 10), font=F(40, pix.INTER_B))
    if int(t * 2.5) % 2 and t < T1_SEND:
        last = lines[-1] if lines else ''
        cx = x0 + 46 + d.textlength(last, font=F(40, pix.INTER_B))
        cy = y1 - 176 + (min(len(lines), 3) - 1) * 48
        d.line([cx, cy + 4, cx, cy + 46], fill=(0, 0, 0), width=3)
    d.rounded_rectangle([x1 - 220, y1 - 190, x1 - 30, y1 - 30], 10, fill=(240, 240, 240), outline=(0, 60, 160), width=3)
    d.text((x1 - 125, y1 - 110), 'Envoyer', fill=(10, 10, 10), font=F(36, pix.INTER_B), anchor='mm')
    # textes
    if t < T1_SEND + 0.3:
        text_box(big, 'Elle a mis 10 minutes à écrire ce message.', 300, 64)
    else:
        text_box(big, '10 minutes.', 300, 86, hl=())
        text_box(big, 'Pour « lol ».', 420, 86, fg=(10, 10, 10), bg=YEL)
    return big


def T1_audio():
    n = int(13.5 * SR)
    fx = np.zeros(n)
    place(fx, msn_ding(), 0.15, 0.9)
    for txt, st, pause in T1_SEQ:
        for i in range(len(txt)):
            place(fx, keyclick(), st + i * CH_T, 0.35)
        te = st + len(txt) * CH_T + pause
        for i in range(0, len(txt), 2):
            place(fx, keyclick(), te + i * DEL_T, 0.25)
    for i in range(3):
        place(fx, keyclick(), 10.0 + i * 0.1, 0.35)
    place(fx, sfx.pop(), T1_SEND, 0.9)
    place(fx, msn_ding(), T1_SEND + 1.3, 0.8)
    mu = np.zeros(n)
    bed = sfx.chiptune(T1_SEND, bpm=96, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj')))
    place(mu, bed, 0, 0.22)
    place(mu, sfx.end_chord(57), T1_SEND + 0.05, 0.8)
    return fx + mu, 13.5


# =====================================================================
# T2 — POV notifications
# =====================================================================
T2_TOASTS = [
    ('MSN Messenger', '4 812 Wizz non lus'),
    ('Skyblog', '38 nouveaux coms sur « mOn LyF »'),
    ('eMule', 'film_COMPLET_VF.avi : 99,9 %'),
    ('Tamagotchi', 'Décédé (2006)'),
    ('Windows Update', '1 284 mises à jour à installer'),
    ('Maman', 'LIBÈRE LA LIGNE !!!'),
]
T2_T0, T2_STEP = 1.7, 1.05


def crt_on(im, p):
    """allumage cathodique : ligne puis ouverture verticale."""
    out = pix.canvas(SW, SH, 'K')
    if p < 0.35:
        w = int(SW * min(1, p / 0.2))
        d = pdraw(out)
        d.line([SW // 2 - w // 2, SH // 2, SW // 2 + w // 2, SH // 2], fill=P['W'])
        return out
    h = int(SH * min(1, (p - 0.35) / 0.65))
    out.paste(im.crop((0, SH // 2 - h // 2, SW, SH // 2 + h // 2)), (0, SH // 2 - h // 2))
    return out


def toast(big, x, y, title, body, red=False, scale=1.0):
    d = ImageDraw.Draw(big)
    w, h = int(900 * scale), int(150 * scale)
    d.rounded_rectangle([x + 8, y + 10, x + w + 8, y + h + 10], 18, fill=(10, 30, 70))
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(255, 251, 225) if not red else (255, 228, 222), outline=(10, 28, 77), width=4)
    d.rounded_rectangle([x + 22, y + 26, x + 120, y + 124], 14, fill=(224, 67, 58) if red else (58, 123, 213))
    d.text((x + 71, y + 75), title[0], fill=(255, 255, 255), font=F(56), anchor='mm')
    d.text((x + 146, y + 48), title, fill=(10, 28, 77), font=F(38), anchor='lm')
    d.text((x + 146, y + 102), body, fill=(200, 30, 30) if red else (30, 30, 30), font=F(40 if not red else 46, pix.INTER_B), anchor='lm')


def T2_frame(t):
    p = min(1, t / 1.2)
    small = hill_desktop()
    mascot(small, 70, 120, 'surprise' if t > T2_T0 + 5 * T2_STEP else 'neutral', blink=(t % 2.2) > 2.05)
    if t < 1.2:
        small = crt_on(small, p)
        pix.DEFER.clear()
    big = up(small)
    k = int((t - T2_T0) / T2_STEP) + 1 if t >= T2_T0 else 0
    k = min(k, len(T2_TOASTS))
    for i in range(k):
        title, body = T2_TOASTS[i]
        age = t - (T2_T0 + i * T2_STEP)
        y_base = 1460 - (k - 1 - i) * 175
        slide = max(0, 1 - age / 0.15)
        toast(big, 90 + int(slide * 900), y_base, title, body, red=(title == 'Maman'))
    text_box(big, "POV : tu rallumes l'ordi familial après 20 ans", 260, 60)
    last = T2_T0 + 5 * T2_STEP
    if last <= t < last + 0.6:
        big = shake_img(big, t, 22)
    return big


def T2_audio():
    dur = T2_T0 + 6 * T2_STEP + 1.6
    n = int(dur * SR)
    fx = np.zeros(n)
    place(fx, sfx.thump(), 0.0, 0.8)
    place(fx, degauss(1.0), 0.05, 0.35)
    place(fx, startup_chord(), 1.0, 0.9)
    for i in range(6):
        tt = T2_T0 + i * T2_STEP
        place(fx, sfx.pop(), tt, 0.7)
        place(fx, sfx.blip(660 * 2 ** (i / 6), 0.08), tt + 0.02, 0.5)
    place(fx, sfx.boom(), T2_T0 + 5 * T2_STEP, 0.9)
    place(fx, msn_ding(), T2_T0 + 0.05, 0.4)
    return fx, dur


# =====================================================================
# T3 — Défi Démineur
# =====================================================================
T3_REVEAL = 6.6


def T3_frame(t):
    im = pixel_bg()
    d = pdraw(im)
    win_frame(im, (24, 110, 156, 300), 'Démineur')
    cs = 36
    gx, gy = 36, 132
    nums = ['1', '2', '1']
    for c in range(3):
        for r in range(4):
            x, y = gx + c * cs, gy + r * cs
            if r == 0:
                revealed = t >= T3_REVEAL
                if revealed and c == 1:
                    d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['G'])
                    ptext(im, (x + cs // 2, y + cs // 2), '2', 'F', 30, 'mm')
                else:
                    d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['D'])
                    d.line([x, y, x + cs - 2, y], fill=P['W'])
                    d.line([x, y, x, y + cs - 2], fill=P['W'])
                    d.line([x + 1, y + 1, x + cs - 3, y + 1], fill=P['W'])
                    if revealed:
                        sprite(im, FLAG, x + 8, y + 7, scale=3)
                    else:
                        ptext(im, (x + cs // 2, y + cs // 2), 'ABC'[c], 'N', 30, 'mm')
            else:
                d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['G'])
                if r == 1:
                    ptext(im, (x + cs // 2, y + cs // 2), nums[c], 'b' if nums[c] == '1' else 'F', 30, 'mm')
    big = up(im)
    if t < T3_REVEAL:
        text_box(big, 'Une seule case est sans danger.', 250, 62)
        text_box(big, 'A, B ou C ?', 420, 90, bg=YEL)
        if t >= 1.4:
            k = 5 - int((t - 1.4) / 1.0)
            k = max(1, k)
            dd = ImageDraw.Draw(big)
            dd.ellipse([440, 1560, 640, 1760], fill=NAVY)
            dd.text((540, 1660), str(k), fill=YEL, font=F(130), anchor='mm')
    else:
        text_box(big, 'B !', 250, 120, bg=YEL)
        text_box(big, 'Le 1 de gauche et le 1 de droite ne touchent que 2 cases chacun. Le 2 en touche 3 : il ne reste que A et C pour les mines.', 1560, 44, maxw=940)
    return big


def T3_audio():
    dur = 12.5
    n = int(dur * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    place(fx, sfx.step_sfx(), 0.1, 0.6)
    for k in range(5):
        place(fx, tick(), 1.4 + k, 0.9)
    place(fx, sfx.click(), T3_REVEAL, 0.9)
    place(fx, sfx.pop(), T3_REVEAL + 0.05, 0.8)
    place(fx, sfx.pop(), T3_REVEAL + 0.2, 0.8)
    place(fx, sfx.ding(), T3_REVEAL + 0.3, 0.8)
    bed = sfx.chiptune(T3_REVEAL, bpm=128, prog=((45, 'min'), (45, 'min'), (41, 'maj'), (43, 'maj')))
    place(mu, bed, 0, 0.22)
    place(mu, sfx.end_chord(60), T3_REVEAL + 0.3, 0.7)
    return fx + mu, dur


# =====================================================================
# T4 — L'ordi raconte (voix)
# =====================================================================
def cd_disc(im, cx, cy, r, ang, col='L'):
    d = pdraw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=P[col], outline=P['G'])
    d.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], outline=P['W'])
    for k in range(3):
        a = ang + k * 2.1
        d.line([cx + int(math.cos(a) * 6), cy + int(math.sin(a) * 6), cx + int(math.cos(a) * (r - 3)), cy + int(math.sin(a) * (r - 3))], fill=P['C'] if k == 0 else P['W'])
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=P['K'], outline=P['G'])


def T4_frame(t, segs):
    st = [s['st'] for s in segs]
    im = pixel_bg()
    d = pdraw(im)
    if t < st[1]:
        mascot(im, 70, 120, 'neutral', blink=(t % 1.8) > 1.65)
        d.rectangle([118, 104, 168, 136], fill=P['Y'], outline=P['e'])
        ptext(im, (143, 113), 'NE PAS', 'R', 13, 'mm')
        ptext(im, (143, 126), 'TOUCHER', 'R', 13, 'mm')
        d.line([110, 110, 118, 116], fill=P['D'])
    elif t < st[3]:
        win_frame(im, (12, 70, 168, 220), 'Gravure')
        cd_disc(im, 90, 140, 34, snap(t, 15) * 9)
        if t > st[2]:
            for k in range(6):
                a = snap(t, 15) * 9 + k
                d.point((90 + int(math.cos(a) * (20 + k * 2)), 140 + int(math.sin(a) * (20 + k * 2))), fill=P['R'])
        pr = 0.2 + 0.5 * min(1, (t - st[1]) / (st[3] - st[1]))
        d.rectangle([22, 190, 158, 204], fill=P['W'], outline=P['D'])
        for i in range(0, int(134 * pr), 6):
            d.rectangle([24 + i, 192, 24 + i + 4, 202], fill=P['b'])
        ptext(im, (90, 182), f'{int(pr * 100)} %', 'N', 15, 'mm')
    elif t < st[5]:
        win_frame(im, (12, 70, 168, 220), 'Gravure')
        cd_disc(im, 60, 140, 26, snap(t, 15) * 9)
        if t <= st[4] + 0.4:
            ptext(im, (128, 100), 'TAMPON', 'N', 13, 'mm')
        lvl = 1.0
        if t > st[4] + 0.6:
            lvl = max(0.0, 1 - (t - st[4] - 0.6) / 1.4)
        d.rectangle([112, 108, 144, 206], fill=P['W'], outline=P['D'])
        hh = int(94 * lvl)
        d.rectangle([114, 204 - hh, 142, 204], fill=P['O'] if lvl > 0.3 else P['R'])
        if t > st[4] + 0.4:  # Paint s'ouvre par-dessus
            win_frame(im, (4, 40, 120, 150), 'Paint')
            d.rectangle([8, 56, 116, 146], fill=P['W'])
            for i, c in enumerate('KRYOBNGW'):
                d.rectangle([8 + i * 9, 138, 15 + i * 9, 145], fill=P[c])
            sprite(im, CURSOR, 60, 90)
        if t > st[4] + 2.0:
            win_frame(im, (20, 170, 160, 240), 'Erreur')
            d.ellipse([26, 190, 46, 210], fill=P['R'], outline=P['K'])
            ptext(im, (36, 200), 'X', 'W', 15, 'mm')
            ptext(im, (52, 192), 'Buffer', 'N', 15)
            ptext(im, (52, 208), 'underrun', 'R', 15)
    else:
        # dessous de verre
        d.rectangle([0, 220, SW, SH], fill=P['e'])
        d.line([0, 220, SW, 220], fill=P['E'])
        cd_disc(im, 90, 236, 40, 0.6)
        g = t - st[5]
        if g > 0.4 or True:
            gy = 150
            d.polygon([(64, gy), (116, gy), (110, 232), (70, 232)], fill=P['W'], outline=P['G'])
            d.polygon([(67, gy + 22), (113, gy + 22), (110, 228), (70, 228)], fill=P['R'])
            d.line([70, gy + 4, 74, 226], fill=P['W'])
        if t > st[6]:
            ptext(im, (90, 90), 'DESSOUS', 'Y', 26, 'mm', 'K')
            ptext(im, (90, 114), 'DE VERRE', 'Y', 26, 'mm', 'K')
    big = up(im)
    if t < st[1]:
        text_box(big, "Ce que l'ordi familial n'a jamais pardonné :", 260, 56)
    import render
    words, cur, s = render.caption_state(segs, t)
    if words:
        pix.caption(big, words, cur, 1560, [k.lower() for k in s.get('keys', ())])
    if st[4] + 2.0 <= t < st[4] + 2.5:
        big = shake_img(big, t, 18)
    return big


def T4_audio(segs):
    st = [s['st'] for s in segs]
    dur = segs[-1]['en'] + 0.9
    n = int(dur * SR)
    vo = np.zeros(n)
    w = wave.open('voT4.wav')
    v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    vo[:min(n, len(v))] = v[:n]
    fx = np.zeros(n)
    mu = np.zeros(n)
    place(fx, sfx.whoosh(), st[1] - 0.1, 0.4)
    spin = sfx.bp(np.random.default_rng(3).standard_normal(int((st[4] + 1.9 - st[1]) * SR)), 300, 1500) * 0.06
    place(fx, spin, st[1], 1.0)
    place(fx, sfx.pop(), st[4] + 0.4, 0.8)
    place(fx, sfx.boom(), st[4] + 2.0, 0.8)
    place(fx, sfx.blip(220, 0.4), st[4] + 2.0, 0.5)
    place(fx, sfx.click(), st[5] + 0.3, 0.7)
    bed = sfx.chiptune(st[4] + 1.9, bpm=104)
    place(mu, bed, 0, 0.3)
    place(mu, sfx.end_chord(57), st[6], 0.7)
    mu *= sfx.duck(vo, 0.6)
    return vo + fx * 0.8 + mu * 0.5, dur


# =====================================================================
# T5 — Top 5
# =====================================================================
T5_ITEMS = [
    ('5', "L'écran bleu"),
    ('4', 'Windows doit redémarrer'),
    ('3', 'La disquette illisible'),
    ('2', 'Le petit frère a effacé ta partie'),
    ('1', 'Maman lit ta conversation MSN'),
]
T5_T0, T5_STEP = 1.7, 2.3


def T5_icon(i, t):
    im = pixel_bg('N', 'b')
    d = pdraw(im)
    if i == 0:
        d.rectangle([20, 90, 160, 220], fill=P['b'], outline=P['W'])
        ptext(im, (90, 110), ' Windows ', 'b', 15, 'mm')
        d.rectangle([62, 102, 118, 118], fill=P['L'])
        ptext(im, (90, 110), 'Windows', 'b', 15, 'mm')
        for k in range(5):
            d.line([30, 135 + k * 14, 30 + [120, 100, 128, 80, 110][k], 135 + k * 14], fill=P['W'])
    elif i == 1:
        win_frame(im, (14, 100, 166, 210), 'Mise à jour')
        ptext(im, (90, 140), 'Windows doit', 'N', 16, 'mm')
        ptext(im, (90, 158), 'redémarrer.', 'N', 16, 'mm')
        d.rectangle([60, 180, 120, 198], fill=P['L'], outline=P['K'])
        ptext(im, (90, 189), 'OK', 'N', 15, 'mm')
    elif i == 2:
        d.rectangle([45, 90, 135, 180], fill=P['K'], outline=P['D'])
        d.rectangle([65, 90, 115, 122], fill=P['G'])
        d.rectangle([98, 95, 108, 118], fill=P['K'])
        d.rectangle([55, 135, 125, 176], fill=P['W'])
        ptext(im, (90, 150), 'EXPOSÉ', 'R', 15, 'mm')
        ptext(im, (90, 166), 'FINAL', 'R', 15, 'mm')
        if int(t * 4) % 2:
            d.line([40, 85, 140, 185], fill=P['R'], width=5)
            d.line([140, 85, 40, 185], fill=P['R'], width=5)
    elif i == 3:
        win_frame(im, (10, 100, 170, 214), 'Supprimer')
        ptext(im, (90, 136), 'Supprimer', 'N', 16, 'mm')
        ptext(im, (90, 154), '« MaPartie.sav » ?', 'R', 16, 'mm')
        d.rectangle([34, 178, 82, 198], fill=P['L'], outline=P['K'])
        ptext(im, (58, 188), 'OUI', 'N', 15, 'mm')
        d.rectangle([98, 178, 146, 198], fill=P['L'], outline=P['D'])
        ptext(im, (122, 188), 'NON', 'D', 15, 'mm')
        sprite(im, CURSOR, 60, 190)
    else:
        win_frame(im, (10, 120, 170, 240), 'Conversation')
        d.rectangle([16, 136, 164, 234], fill=P['W'])
        ptext(im, (22, 142), 'Thomas dit :', 'D', 13)
        ptext(im, (28, 156), 'tu viens samedi ?', 'K', 15)
        ptext(im, (22, 176), 'Toi :', 'D', 13)
        ptext(im, (28, 190), 'ui <3 <3', 'R', 15)
        # les yeux de maman
        for ex in (60, 120):
            d.ellipse([ex - 22, 54, ex + 22, 100], fill=P['W'], outline=P['K'])
            px = int(6 * math.sin(t * 3))
            d.ellipse([ex - 8 + px, 70, ex + 8 + px, 90], fill=P['K'])
    return im


def T5_frame(t):
    if t < T5_T0:
        im = pixel_bg('N', 'b')
        mascot(im, 70, 150, 'surprise')
        big = up(im)
        text_box(big, "Top 5 des pires moments sur l'ordi familial", 300, 72)
        return big
    i = min(4, int((t - T5_T0) / T5_STEP))
    lt = t - T5_T0 - i * T5_STEP
    big = up(T5_icon(i, t))
    d = ImageDraw.Draw(big)
    sc = min(1.0, 0.4 + lt / 0.15)
    f = F(int(200 * sc))
    num = '#' + T5_ITEMS[i][0]
    d.text((548, 218), num, fill=(0, 0, 0), font=f, anchor='mm')
    d.text((540, 210), num, fill=YEL if i < 4 else (255, 90, 80), font=f, anchor='mm')
    text_box(big, T5_ITEMS[i][1], 1560, 66)
    if i == 4 and lt < 0.5:
        big = shake_img(big, t, 16)
    return big


def T5_audio():
    dur = T5_T0 + 5 * T5_STEP + 0.4
    n = int(dur * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    place(fx, sfx.step_sfx(), 0.05, 0.6)
    for i in range(5):
        tt = T5_T0 + i * T5_STEP
        place(fx, sfx.whoosh(0.2), tt - 0.12, 0.5)
        place(fx, sfx.thump() if i < 4 else sfx.boom(), tt, 0.8)
    bed = sfx.chiptune(T5_T0 + 4 * T5_STEP, bpm=120)
    place(mu, bed, 0, 0.25)
    place(mu, sfx.end_chord(55), T5_T0 + 4 * T5_STEP + 0.4, 0.8)
    return fx + mu, dur


# =====================================================================
# T6 — Vrai ou faux
# =====================================================================
T6_Q, T6_R = 2.6, 5.8


def T6_frame(t):
    im = pixel_bg('N', 'b')
    d = pdraw(im)
    win_frame(im, (12, 30, 168, 296), 'Démineur')
    gx, gy, cs = 18, 48, 16
    for c in range(9):
        for r in range(15):
            x, y = gx + c * cs, gy + r * cs
            d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['D'])
            d.line([x, y, x + cs - 2, y], fill=P['W'])
            d.line([x, y, x, y + cs - 2], fill=P['W'])
    big = up(im)
    ov = Image.new('RGB', big.size, (10, 28, 77))
    big = Image.blend(big, ov, 0.35)
    text_box(big, 'Au Démineur, ton premier clic ne peut JAMAIS tomber sur une mine.', 330, 68, maxw=920)
    dd = ImageDraw.Draw(big)
    if T6_Q <= t < T6_R:
        text_box(big, 'VRAI ou FAUX ?', 900, 96, bg=YEL)
        p = (t - T6_Q) / (T6_R - T6_Q)
        dd.rounded_rectangle([140, 1160, 940, 1200], 20, fill=(255, 255, 255))
        dd.rounded_rectangle([140, 1160, 140 + int(800 * (1 - p)) + 1, 1200], 20, fill=(224, 67, 58))
    elif t >= T6_R:
        sc = min(1, (t - T6_R) / 0.12)
        f = F(int(200 * max(0.3, sc)))
        dd.text((548, 968), 'VRAI', fill=(0, 0, 0), font=f, anchor='mm')
        dd.text((540, 960), 'VRAI', fill=(99, 185, 91), font=f, anchor='mm')
        if t > T6_R + 0.5:
            text_box(big, "S'il y a une mine sous ton premier clic, le jeu la déplace en douce.", 1150, 54, maxw=900)
    return big


def T6_audio():
    dur = 10.5
    n = int(dur * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    place(fx, sfx.step_sfx(), 0.05, 0.6)
    place(fx, sfx.whoosh(0.2), T6_Q - 0.1, 0.5)
    for k in range(int((T6_R - T6_Q) / 0.5)):
        place(fx, tick(), T6_Q + k * 0.5, 0.9)
    place(fx, sfx.ding(), T6_R, 0.9)
    place(fx, sfx.thump(), T6_R, 0.7)
    tense = sfx.tri(sfx.NOTE(45), T6_R) * 0.25 * sfx.env(int(T6_R * SR), 0.05, 0.1)
    place(mu, tense, 0, 0.6)
    place(mu, sfx.end_chord(60), T6_R, 0.8)
    return fx + mu, dur


# =====================================================================
# T7 — Snake qui remplit l'écran (boucle)
# =====================================================================
GC, GR, GS = 18, 30, 10
T7_FILL = 7.4
T7_DUR = 8.4


def serp():
    path = []
    for r in range(GR):
        cols = range(GC) if r % 2 == 0 else range(GC - 1, -1, -1)
        for c in cols:
            path.append((c, r))
    return path


PATH = serp()


def T7_frame(t):
    im = pix.canvas(SW, SH, 'K')
    d = pdraw(im)
    oy = 10
    for r in range(GR):
        for c in range(GC):
            if (r + c) % 2 == 0:
                d.rectangle([c * GS, oy + r * GS, c * GS + GS - 1, oy + r * GS + GS - 1], fill=(10, 20, 14))
    if t < T7_FILL:
        e = (t / T7_FILL) ** 1.6
        L = max(4, int(e * len(PATH)))
        head = L - 1
        tail = 0
    else:
        L = len(PATH)
        head, tail = L - 1, 0
    for k in range(tail, min(L, len(PATH))):
        c, r = PATH[k]
        col = P['O'] if (head - k) % 6 else P['F']
        d.rectangle([c * GS + 1, oy + r * GS + 1, c * GS + GS - 2, oy + r * GS + GS - 2], fill=col)
    if t < T7_FILL:
        c, r = PATH[min(head, len(PATH) - 1)]
        d.rectangle([c * GS, oy + r * GS, c * GS + GS - 1, oy + r * GS + GS - 1], fill=P['Y'])
        nxt = min(len(PATH) - 1, head + 3)
        ac, ar = PATH[nxt]
        d.rectangle([ac * GS + 2, oy + ar * GS + 2, ac * GS + GS - 3, oy + ar * GS + GS - 3], fill=P['R'])
    big = up(im)
    dd = ImageDraw.Draw(big)
    sc = min(len(PATH), L) * 10
    dd.rounded_rectangle([700, 1820, 1050, 1900], 14, fill=(10, 20, 14))
    dd.text((1030, 1860), f'SCORE {sc:05d}', fill=(99, 185, 91), font=F(46), anchor='rm')
    if t < T7_FILL:
        text_box(big, "Attends qu'il remplisse tout l'écran.", 300, 64)
    else:
        g = t - T7_FILL
        if int(g * 8) % 2 == 0:
            text_box(big, 'PARFAIT.', 800, 140, bg=YEL)
    return big


def T7_audio():
    n = int(T7_DUR * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    last = 0
    for i in range(int(T7_FILL * 30)):
        t = i / 30
        L = int((t / T7_FILL) ** 1.6 * len(PATH))
        if L // 18 > last:
            last = L // 18
            place(fx, sfx.blip(440 * 2 ** ((last % 24) / 12), 0.05), t, 0.35)
    place(fx, sfx.ding(), T7_FILL, 0.9)
    bed = sfx.chiptune(T7_FILL, bpm=150, prog=((48, 'maj'), (52, 'min'), (53, 'maj'), (55, 'maj')))
    place(mu, bed, 0, 0.25)
    place(mu, sfx.end_chord(60), T7_FILL, 0.8)
    return fx + mu, T7_DUR


# =====================================================================
# T8 — Tu entendais ça / c'était ça
# =====================================================================
T8_SEG = 4.5
T8_ITEMS = [
    ('floppy', 'La tête de lecture de la disquette qui cherche ta piste.'),
    ('hdd', "Le bras du disque dur qui saute d'un bout de fichier à l'autre."),
    ('crt', "L'écran cathodique qui se démagnétise à l'allumage."),
]


def speaker_icon(im, t):
    d = pdraw(im)
    d.rectangle([62, 140, 82, 180], fill=P['W'])
    d.polygon([(82, 140), (110, 116), (110, 204), (82, 180)], fill=P['W'])
    for k in range(3):
        r = 20 + k * 14 + int(snap(t, 10) * 30) % 14
        d.arc([110 - r, 160 - r, 110 + r, 160 + r], -45, 45, fill=P['Y'])


def T8_illu(kind, lt):
    im = pixel_bg('N', 'b')
    d = pdraw(im)
    if kind == 'floppy':
        d.rectangle([20, 120, 160, 200], fill=P['L'], outline=P['D'])
        d.rectangle([40, 140, 140, 150], fill=P['K'])
        d.rectangle([30, 160, 150, 190], fill=P['K'])
        hx = 40 + int(abs(math.sin(snap(lt, 12) * 5)) * 90)
        d.rectangle([hx, 156, hx + 12, 194], fill=P['Y'])
        d.line([hx + 6, 156, hx + 6, 130], fill=P['Y'])
    elif kind == 'hdd':
        d.rectangle([20, 90, 160, 250], fill=P['G'], outline=P['D'])
        d.ellipse([34, 104, 146, 216], fill=P['L'], outline=P['D'])
        d.ellipse([84, 154, 96, 166], fill=P['D'])
        a = -1.2 + 0.7 * abs(math.sin(snap(lt, 15) * 7))
        bx, by = 140, 230
        d.line([bx, by, bx + int(math.cos(a + math.pi) * 80), by + int(math.sin(a + math.pi) * 80)], fill=P['K'], width=4)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=P['D'])
    else:
        d.rectangle([20, 100, 160, 210], fill=P['E'], outline=P['D'])
        d.rectangle([30, 110, 150, 196], fill=P['b'])
        wob = int(4 * math.sin(lt * 20) * max(0, 1 - lt))
        for k, c in enumerate(['R', 'O', 'B', 'Y']):
            d.rectangle([40 + k * 26 + wob * (k - 1), 120, 58 + k * 26 + wob * (k - 1), 186], fill=P[c])
        d.rectangle([70, 210, 110, 218], fill=P['e'], outline=P['D'])
    return im


def T8_frame(t):
    i = min(2, int(t / T8_SEG))
    lt = t - i * T8_SEG
    kind, expl = T8_ITEMS[i]
    if lt < 2.0:
        im = pix.canvas(SW, SH, 'K')
        speaker_icon(im, t)
        big = up(im)
        text_box(big, f'{i + 1}/3 — Tu entendais ça…', 320, 70)
        text_box(big, 'Monte le son', 1500, 48, bg=YEL) if i == 0 else None
    else:
        big = up(T8_illu(kind, lt - 2.0))
        text_box(big, "C'était ça :", 300, 80, bg=YEL)
        text_box(big, expl, 1540, 56, maxw=920)
    return big


def T8_audio():
    dur = 3 * T8_SEG + 0.3
    n = int(dur * SR)
    fx = np.zeros(n)
    place(fx, floppy_seek(1.8), 0.1, 1.0)
    place(fx, hdd_crunch(1.8), T8_SEG + 0.1, 1.0)
    place(fx, degauss(1.6), 2 * T8_SEG + 0.1, 1.0)
    for i in range(3):
        place(fx, sfx.whoosh(0.2), i * T8_SEG + 1.9, 0.45)
        place(fx, sfx.ding(), i * T8_SEG + 2.05, 0.35)
    mu = np.zeros(n)
    for i in range(3):
        s = i * T8_SEG + 2.0
        place(mu, sfx.chiptune(2.4, bpm=110), s, 0.18)
    return fx + mu, dur


# =====================================================================
REELS = {
    'T1': (T1_frame, T1_audio),
    'T2': (T2_frame, T2_audio),
    'T3': (T3_frame, T3_audio),
    'T5': (T5_frame, T5_audio),
    'T6': (T6_frame, T6_audio),
    'T7': (T7_frame, T7_audio),
    'T8': (T8_frame, T8_audio),
}


def get(name):
    if name == 'T4':
        segs = json.load(open('segT4.json'))
        return (lambda t: T4_frame(t, segs)), (lambda: T4_audio(segs))
    return REELS[name]


def write_wav(p, a):
    a = a / max(1e-6, np.abs(a).max()) * 0.95
    w = wave.open(p, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((a * 32767).astype(np.int16).tobytes())
    w.close()


def main(name, checks=None):
    fr0, au = get(name)

    def fr(tt):
        pix.DEFER.clear()
        return fr0(tt)
    audio, dur = au()
    if checks:
        for tt in checks:
            fr(tt).resize((360, 640)).save(f'tc_{name}_{tt:05.2f}.png')
        return
    write_wav(f'au_{name}.wav', audio)
    n = int(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', f'tv_{name}.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fr(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    p.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'tv_{name}.mp4', '-i', f'au_{name}.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', f'out/trial_{name}.mp4'], check=True)
    print(name, 'ok', round(dur, 2))


if __name__ == '__main__':
    nm = sys.argv[1]
    ch = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    main(nm, ch)
