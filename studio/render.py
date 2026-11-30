"""Rend les reels pixel art A (modem) et B (Solitaire)."""
import sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw
import pix
from pix import P, pdraw, sprite, dither, ptext, card, CW, CH, CURSOR, FLAG, mascot, win_frame
import sfx

FPS = 30
SW, SH, K = 160, 200, 5          # petite toile de la carte, facteur entier
CX, CY = (1080 - SW * K) // 2, 360
BG = pix.ui_background()
END_LEN = 1.15


def snap(t, fps=12):
    return math.floor(t * fps) / fps


# ---------------- légendes ----------------
def chunks_for(seg):
    out, cur = [], []
    for w in seg['words']:
        if cur and (len(' '.join(x[0] for x in cur + [w])) > 22 or len(cur) >= 4):
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def caption_state(segs, t):
    allc = []
    for si, s in enumerate(segs):
        for c in chunks_for(s):
            allc.append((c, s))
    if t < allc[0][0][0][1]:
        c, s = allc[0]
        return [w[0] for w in c], -1, s
    for i, (c, s) in enumerate(allc):
        st = c[0][1]
        nxt = allc[i + 1][0][0][1] if i + 1 < len(allc) else 1e9
        end = min(nxt, c[-1][2] + 0.6)
        if st <= t < end:
            cur = max([j for j, w in enumerate(c) if w[1] <= t], default=0)
            return [w[0] for w in c], cur, s
    return None, -1, None


# ---------------- transition ----------------
def reveal(img, lt, dur=0.22):
    if lt >= dur:
        return img
    rows = int((lt / dur) * SH) // 4 * 4
    out = Image.new('RGB', (SW, SH), P['N'])
    out.paste(img.crop((0, 0, SW, rows)), (0, 0))
    d = pdraw(out)
    d.line([0, rows, SW, rows], fill=P['C'])
    d.line([0, rows + 1, SW, rows + 1], fill=P['W'])
    return out


# ================= REEL A : MODEM =================
def modem(im, x, y, leds_on=(1, 1, 1, 0, 1), talk=False):
    d = pdraw(im)
    d.rectangle([x, y, x + 56, y + 18], fill=P['L'], outline=P['D'])
    d.line([x + 1, y + 1, x + 55, y + 1], fill=P['W'])
    d.rectangle([x + 2, y + 12, x + 54, y + 16], fill=P['G'])
    for i, on in enumerate(leds_on):
        d.rectangle([x + 6 + i * 7, y + 5, x + 8 + i * 7, y + 7], fill=P['R'] if on and i == 3 else (P['O'] if on else P['D']))
    ptext(im, (x + 42, y + 3), '56K', 'N', 11)
    d.rectangle([x + 4, y + 19, x + 8, y + 21], fill=P['D'])
    d.rectangle([x + 48, y + 19, x + 52, y + 21], fill=P['D'])


def wave_arcs(im, cx, cy, ph, side=1, col='Y', n=3):
    d = pdraw(im)
    for i in range(n):
        r = 8 + i * 7 + int(ph * 7) % 7
        bb = [cx - r, cy - r, cx + r, cy + r]
        if side > 0:
            d.arc(bb, -40, 40, fill=P[col])
        else:
            d.arc(bb, 140, 220, fill=P[col])


def bubble(im, x, y, w, h, tail_left=True):
    d = pdraw(im)
    d.rectangle([x, y, x + w, y + h], fill=P['W'], outline=P['K'])
    tx = x + 6 if tail_left else x + w - 8
    d.polygon([(tx, y + h), (tx + 4, y + h), (tx + (-2 if tail_left else 6), y + h + 5)], fill=P['W'], outline=P['K'])
    d.line([tx + 1, y + h, tx + 3, y + h], fill=P['W'])


def squiggle(im, x, y, w, ph, col='N'):
    px = im.load()
    for i in range(w):
        yy = y + int(round(2.5 * math.sin((i + ph * 20) * 0.7) * math.sin(i * 0.23 + ph * 3)))
        px[x + i, yy] = P[col]


