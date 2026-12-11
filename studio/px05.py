"""Moteur des Reels pixel art (décembre 2026).

Un Reel = un « hook » écrit en haut dès l'image 0 + une suite de scènes pixel (180x320, agrandies x6)
avec une légende en bas, une musique chiptune et des bruitages, puis la carte de fin Desktop 2000.

    reel = dict(name='A1', hook='Tu sors de l'école en 2005', hl=('2005',), music=dict(bpm=120),
                scenes=[Scene(2.6, fn, 'légende', sfx=[(0.1, 'ding')]), ...])
    python3 px05.py A1            -> out/A1.mp4
    python3 px05.py A1 check      -> planche de contrôle out/check_A1.png
"""
import math, random, subprocess, sys, wave, importlib
import numpy as np
from PIL import Image, ImageDraw
import pix, sfx
from pix import P, pdraw, dither, mascot
from sfx import SR, place

FPS = 30
SW, SH, K = 180, 320, 6
NAVY, YEL = pix.NAVY, pix.YEL
XB = pix.INTER_XB

# couleurs en plus pour les scènes
P.update({
    'w': (150, 96, 52), 'k': (96, 60, 34), 'p': (240, 140, 170), 'o': (238, 138, 44),
    'S': (22, 26, 64), 's': (230, 186, 146), 'r': (150, 32, 36), 'v': (120, 72, 172),
    'y': (255, 238, 150), 'c': (250, 244, 228), 'g': (120, 132, 152), 'h': (60, 66, 84),
    'n': (200, 220, 240), 'm': (70, 40, 24), 'q': (40, 150, 120), 'x': (180, 40, 40),
})


def F(size):
    return pix.font(XB, size)


# ---------------------------------------------------------------- dessin bas niveau
class Px:
    """petit wrapper : r(x0,y0,x1,y1,'c'), etc. sur la toile 180x320."""

    def __init__(self, im):
        self.im = im
        self.d = pdraw(im)

    def r(self, x0, y0, x1, y1, c, o=None):
        self.d.rectangle([x0, y0, x1, y1], fill=P[c], outline=P[o] if o else None)

    def o(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], outline=P[c])

    def l(self, x0, y0, x1, y1, c):
        self.d.line([x0, y0, x1, y1], fill=P[c])

    def e(self, x0, y0, x1, y1, c, o=None):
        self.d.ellipse([x0, y0, x1, y1], fill=P[c], outline=P[o] if o else None)

    def pt(self, x, y, c):
        if 0 <= x < SW and 0 <= y < SH:
            self.im.putpixel((int(x), int(y)), P[c])

    def poly(self, pts, c, o=None):
        self.d.polygon(pts, fill=P[c], outline=P[o] if o else None)

    def grad(self, x0, y0, x1, y1, c1, c2):
        dither(self.im, (x0, y0, x1, y1), c1, c2, 'grad')

    def check(self, x0, y0, x1, y1, c1, c2):
        dither(self.im, (x0, y0, x1, y1), c1, c2, 'check')


def snap(t, f=12):
    return math.floor(t * f) / f


# ---------------------------------------------------------------- texte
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


