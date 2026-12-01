"""Décors et objets pixel art réutilisables (toile 180x320). Pas de visages, pas de logos réels."""
import math, random
from px05 import Px, P, SW, SH, snap


# ---------------------------------------------------------------- fonds
def sky(px, top='B', bot='C', y1=200):
    px.grad(0, 0, SW, y1, top, bot)


def night(px, y1=200, t=0.0):
    px.grad(0, 0, SW, y1, 'S', 'N')
    for i in range(22):
        rr = random.Random(i * 7)
        x, y = rr.randint(0, SW - 1), rr.randint(0, y1 - 20)
        if (t * 2 + i * 0.37) % 1 < 0.8:
            px.pt(x, y, 'n' if i % 3 else 'y')


def cloud(px, x, y, w=30):
    px.e(x, y, x + w, y + w // 3, 'W')
    px.e(x + w // 4, y - w // 6, x + w * 3 // 4, y + w // 5, 'W')
    px.l(x + 2, y + w // 3, x + w - 2, y + w // 3, 'n')


def snow(px, t, n=60, seed=1, y1=SH):
    for i in range(n):
        rr = random.Random(seed * 1000 + i)
        x0, sp, ph = rr.uniform(0, SW), rr.uniform(14, 30), rr.uniform(0, 400)
        y = (ph + snap(t, 15) * sp) % (y1 + 10) - 5
        x = x0 + math.sin(y / 14 + i) * 3
        px.pt(x, y, 'W')
        if i % 4 == 0:
            px.pt(x + 1, y, 'W')


def wall(px, y0, y1, c1='c', c2='E'):
    px.r(0, y0, SW, y1, c1)
    for x in range(0, SW, 12):
        px.l(x, y0, x, y1, c2)


def floor_wood(px, y0, y1=SH):
    px.r(0, y0, SW, y1, 'w')
    for y in range(y0 + 6, y1, 7):
        px.l(0, y, SW, y, 'k')
    for i, y in enumerate(range(y0, y1, 7)):
        for x in range((i * 23) % 40, SW, 40):
            px.l(x, y, x, y + 6, 'k')


def window(px, x, y, w, h, t=0.0, snowy=False, nightsky=False):
    px.r(x - 3, y - 3, x + w + 3, y + h + 3, 'W', 'g')
    if nightsky:
        px.grad(x, y, x + w, y + h, 'S', 'N')
    else:
        px.grad(x, y, x + w, y + h, 'B', 'C')
    if snowy:
        for i in range(30):
            rr = random.Random(i)
            yy = (rr.uniform(0, h) + snap(t, 15) * rr.uniform(10, 22)) % h
            px.pt(x + rr.uniform(1, w - 1), y + yy, 'W')
        px.r(x, y + h - 4, x + w, y + h, 'W')
    px.l(x + w // 2, y, x + w // 2, y + h, 'W')
    px.l(x, y + h // 2, x + w, y + h // 2, 'W')


# ---------------------------------------------------------------- objets
def crt_tv(px, x, y, w=70, h=56, t=0.0, show='cartoon', on=True):
    px.r(x, y, x + w, y + h, 'h', 'K')
    px.r(x + 4, y + 4, x + w - 14, y + h - 6, 'K')
    sx0, sy0, sx1, sy1 = x + 6, y + 6, x + w - 16, y + h - 8
    if on:
        if show == 'cartoon':
            px.grad(sx0, sy0, sx1, sy1, 'C', 'B')
            px.r(sx0, sy1 - 8, sx1, sy1, 'O')
            bx = sx0 + 6 + int((snap(t, 8) * 18) % (sx1 - sx0 - 16))
            by = sy1 - 18 - int(abs(math.sin(snap(t, 8) * 6)) * 8)
            px.e(bx, by, bx + 10, by + 10, 'Y', 'K')
            px.r(bx + 3, by + 3, bx + 4, by + 5, 'K')
            px.r(bx + 6, by + 3, bx + 7, by + 5, 'K')
        elif show == 'static':
            rr = random.Random(int(t * 20))
            for yy in range(sy0, sy1):
                for xx in range(sx0, sx1, 2):
                    px.pt(xx, yy, rr.choice('WGLDK'))
        elif show == 'blue':
            px.r(sx0, sy0, sx1, sy1, 'b')
        elif show == 'film':
            px.grad(sx0, sy0, sx1, sy1, 'S', 'v')
            px.e(sx0 + 8, sy0 + 6, sx0 + 18, sy0 + 16, 'y')
            for k in range(3):
                px.poly([(sx0 + 4 + k * 14, sy1), (sx0 + 11 + k * 14, sy1 - 14), (sx0 + 18 + k * 14, sy1)], 'q')
        for yy in range(sy0, sy1, 3):
            px.l(sx0, yy, sx1, yy, 'h') if (yy // 3) % 2 and show != 'static' else None
    px.r(x + w - 11, y + 10, x + w - 5, y + 16, 'g', 'K')
    px.r(x + w - 11, y + 20, x + w - 5, y + 26, 'g', 'K')
    px.pt(x + w - 8, y + h - 10, 'O' if on else 'x')


def pc_family(px, x, y, t=0.0, screen='desktop'):
    """écran cathodique beige + tour + clavier, posés sur un bureau."""
    # bureau
    px.r(x - 10, y + 62, x + 120, y + 68, 'w', 'k')
    px.r(x - 6, y + 68, x - 2, SH, 'k')
    px.r(x + 112, y + 68, x + 116, SH, 'k')
    # tour
    px.r(x + 84, y + 4, x + 108, y + 61, 'E', 'D')
    px.r(x + 88, y + 10, x + 104, y + 14, 'e', 'D')
    px.r(x + 88, y + 18, x + 104, y + 22, 'e', 'D')
    px.pt(x + 90, y + 52, 'O')
    px.pt(x + 93, y + 52, 'Y' if int(t * 6) % 2 else 'e')
    # moniteur
    px.r(x, y, x + 72, y + 52, 'E', 'D')
    px.r(x + 22, y + 52, x + 50, y + 57, 'e', 'D')
    px.r(x + 14, y + 57, x + 58, y + 61, 'E', 'D')
    sx0, sy0, sx1, sy1 = x + 6, y + 5, x + 66, y + 44
    if screen == 'desktop':
        px.grad(sx0, sy0, sx1, sy1 - 10, 'B', 'C')
        px.e(sx0 - 10, sy1 - 16, sx1 + 10, sy1 + 10, 'O')
        px.r(sx0, sy1 - 4, sx1, sy1, 'b')
        px.r(sx0, sy1 - 4, sx0 + 10, sy1, 'O')
        for k in range(3):
            px.r(sx0 + 4, sy0 + 4 + k * 9, sx0 + 9, sy0 + 9 + k * 9, 'Y' if k == 0 else ('W' if k == 1 else 'L'), 'K')
    elif screen == 'connect':
        px.r(sx0, sy0, sx1, sy1, 'b')
        px.r(sx0 + 6, sy0 + 10, sx1 - 6, sy1 - 8, 'L', 'K')
        px.r(sx0 + 6, sy0 + 10, sx1 - 6, sy0 + 14, 'b')
        for k in range(3):
            c = 'O' if int(t * 3) > k else 'G'
            px.e(sx0 + 14 + k * 12, sy0 + 20, sx0 + 20 + k * 12, sy0 + 26, c, 'K')
    elif screen == 'chat':
        px.r(sx0, sy0, sx1, sy1, 'n')
        px.r(sx0, sy0, sx1, sy0 + 4, 'b')
        for k in range(4):
            px.e(sx0 + 3, sy0 + 8 + k * 8, sx0 + 7, sy0 + 12 + k * 8, 'O' if k != 2 else 'x')
            px.r(sx0 + 10, sy0 + 9 + k * 8, sx0 + 30 + (k * 7) % 20, sy0 + 11 + k * 8, 'D')
    elif screen == 'off':
        px.r(sx0, sy0, sx1, sy1, 'h')
    elif screen == 'blue':
        px.r(sx0, sy0, sx1, sy1, 'b')
    px.d.line([sx0, sy0, sx1, sy0], fill=P['D'])
    px.pt(x + 66, y + 48, 'O')
    # clavier
    px.r(x + 6, y + 63, x + 70, y + 67, 'L', 'D')
    for k in range(10):
        px.pt(x + 10 + k * 6, y + 65, 'G')
    # souris
    px.e(x + 76, y + 62, x + 82, y + 67, 'L', 'D')


def modem(px, x, y, t=0.0, active=True):
    px.r(x, y, x + 34, y + 10, 'h', 'K')
    px.r(x, y, x + 34, y + 3, 'g')
    for k in range(5):
        on = active and (k < 2 or (int(t * 8 + k * 3) % 3 == 0))
        px.pt(x + 6 + k * 5, y + 7, 'O' if on else 'K')
        px.pt(x + 7 + k * 5, y + 7, 'O' if on else 'K')


def phone_flip(px, x, y, open_=True, screen='sms', t=0.0, col='g'):
    """téléphone à clapet générique ~ 22x60."""
    if open_:
        px.r(x, y, x + 22, y + 28, col, 'K')
        px.r(x + 3, y + 4, x + 19, y + 22, 'n' if screen != 'off' else 'h', 'K')
        if screen == 'sms':
            px.r(x + 5, y + 7, x + 17, y + 18, 'W')
            px.l(x + 5, y + 7, x + 11, y + 12, 'D')
            px.l(x + 17, y + 7, x + 11, y + 12, 'D')
        elif screen == 'call':
            k = int(t * 4) % 3
            for i in range(3):
                px.pt(x + 8 + i * 3, y + 14, 'K' if i <= k else 'n')
        px.r(x + 1, y + 28, x + 21, y + 30, 'D')
        px.r(x, y + 30, x + 22, y + 60, col, 'K')
        px.r(x + 6, y + 33, x + 16, y + 36, 'L', 'K')
        for j in range(4):
            for i in range(3):
                px.r(x + 3 + i * 6, y + 39 + j * 5, x + 6 + i * 6, y + 41 + j * 5, 'L')
    else:
        px.r(x, y, x + 22, y + 32, col, 'K')
        px.r(x + 6, y + 5, x + 16, y + 12, 'K')
        px.r(x + 7, y + 6, x + 15, y + 11, 'C' if int(t * 3) % 2 else 'b')


def handset(px, x, y, ring=False, t=0.0):
    """téléphone fixe à touches."""
    dx = (int(t * 30) % 2) * 2 - 1 if ring else 0
    px.r(x, y + 10, x + 40, y + 30, 'E', 'D')
    px.r(x + 8, y + 15, x + 32, y + 27, 'L', 'D')
    for j in range(3):
        for i in range(4):
            px.r(x + 10 + i * 6, y + 17 + j * 3, x + 13 + i * 6, y + 18 + j * 3, 'G')
    px.r(x + 2 + dx, y + 2, x + 38 + dx, y + 9, 'E', 'D')
    px.r(x + dx, y, x + 8 + dx, y + 8, 'E', 'D')
    px.r(x + 32 + dx, y, x + 40 + dx, y + 8, 'E', 'D')
    if ring:
        for k in range(2):
            px.l(x - 6 - k * 4, y + 2 + k * 2, x - 3 - k * 4, y + 6, 'Y')
            px.l(x + 46 + k * 4, y + 2 + k * 2, x + 43 + k * 4, y + 6, 'Y')


def cartable(px, x, y):
    px.r(x, y, x + 24, y + 20, 'x', 'r')
    px.r(x, y, x + 24, y + 8, 'r')
    px.r(x + 10, y + 6, x + 14, y + 10, 'Y', 'k')
    px.l(x + 4, y - 4, x + 20, y - 4, 'k')


def kid(px, x, y, t=0.0, walk=True, col='b', bag=True):
    """petite silhouette vue de dos/profil, sans visage (12x24)."""
    ph = int(snap(t, 8) * 8) % 2 if walk else 0
    px.e(x + 2, y, x + 9, y + 7, 'm')  # cheveux (vu de dos)
    px.r(x + 1, y + 8, x + 10, y + 16, col)
    if bag:
        px.r(x - 3, y + 8, x + 3, y + 16, 'x', 'r')
    px.r(x + 2, y + 17, x + 4, y + 23 - ph, 'N')
    px.r(x + 7, y + 17, x + 9, y + 22 + ph, 'N')


def tree_xmas(px, x, y, t=0.0, h=80):
    for k in range(4):
        w = 14 + k * 10
        yy = y + k * (h // 5)
        px.poly([(x, yy), (x - w, yy + h // 4 + 4), (x + w, yy + h // 4 + 4)], 'F', 'f')
    px.r(x - 4, y + h - 6, x + 4, y + h + 4, 'k')
    rr = random.Random(3)
    cols = 'RYCpW'
    for i in range(24):
        k = rr.randint(0, 3)
        w = 10 + k * 10
        lx = x + rr.randint(-w + 2, w - 2)
        ly = y + k * (h // 5) + rr.randint(h // 8, h // 4)
        on = (int(snap(t, 4) * 4) + i) % 3 != 0
        px.pt(lx, ly, cols[i % 5] if on else 'f')
    star = [(x, y - 6), (x + 2, y - 2), (x + 6, y - 2), (x + 3, y + 1), (x + 4, y + 5), (x, y + 3), (x - 4, y + 5), (x - 3, y + 1), (x - 6, y - 2), (x - 2, y - 2)]
    px.poly(star, 'Y')


def gift(px, x, y, w=18, h=14, c='R', ribbon='Y'):
    px.r(x, y, x + w, y + h, c, 'K')
    px.r(x + w // 2 - 1, y, x + w // 2 + 1, y + h, ribbon)
    px.r(x, y + h // 2 - 1, x + w, y + h // 2, ribbon)
    px.e(x + w // 2 - 5, y - 4, x + w // 2, y + 1, ribbon)
    px.e(x + w // 2, y - 4, x + w // 2 + 5, y + 1, ribbon)


def bowl(px, x, y, fill='k'):
    px.e(x, y, x + 20, y + 6, fill, 'D')
    px.poly([(x, y + 3), (x + 20, y + 3), (x + 16, y + 12), (x + 4, y + 12)], 'Y', 'D')
    px.r(x + 5, y + 6, x + 15, y + 7, 'R')


def table(px, y, c='w'):
    px.r(0, y, SW, y + 6, c, 'k')
    px.r(0, y + 6, SW, SH, 'k')


def lava_lamp(px, x, y, t=0.0):
    px.poly([(x + 3, y), (x + 11, y), (x + 14, y + 30), (x, y + 30)], 'v', 'K')
    b = int(abs(math.sin(t * 1.3)) * 18)
    px.e(x + 4, y + 22 - b, x + 10, y + 28 - b, 'o')
    px.e(x + 5, y + 6 + b // 2, x + 9, y + 10 + b // 2, 'o')
    px.r(x - 1, y + 30, x + 15, y + 38, 'g', 'K')
    px.r(x + 2, y - 4, x + 12, y, 'g', 'K')


def mp3(px, x, y, t=0.0):
    px.r(x, y, x + 12, y + 30, 'W', 'G')
    px.r(x + 2, y + 2, x + 10, y + 10, 'b')
    px.e(x + 2, y + 14, x + 10, y + 22, 'L', 'G')
    px.l(x + 6, y + 30, x + 6, y + 44, 'W')
    k = int(t * 6) % 6
    px.r(x + 3, y + 7, x + 3 + k, y + 8, 'C')


def walkman(px, x, y, t=0.0):
    px.r(x, y, x + 40, y + 28, 'g', 'K')
    px.r(x + 4, y + 4, x + 36, y + 20, 'h', 'K')
    for cx in (x + 12, x + 28):
        px.e(cx - 5, y + 7, cx + 5, y + 17, 'W', 'K')
        a = t * 6
        px.l(cx, y + 12, cx + int(4 * math.cos(a)), y + 12 + int(4 * math.sin(a)), 'K')
    px.r(x + 12, y + 22, x + 28, y + 26, 'L', 'K')


def vhs(px, x, y, label='C'):
    px.r(x, y, x + 46, y + 26, 'K')
    px.r(x + 6, y + 4, x + 40, y + 12, P and 'W')
    px.e(x + 8, y + 14, x + 18, y + 24, 'h')
    px.e(x + 28, y + 14, x + 38, y + 24, 'h')


def camera_disposable(px, x, y, flash_ready=False, t=0.0):
    px.r(x, y, x + 50, y + 28, 'Y', 'K')
    px.r(x, y + 18, x + 50, y + 28, 'o', 'K')
    px.r(x + 34, y + 4, x + 46, y + 12, 'W', 'K')  # flash
    if flash_ready:
        px.r(x + 35, y + 5, x + 45, y + 11, 'y')
    px.e(x + 14, y + 6, x + 30, y + 22, 'K')
    px.e(x + 17, y + 9, x + 27, y + 19, 'N')
    px.pt(x + 20, y + 12, 'W')
    px.r(x + 4, y - 3, x + 10, y, 'R')
    px.e(x + 40, y + 20, x + 46, y + 26, 'k', 'K')  # molette
    px.pt(x + 6, y + 14, 'O' if flash_ready else 'K')


def tamago(px, x, y, t=0.0):
    px.e(x, y, x + 30, y + 36, 'p', 'K')
    px.r(x + 7, y + 9, x + 23, y + 23, 'n', 'K')
    k = int(snap(t, 4) * 4) % 2
    px.r(x + 12 + k * 2, y + 14, x + 17 + k * 2, y + 19, 'K')
    for i in range(3):
        px.e(x + 7 + i * 7, y + 26, x + 11 + i * 7, y + 30, 'Y', 'K')
    px.e(x + 12, y - 5, x + 18, y + 1, 'L', 'K')


def remote(px, x, y, t=0.0, ir=False):
    px.r(x, y, x + 14, y + 52, 'h', 'K')
    px.r(x + 4, y - 2, x + 10, y, 'x')
    px.e(x + 3, y + 4, x + 7, y + 8, 'R')
    for j in range(5):
        for i in range(3):
            px.r(x + 2 + i * 4, y + 14 + j * 5, x + 4 + i * 4, y + 16 + j * 5, 'L')
    px.r(x + 3, y + 42, x + 11, y + 48, 'g')


def telecarte(px, x, y):
    px.r(x, y, x + 54, y + 34, 'C', 'b')
    px.r(x + 2, y + 2, x + 52, y + 10, 'b')
    px.r(x + 8, y + 14, x + 20, y + 24, 'Y', 'o')
    px.l(x + 14, y + 14, x + 14, y + 24, 'o')
    px.l(x + 8, y + 19, x + 20, y + 19, 'o')
    px.r(x + 30, y + 26, x + 50, y + 30, 'W')


def cartridge(px, x, y, col='g'):
    px.r(x, y, x + 36, y + 40, col, 'K')
    px.r(x + 4, y + 4, x + 32, y + 24, 'p', 'K')
    px.r(x + 4, y + 36, x + 32, y + 40, 'Y')
    for i in range(7):
        px.l(x + 6 + i * 4, y + 36, x + 6 + i * 4, y + 40, 'o')


def discman(px, x, y, t=0.0):
    px.e(x, y, x + 60, y + 60, 'L', 'G')
    px.e(x + 6, y + 6, x + 54, y + 54, 'W', 'G')
    px.e(x + 24, y + 24, x + 36, y + 36, 'G', 'D')
    px.r(x + 42, y + 48, x + 58, y + 56, 'K')
    px.l(x + 30, y + 30, x + 30 + int(14 * math.cos(t * 8)), y + 30 + int(14 * math.sin(t * 8)), 'n')


def hand(px, x, y, w=26, flip=False):
    """main stylisée (vue du joueur), arrivant du bas."""
    px.r(x, y, x + w, SH, 's', 'k')
    px.r(x + (w - 6 if flip else 0), y - 6, x + (w if flip else 6), y + 4, 's', 'k')