def desk_bg(im):
    dither(im, (0, 0, SW, SH), 'N', 'b', 'grad')
    d = pdraw(im)
    d.rectangle([0, 150, SW, SH], fill=P['e'])
    d.line([0, 150, SW, 150], fill=P['E'])
    dither(im, (0, 170, SW, SH), 'e', 'D', 'sparse')


def A_hook(t, lt):
    im = pix.canvas(SW, SH)
    desk_bg(im)
    ta = snap(t, 15)
    if t < 0.95:  # le modem hurle
        sh = random.Random(int(ta * 15)).randint(-2, 2)
        modem(im, 52 + sh, 120 + random.Random(int(ta * 15) + 9).randint(-1, 1), leds_on=[int(ta * 15 + i) % 2 for i in range(5)])
        wave_arcs(im, 52 + 56 + sh, 129, ta * 3, 1, 'Y', 4)
        wave_arcs(im, 52 + sh, 129, ta * 3, -1, 'Y', 4)
        ptext(im, (80, 40), 'KRRRSHHH', 'Y', 22, 'mm', 'K')
        ptext(im, (80, 62), 'IIIIIIII!', 'R', 18, 'mm', 'K')
    else:  # deux modems se parlent
        modem(im, 6, 126, leds_on=[1, 1, int(ta * 6) % 2, 0, 1])
        modem(im, 98, 126, leds_on=[1, int(ta * 6 + 1) % 2, 1, 0, 1])
        k = int((t - 0.95) / 0.45)
        if k % 2 == 0:
            bubble(im, 8, 92, 58, 22, True)
            squiggle(im, 13, 103, 48, ta)
        else:
            bubble(im, 94, 92, 58, 22, False)
            squiggle(im, 99, 103, 48, ta, 'R')
        ptext(im, (80, 34), '?!', 'Y', 26, 'mm', 'K') if t < 3.0 else ptext(im, (80, 34), 'TRADUCTION', 'Y', 20, 'mm', 'K')
    return im


KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
NUMBER = '0860123456'