def pill(big, text, y, size=64, fg=(255, 255, 255), bg=NAVY, hl=(), anchor='top', maxw=920, hlcol=YEL, outline=None):
    """texte en pilules arrondies, mots de hl en jaune."""
    d = ImageDraw.Draw(big)
    f = F(size)
    lines = []
    for part in text.split('\n'):
        lines += wrap(d, part, f, maxw)
    lh = int(size * 1.24)
    h = lh * len(lines)
    y0 = y if anchor == 'top' else (y - h // 2 if anchor == 'mid' else y - h)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        yy = y0 + i * lh
        if outline:
            d.rounded_rectangle([540 - w / 2 - 34, yy - 16, 540 + w / 2 + 34, yy + lh + 10], 24, fill=outline)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        yy = y0 + i * lh
        d.rounded_rectangle([540 - w / 2 - 28, yy - 10, 540 + w / 2 + 28, yy + lh + 4], 20, fill=bg)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = 540 - w / 2
        yy = y0 + i * lh
        for word in ln.split(' '):
            key = word.strip('.,!?«»:;…').lower()
            col = hlcol if key in hl else fg
            d.text((x, yy + lh / 2 - 3), word, fill=col, font=f, anchor='lm')
            x += d.textlength(word + ' ', font=f)
    return y0 + h


def label(big, text, x, y, size=40, fg=NAVY, bg=YEL, anchor='mm'):
    """étiquette pleine résolution posée sur la scène (coordonnées basse résolution)."""
    size = int(size * 1.3)
    d = ImageDraw.Draw(big)
    f = F(size)
    w = d.textlength(text, font=f)
    cx, cy = x * K, y * K
    d.rounded_rectangle([cx - w / 2 - 18, cy - size * 0.75, cx + w / 2 + 18, cy + size * 0.75], 14, fill=bg)
    d.text((cx, cy), text, fill=fg, font=f, anchor='mm')


# ---------------------------------------------------------------- scènes
class Scene:
    def __init__(self, dur, draw, cap='', sfx=(), hl=(), big=None, capy=1470):
        self.dur, self.draw, self.cap, self.sfx, self.hl, self.big, self.capy = dur, draw, cap, list(sfx), hl, big, capy


def end_card(px, lt):
    px.grad(0, 0, SW, SH, 'B', 'b')
    for i in range(14):  # étoiles / pixels qui scintillent
        rr = random.Random(i)
        x, y = rr.randint(4, SW - 4), rr.randint(4, 200)
        if (lt * 3 + i) % 2 < 1.4:
            px.pt(x, y, 'n')
    px.e(-60, 250, 240, 420, 'O')
    px.grad(0, 280, SW, SH, 'O', 'F')
    yy = 96 + (0 if lt > 0.2 else int(20 - lt / 0.2 * 20))
    blink = (lt % 1.5) > 1.35
    pose = 'wink' if 0.5 < lt < 0.9 else 'neutral'
    big_m = Image.new('RGB', (44, 44), P['B'])
    m = pix.canvas(44, 44, 'B')
    dither(m, (0, 0, 44, 44), 'B', 'b', 'grad')
    mascot(m, 2, 2, pose, blink)
    m2 = m.resize((88, 88), Image.NEAREST)
    mask = Image.new('L', (88, 88), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([4, 4, 82, 82], fill=255)
    px.im.paste(m2, (46, yy), mask)


def end_big(big, lt):
    d = ImageDraw.Draw(big)
    f = F(104)
    for dx, dy in ((6, 6),):
        d.text((540 + dx, 1180 + dy), 'Desktop 2000', fill=NAVY, font=f, anchor='mm')
    d.text((540, 1180), 'Desktop 2000', fill=(255, 255, 255), font=f, anchor='mm')
    pill(big, 'desktop2000.com', 1300, 62, fg=(255, 255, 255), bg=(224, 67, 58))
    pill(big, 'Ton PC de 2005, gratuit, dans ton navigateur', 1440, 44, fg=NAVY, bg=(255, 255, 255))


END = Scene(1.8, end_card, '', sfx=[(0.0, 'chord')], big=end_big)


# ---------------------------------------------------------------- sons
def S(name):
    tr = importlib.import_module('trials')
    table = {
        'click': lambda: sfx.click() * 0.7, 'pop': sfx.pop, 'ding': sfx.ding, 'boom': sfx.boom,
        'thump': sfx.thump, 'whoosh': lambda: sfx.whoosh(0.25), 'blip': lambda: sfx.blip(880, 0.08),
        'blip_lo': lambda: sfx.blip(330, 0.1), 'step': sfx.step_sfx, 'flick': sfx.card_flick,
        'msn': tr.msn_ding, 'boot': tr.startup_chord, 'tick': tr.tick, 'key': tr.keyclick,
        'degauss': lambda: tr.degauss(1.0), 'hdd': lambda: tr.hdd_crunch(1.2),
        'chord': lambda: sfx.end_chord(60), 'win': lambda: sfx.end_chord(67),
        'dial': lambda: sfx.dtmf('0145'), 'screech': lambda: sfx.screech(0.8),
    }
    if name in table:
        return table[name]()
    return getattr(sys.modules['__main__'], 'SFX_' + name)()


def bell(d=1.2):
    """sonnerie d'école (électrique)."""
    t = sfx.t_(d)
    x = np.sign(np.sin(2 * np.pi * 22 * t)) * np.sin(2 * np.pi * 1800 * t) * 0.35
    x += sfx.rng.standard_normal(len(t)) * 0.04
    return x * sfx.env(len(t), 0.01, 0.1)


def ringtone(d=1.6, notes=(76, 79, 84, 79, 76, 72)):
    """sonnerie polyphonique de portable."""
    out = []
    for m in notes * 4:
        out.append(sfx.sq(440 * 2 ** ((m - 69) / 12), 0.11, 0.5) * 0.25 * sfx.env(int(0.11 * SR), 0.003, 0.03))
        out.append(np.zeros(int(0.02 * SR)))
    x = np.concatenate(out)
    return x[:int(d * SR)]


def phone_ring(d=1.4):
    t = sfx.t_(d)
    on = ((t % 0.5) < 0.38).astype(float)
    x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * 0.2 * np.sign(np.sin(2 * np.pi * 20 * t)) * on
    return x


def gsm_buzz(d=1.6):
    """le fameux « dit-dit-dit dididit » des enceintes avant un appel."""
    t = sfx.t_(d)
    burst = ((t * 217) % 1 < 0.13).astype(float)
    env = np.zeros_like(t)
    pat = [(0.0, 0.18), (0.32, 0.5), (0.62, 0.68), (0.74, 0.8), (0.86, 0.92), (1.05, 1.5)]
    for a, b in pat:
        env[(t >= a) & (t < b)] = 1
    x = burst * env
    x = sfx.bp(x - x.mean(), 120, 4000) * 2.5
    return x


SND_EXTRA = {'bell': bell, 'ring': ringtone, 'phone': phone_ring, 'gsm': gsm_buzz}


def snd(name):
    if name in SND_EXTRA:
        return SND_EXTRA[name]()
    return S(name)


# ---------------------------------------------------------------- montage
def timeline(reel):
    sc = list(reel['scenes']) + ([END] if reel.get('end', True) else [])
    t, out = 0.0, []
    for s in sc:
        out.append((t, s))
        t += s.dur
    return out, t


def frame(reel, tl, total, t):
    cur = tl[0]
    for st, s in tl:
        if t >= st:
            cur = (st, s)
    st, s = cur
    lt = t - st
    im = pix.canvas(SW, SH, 'N')
    px = Px(im)
    s.draw(px, lt)
    # fondu pixel à l'entrée de chaque scène
    if st > 0 and lt < 0.16:
        prev = [x for x in tl if x[0] < st][-1]
        pim = pix.canvas(SW, SH, 'N')
        prev[1].draw(Px(pim), prev[1].dur - 0.01)
        rr = random.Random(int(st * 100))
        cells = [(x, y) for x in range(0, SW, 10) for y in range(0, SH, 10)]
        rr.shuffle(cells)
        keep = cells[int(len(cells) * lt / 0.16):]
        for (x, y) in keep:
            im.paste(pim.crop((x, y, x + 10, y + 10)), (x, y))
    big = im.resize((SW * K, SH * K), Image.NEAREST)
    if s.big:
        s.big(big, lt)
    is_end = s is END
    if not is_end:
        hook_y = reel.get('hook_y', 150)
        pill(big, reel['hook'], hook_y, reel.get('hook_size', 66), hl=reel.get('hl', ()), outline=(255, 255, 255))
        if s.cap:
            pill(big, s.cap, s.capy, reel.get('cap_size', 58), fg=NAVY, bg=(255, 255, 255), hl=s.hl, hlcol=(214, 60, 40))
        if reel.get('dots'):
            n = len(reel['scenes'])
            i = [x[1] for x in tl].index(s)
            d = ImageDraw.Draw(big)
            for j in range(n):
                cx = 540 + (j - (n - 1) / 2) * 34
                d.ellipse([cx - 9, 1805 - 9, cx + 9, 1805 + 9], fill=YEL if j <= i else (255, 255, 255), outline=NAVY, width=3)
    return big


SILENT = __import__('os').environ.get('SILENT') == '1'  # 11/12 : aucun son généré par code
NOMUSIC = SILENT or __import__('os').environ.get('NOMUSIC') == '1'  # 08/12 : Alexis ne veut plus de musique synthé


def audio(reel, tl, total):
    n = int((total + 0.3) * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    for st, s in tl:
        if st > 0:
            place(fx, sfx.whoosh(0.16), st - 0.04, 0.25)
        for (tt, nm, *g) in [(x if len(x) == 3 else (*x, 0.8)) for x in s.sfx]:
            place(fx, snd(nm), st + tt, g[0])
    m = None if NOMUSIC else reel.get('music', {})
    if m is not None:
        end_t = tl[-1][0] if reel.get('end', True) else total
        bed = sfx.chiptune(end_t, **m)
        k = int(0.25 * SR)
        bed[-k:] *= np.linspace(1, 0, k)
        place(mu, bed, 0, reel.get('music_gain', 0.2))
    out = fx + mu
    if SILENT:
        return np.zeros(n), total
    return out / max(1e-6, np.abs(out).max()) * (0.5 if NOMUSIC else 0.95), total


def render(reel, check=False):
    tl, total = timeline(reel)
    name = reel['name']
    if check:
        ts = []
        for st, s in tl:
            ts += [st + 0.02, st + s.dur * 0.6]
        ims = [frame(reel, tl, total, t).resize((216, 384)) for t in ts]
        sheet = Image.new('RGB', (216 * min(8, len(ims)), 384 * math.ceil(len(ims) / 8)), (0, 0, 0))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 8) * 216, (i // 8) * 384))
        sheet.save(f'out/check_{name}.png')
        print('check', name, round(total, 2))
        return
    a, _ = audio(reel, tl, total)
    w = wave.open(f'/tmp/pxa_{name}.wav', 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SW*K}x{SH*K}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                          f'/tmp/pxv_{name}.mp4'], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        p.stdin.write(frame(reel, tl, total, i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'/tmp/pxv_{name}.mp4', '-i', f'/tmp/pxa_{name}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'volume=1.0' if NOMUSIC else 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', f'out/{name}.mp4'], check=True)
    print('ok', name, round(total, 2))


def main(reels):
    import os
    os.makedirs('out', exist_ok=True)
    names = sys.argv[1].split(',') if len(sys.argv) > 1 else list(reels)
    chk = len(sys.argv) > 2 and sys.argv[2] == 'check'
    for nm in names:
        render(reels[nm], chk)


KEY = (1, 2, 3)


def zoom(px, fn, w, h, x, y, k, *a):
    """dessine fn(Px, *a) sur une petite toile w x h puis la colle agrandie k fois en (x, y)."""
    P['_'] = KEY
    tmp = Image.new('RGB', (w, h), KEY)
    fn(Px(tmp), *a)
    big = tmp.resize((w * k, h * k), Image.NEAREST)
    mask = Image.eval(Image.frombytes('L', big.size, bytes(255 if p != KEY else 0 for p in big.getdata())), lambda v: v)
    px.im.paste(big, (x, y), mask)