def A_dial(t, lt, t_dial):
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'N', 'b', 'sparse')
    d = pdraw(im)
    # écran du numéro
    d.rectangle([20, 14, 140, 40], fill=P['K'], outline=P['G'])
    k = int((t - t_dial) / 0.14) if t >= t_dial else -1
    typed = NUMBER[:max(0, min(len(NUMBER), k + 1))]
    ptext(im, (26, 18), typed + ('_' if int(t * 4) % 2 else ''), 'O', 22)
    active = NUMBER[k] if 0 <= k < len(NUMBER) and (t - t_dial) % 0.14 < 0.09 else None
    for i, key in enumerate(KEYS):
        cx, cy = 24 + (i % 3) * 40, 54 + (i // 3) * 34
        on = key == active
        d.rectangle([cx, cy, cx + 32, cy + 26], fill=P['Y'] if on else P['L'], outline=P['D'])
        if not on:
            d.line([cx + 1, cy + 1, cx + 31, cy + 1], fill=P['W'])
            d.line([cx + 1, cy + 25, cx + 31, cy + 25], fill=P['G'])
        ptext(im, (cx + 16, cy + 13), key, 'N', 22, 'mm')
    return im


def scope_bg(im):
    im.paste(P['K'], (0, 0, SW, SH))
    d = pdraw(im)
    d.rectangle([8, 30, 152, 170], fill=(6, 40, 22), outline=P['F'])
    for x in range(8, 153, 18):
        for y in range(30, 171, 2):
            im.putpixel((x, y), P['f'])
    for y in range(30, 171, 20):
        for x in range(8, 153, 2):
            im.putpixel((x, y), P['f'])


def A_whistle(t, lt):
    im = pix.canvas(SW, SH)
    scope_bg(im)
    ta = snap(t, 15)
    ph = math.pi if int(t / 0.45) % 2 else 0
    flip_flash = (t % 0.45) < 0.07
    px = im.load()
    prev = None
    for x in range(10, 151):
        y = int(100 + 30 * math.sin((x - 10) * 0.32 + ta * 12 + ph))
        if prev is not None:
            for yy in range(min(prev, y), max(prev, y) + 1):
                px[x, yy] = P['O']
        px[x, y] = P['W'] if flip_flash else P['O']
        prev = y
    ptext(im, (80, 16), '2100 HZ', 'Y', 22, 'mm')
    if lt > 1.2:
        ptext(im, (80, 186), 'ANTI-ÉCHO : OFF', 'R' if int(t * 4) % 2 else 'W', 15, 'mm')
    return im


def A_probe(t, lt):
    im = pix.canvas(SW, SH)
    scope_bg(im)
    d = pdraw(im)
    ta = snap(t, 12)
    n = 16
    sweep = int(min(1, lt / 1.6) * n)
    r = random.Random(int(ta * 12))
    for i in range(n):
        x0 = 12 + i * 9
        if i <= sweep:
            h = int(18 + 90 * (0.85 - 0.5 * abs(i - 8) / 8) * (0.7 + 0.3 * r.random()))
            d.rectangle([x0, 168 - h, x0 + 6, 168], fill=P['O'] if i != sweep else P['Y'])
            d.rectangle([x0, 168 - h, x0 + 6, 168 - h + 2], fill=P['C'])
        else:
            d.rectangle([x0, 164, x0 + 6, 168], fill=P['f'])
    ptext(im, (80, 16), 'SONDAGE', 'Y', 22, 'mm')
    ptext(im, (80, 186), '150 HZ  ...  3750 HZ', 'G', 13, 'mm')
    return im


def phone(im, x, y, lift=0.0, wob=0):
    d = pdraw(im)
    d.polygon([(x + 6, y), (x + 54, y), (x + 60, y + 26), (x, y + 26)], fill=P['E'], outline=P['D'])
    d.rectangle([x + 18, y + 6, x + 42, y + 20], fill=P['e'], outline=P['D'])
    for i in range(3):
        for j in range(2):
            d.rectangle([x + 21 + i * 7, y + 9 + j * 6, x + 24 + i * 7, y + 11 + j * 6], fill=P['L'])
    hy = y - 6 - int(lift * 34)
    hx = x + 2 + wob
    d.rectangle([hx, hy, hx + 56, hy + 6], fill=P['E'], outline=P['D'])
    d.rectangle([hx - 2, hy + 2, hx + 8, hy + 10], fill=P['E'], outline=P['D'])
    d.rectangle([hx + 48, hy + 2, hx + 58, hy + 10], fill=P['E'], outline=P['D'])
    # cordon
    pts = [(x + 4, y + 20)] + [(x - 6 + int(3 * math.sin(k)), y + 20 - k * ((y + 20 - hy - 8) / 8)) for k in range(1, 9)]
    d.line(pts, fill=P['D'])


def A_payoff(t, lt, s_cut, s_hang):
    im = pix.canvas(SW, SH)
    if t < s_cut:  # connecté, silence
        dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
        win_frame(im, (12, 50, 148, 130), 'Connexion')
        d = pdraw(im)
        # globe
        d.ellipse([22, 70, 52, 100], fill=P['B'], outline=P['N'])
        d.polygon([(30, 76), (40, 74), (44, 84), (34, 92), (28, 86)], fill=P['O'])
        d.line([22, 85, 52, 85], fill=P['C'])
        ptext(im, (60, 72), 'Connecté', 'N', 18)
        ptext(im, (60, 90), '56 000 bps', 'D', 15)
        if lt > 0.25:
            d.rectangle([60, 110, 140, 122], fill=P['L'], outline=P['D'])
            w = int(min(1, (lt - 0.25) / 0.6) * 78)
            for i in range(0, w, 6):
                d.rectangle([61 + i, 111, 61 + min(i + 4, 78), 121], fill=P['b'])
        modem(im, 52, 156, leds_on=[1, 1, 1, 0, 1])
    elif t < s_hang:  # ça coupe
        dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
        g = t - s_cut
        r = random.Random(int(snap(t, 15) * 15))
        win_frame(im, (12, 50, 148, 130), 'Erreur', active=True)
        d = pdraw(im)
        d.ellipse([20, 72, 46, 98], fill=P['R'], outline=P['K'])
        ptext(im, (33, 85), 'X', 'W', 22, 'mm')
        ptext(im, (54, 72), 'Connexion', 'N', 16)
        ptext(im, (54, 88), 'perdue.', 'R', 18)
        modem(im, 52, 156, leds_on=[1, 0, 0, 1, 0])
        if g < 0.3:  # glitch
            for _ in range(10):
                y = r.randint(0, SH - 4)
                strip = im.crop((0, y, SW, y + 4))
                im.paste(strip, (r.randint(-12, 12), y))
    else:
        desk_bg(im)
        g = t - s_hang
        lift = min(1, g / 0.35)
        wob = int(2 * math.sin(g * 18)) if g < 1.2 else 0
        phone(im, 50, 128, lift, wob)
        if g > 0.35:
            bubble(im, 30, 30, 100, 40, False)
            ptext(im, (80, 42), 'MAMAN !!', 'R', 22, 'mm')
            ptext(im, (80, 60), 'JE SUIS SUR INTERNET', 'N', 11, 'mm')
    return im


# ================= REEL B : SOLITAIRE =================
class Cascade:
    def __init__(self):
        self.im = pix.canvas(SW, SH)
        felt(self.im)
        self.cards = []
        self.last_spawn = -1
        self.k = 0
        self.steps = 0
        self.r = random.Random(3)
        self.seq = [('A', 'h'), ('K', 's'), ('Q', 'd'), ('J', 'c'), ('9', 'h'), ('8', 's'), ('7', 'd'), ('A', 's'), ('K', 'h'), ('Q', 'c'), ('J', 'd'), ('9', 's')]

    def step(self, t):
        target = int(t * 18)
        while self.steps < target:
            self.steps += 1
            st = self.steps / 18
            if st - self.last_spawn > 0.42:
                self.last_spawn = st
                col = self.k % 4
                rk, su = self.seq[self.k % len(self.seq)]
                vx = self.r.choice([-1, 1]) * self.r.uniform(2.0, 4.0)
                self.cards.append(dict(x=60 + col * 22, y=8.0, vx=vx, vy=self.r.uniform(-2, 0), rk=rk, su=su))
                self.k += 1
            for c in self.cards:
                c['vy'] += 0.9
                c['x'] += c['vx']
                c['y'] += c['vy']
                if c['y'] > SH - CH:
                    c['y'] = SH - CH
                    c['vy'] *= -0.78
                if -CW < c['x'] < SW:
                    card(self.im, int(c['x']), int(c['y']), c['rk'], c['su'])
        out = self.im.copy()
        # fondations en haut
        for i in range(4):
            card(out, 60 + i * 22, 8, 'K', 'hsdc'[i])
        return out


def felt(im):
    dither(im, (0, 0, SW, SH), 'f', 'F', 'grad')


def mouse_sprite(im, x, y):
    d = pdraw(im)
    d.rounded_rectangle([x, y, x + 32, y + 46], 10, fill=P['E'], outline=P['D'])
    d.line([x + 16, y + 1, x + 16, y + 16], fill=P['D'])
    d.line([x + 2, y + 16, x + 30, y + 16], fill=P['D'])
    d.line([x + 3, y + 18, x + 3, y + 40], fill=P['W'])
    d.line([x + 29, y + 20, x + 29, y + 42], fill=P['e'])
    d.line([x + 16, y, x + 16, y - 8], fill=P['D'])
    d.line([(x + 16, y - 8), (x + 20, y - 16), (x + 14, y - 24), (x + 18, y - 34)], fill=P['D'])


def B_mouse(t, lt):
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
    ta = snap(t, 12)
    mouse_sprite(im, 64, 120)
    ptext(im, (80, 108), '?', 'Y', 26, 'mm', 'K') if int(ta * 3) % 2 else None
    # curseur qui erre
    r = random.Random(int(ta * 3))
    cx = int(80 + 50 * math.sin(ta * 2.3) + 10 * math.sin(ta * 7))
    cy = int(55 + 30 * math.sin(ta * 1.7 + 1) + 8 * math.cos(ta * 6))
    # bouton « OK » raté
    d = pdraw(im)
    d.rectangle([60, 40, 100, 56], fill=P['L'], outline=P['K'])
    d.line([61, 41, 99, 41], fill=P['W'])
    ptext(im, (80, 48), 'OK', 'N', 15, 'mm')
    sprite(im, CURSOR, cx, cy)
    for i in range(3):
        if int(ta * 2 + i) % 3 == 0:
            ptext(im, (20 + i * 55, 20 + (i % 2) * 70), '?', 'W', 18, 'mm', 'N')
    return im


def tableau(im, y0=40, skip=None):
    for c in range(7):
        for j in range(c + 1):
            if (c, j) == skip:
                continue
            if j < c:
                card(im, 6 + c * 22, y0 + j * 6, back=True)
            else:
                card(im, 6 + c * 22, y0 + j * 6, '9KQ7J8A'[c], 'hsdcdhs'[c])


def B_drag(t, lt):
    im = pix.canvas(SW, SH)
    felt(im)
    for i in range(4):
        card(im, 72 + i * 22, 8, 'A', 'hsdc'[i]) if i < 2 else pdraw(im).rectangle([72 + i * 22, 8, 72 + i * 22 + CW - 1, 8 + CH - 1], outline=P['O'])
    card(im, 6, 8, back=True)
    card(im, 28, 8, '8', 'c')
    tableau(im, 40, skip=(4, 4))
    # 8 de carreau (col 5) -> sur le 9 de cœur? on déplace J♦ (col 4) vers Q♠ (col 2)
    p = max(0.0, min(1.0, (lt - 0.3) / 1.0))
    e = p * p * (3 - 2 * p)
    sx, sy = 6 + 4 * 22, 40 + 4 * 6
    ex, ey = 6 + 2 * 22, 40 + 2 * 6 + 12
    x = int(sx + (ex - sx) * e)
    y = int(sy + (ey - sy) * e - 40 * math.sin(math.pi * e))
    d = pdraw(im)
    if p < 1:
        d.rectangle([sx, sy, sx + CW - 1, sy + CH - 1], outline=P['Y'])
    if p > 0.6:
        d.rectangle([ex - 1, ey - 1, ex + CW, ey + CH], outline=P['Y'])
    card(im, x, y, 'J', 'd')
    sprite(im, CURSOR, x + 8, y + 10)
    if p >= 1 and int(t * 6) % 2:
        ptext(im, (80, 168), 'GLISSER-DÉPOSER', 'Y', 18, 'mm', 'K')
    return im


def B_mines(t, lt):
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
    win_frame(im, (18, 30, 142, 172), 'Démineur')
    d = pdraw(im)
    gx, gy, cs = 24, 50, 14
    flags = [(1, 2), (5, 1), (3, 5), (6, 6), (2, 7)]
    opened = {(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1), (4, 0)}
    nums = {(1, 1): '1', (2, 1): '2', (3, 1): '1', (4, 0): '1'}
    shown = int(max(0, lt - 0.2) / 0.35)
    for i in range(8):
        for j in range(8):
            x, y = gx + i * cs, gy + j * 15 // 1 if False else gy + j * cs
            if (i, j) in opened:
                d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['G'])
                if (i, j) in nums:
                    ptext(im, (x + 7, y + 7), nums[(i, j)], 'b' if nums[(i, j)] == '1' else 'F', 15, 'mm')
            else:
                d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=P['L'], outline=P['D'])
                d.line([x, y, x + cs - 2, y], fill=P['W'])
                d.line([x, y, x, y + cs - 2], fill=P['W'])
    cur = None
    for k, (i, j) in enumerate(flags[:shown]):
        sprite(im, FLAG, gx + i * cs + 3, gy + j * cs + 3)
        cur = (i, j)
    tgt = flags[min(shown, len(flags) - 1)]
    sprite(im, CURSOR, gx + tgt[0] * cs + 8, gy + tgt[1] * cs + 8)
    # mini souris clic droit
    mx, my = 128, 150
    d.rounded_rectangle([mx, my, mx + 22, my + 30], 6, fill=P['E'], outline=P['D'])
    d.line([mx + 11, my + 1, mx + 11, my + 10], fill=P['D'])
    d.line([mx + 1, my + 10, mx + 21, my + 10], fill=P['D'])
    if (lt - 0.2) % 0.35 < 0.12:
        d.rectangle([mx + 12, my + 2, mx + 20, my + 9], fill=P['R'])
    return im


def crt(im, x, y, w, h):
    d = pdraw(im)
    d.rectangle([x, y, x + w, y + h], fill=P['E'], outline=P['D'])
    d.line([x + 1, y + 1, x + w - 1, y + 1], fill=P['W'])
    d.rectangle([x + 5, y + 5, x + w - 5, y + h - 9], fill=P['f'], outline=P['D'])
    dither(im, (x + 6, y + 6, x + w - 5, y + h - 9), 'f', 'F', 'grad')
    d.rectangle([x + w // 2 - 10, y + h, x + w // 2 + 10, y + h + 5], fill=P['e'], outline=P['D'])
    d.rectangle([x + w // 2 - 22, y + h + 6, x + w // 2 + 22, y + h + 10], fill=P['E'], outline=P['D'])


def stamp_img():
    s = Image.new('RGBA', (74, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.fontmode = '1'
    d.rectangle([1, 1, 72, 28], outline=P['R'])
    d.rectangle([3, 3, 70, 26], outline=P['R'])
    d.text((37, 15), 'VIRÉ', fill=P['R'], font=pix.font(pix.JERSEY, 26), anchor='mm')
    return s.rotate(-14, resample=Image.NEAREST, expand=True)


STAMP = None


def B_payoff(t, lt, s_ny, s_crime):
    global STAMP
    im = pix.canvas(SW, SH)
    if t < s_crime:
        # bureau d'open space
        dither(im, (0, 0, SW, SH), 'G', 'L', 'grad')
        d = pdraw(im)
        d.rectangle([0, 140, SW, SH], fill=P['e'])
        d.line([0, 140, SW, 140], fill=P['E'])
        crt(im, 34, 50, 92, 74)
        for i in range(4):
            card(im, 46 + i * 18, 64, 'AKQJ'[i], 'hsdc'[i])
        card(im, 46, 90, '7', 'h')
        card(im, 64, 92, '8', 's')
        if t >= s_ny:
            g = t - s_ny
            if g > 0.9:
                if STAMP is None:
                    STAMP = stamp_img()
                k = max(1, 3 - int((g - 0.9) / 0.05))
                st = STAMP.resize((STAMP.width * k, STAMP.height * k), Image.NEAREST) if k > 1 else STAMP
                im.paste(st, (80 - st.width // 2, 100 - st.height // 2), st)
    else:
        # zoom sur l'écran : Solitaire ouvert
        g = t - s_crime
        felt(im)
        win_frame(im, (4, 20, 156, 186), 'Solitaire')
        dither(im, (5, 30, 156, 186), 'f', 'F', 'grad')
        for i in range(4):
            card(im, 76 + i * 19, 36, 'AKQJ'[i], 'hsdc'[i])
        card(im, 10, 36, 'A', 's', back=True)
        for c in range(7):
            for j in range(c + 1):
                if j < c:
                    card(im, 10 + c * 20, 66 + j * 5, back=True)
                else:
                    card(im, 10 + c * 20, 66 + j * 5, '9KQ7J8A'[c], 'hsdcdhs'[c])
        if g > 0.5 and int(t * 5) % 2:
            ptext(im, (80, 176), 'PARTIE EN COURS...', 'Y', 15, 'mm', 'K')
    return im


# ================= Fin =================
def end_scene(t, lt):
    im = pix.canvas(80, 100)
    dither(im, (0, 0, 80, 100), 'B', 'b', 'grad')
    d = pdraw(im)
    d.rectangle([0, 88, 80, 100], fill=P['b'])
    d.line([0, 88, 80, 88], fill=P['C'])
    d.rectangle([1, 90, 20, 98], fill=P['O'], outline=P['F'])
    blink = (lt % 1.5) > 1.35
    pose = 'wink' if 0.5 < lt < 0.9 else 'neutral'
    mascot(im, 20, 22 + (0 if lt > 0.15 else 12 - int(lt / 0.15 * 12)), pose, blink)
    return pix.up(im, 2)


# ================= montage =================
def build_A(segs, total):
    st = [s['st'] for s in segs]
    en = [s['en'] for s in segs]
    b = [0, st[2], en[2] + 0.05, en[3] + 0.05, st[5]]
    t_dial = st[2] + 0.05
    s_cut, s_hang = st[6] - 0.1, st[7] - 0.15
    end_t = segs[-1]['en'] + 0.25
    scenes = [
        (0, b[1], lambda t, lt: A_hook(t, lt), None, 0),
        (b[1], b[2], lambda t, lt: A_dial(t, lt, t_dial), 'NUMÉROTATION', 1),
        (b[2], b[3], A_whistle, 'LE SIFFLEMENT', 2),
        (b[3], b[4], A_probe, 'LE CRÉPITEMENT', 3),
        (b[4], end_t, lambda t, lt: A_payoff(t, lt, s_cut, s_hang), None, 4),
        (end_t, end_t + END_LEN, end_scene, None, 9),
    ]
    return scenes, end_t + END_LEN, 3


def build_B(segs, total):
    st = [s['st'] for s in segs]
    end_t = segs[-1]['en'] + 0.25
    cas = Cascade()
    scenes = [
        (0, st[2], lambda t, lt: cas.step(t), 'WINDOWS 3.0', 0),
        (st[2], st[3], B_mouse, '1990', 1),
        (st[3], st[4], B_drag, 'SOLITAIRE', 2),
        (st[4], st[5], B_mines, 'DÉMINEUR', 3),
        (st[5], end_t, lambda t, lt: B_payoff(t, lt, st[6], st[7]), lambda t: 'NEW YORK · 2006' if t >= st[6] else None, 4),
        (end_t, end_t + END_LEN, end_scene, None, 9),
    ]
    return scenes, end_t + END_LEN, 3


def frame(t, scenes, segs, nsteps, promise_t):
    for (a, b, fn, lab, step) in scenes:
        if a <= t < b:
            break
    lt = t - a
    small = fn(t, lt)
    if step != 0 or a > 0:
        small = reveal(small, lt)
    big = BG.copy()
    card_img = pix.up(small, K)
    pix.rounded_paste(big, card_img, (CX, CY))
    if step in (1, 2, 3):
        pix.dots(big, nsteps, step)
    elif step == 0 and t >= promise_t:
        pix.dots(big, nsteps, 0)
    elif step == 4:
        pix.dots(big, nsteps, nsteps + 1)
    if callable(lab):
        lab = lab(t)
    if lab:
        sc = min(1.0, lt / 0.12) if step else 1.0
        pix.badge(big, lab, 296, sc)
    if step == 9:
        f = pix.font(pix.JERSEY, 120)
        d = ImageDraw.Draw(big)
        d.rounded_rectangle([140, 1450, 940, 1600], 34, fill=pix.NAVY)
        d.text((540, 1528), 'desktop2000.com', fill=(255, 255, 255), font=f, anchor='mm')
    else:
        words, cur, s = caption_state(segs, t)
        if words:
            keys = [k.lower().strip('.,?!') for k in s.get('keys', ())]
            pix.caption(big, words, cur, 1530, keys)
    return big


def render(name):
    segs = json.load(open(f'seg{name}.json'))
    scenes, dur, nsteps = (build_A if name == 'A' else build_B)(segs, None)
    promise_t = segs[1]['st']
    if len(sys.argv) > 2:  # images de contrôle
        for tt in map(float, sys.argv[2].split(',')):
            for sc in scenes:
                if sc[0] <= tt < sc[1] and 'Cascade' in repr(sc[2]):
                    pass
            frame(tt, scenes, segs, nsteps, promise_t).save(f'chk_{name}_{tt:.2f}.png')
        return dur
    n = int(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', f'tmp_{name}.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS, scenes, segs, nsteps, promise_t).tobytes())
    p.stdin.close()
    p.wait()
    print(name, 'video', dur)
    return dur


if __name__ == '__main__':
    render(sys.argv[1])
