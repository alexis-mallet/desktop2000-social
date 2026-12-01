"""Format « Comment ça marchait ? » : la tech d'avant expliquée en pixel art, 5 étapes."""
import math, random
import numpy as np
import px05, sfx
from px05 import Scene, P, SW, SH, snap, label, zoom, SR
from props05 import *

WHITE, RED = (255, 255, 255), (224, 67, 58)


def bg(px, a='N', b='b'):
    px.grad(0, 0, SW, SH, a, b)
    for y in range(0, SH, 12):
        for x in range(0, SW, 12):
            px.pt(x, y, 'h')


def arcs(px, cx, cy, t, col='Y', n=3, side=1, sp=1.0):
    for k in range(n):
        r = 6 + ((t * 20 * sp + k * 8) % 24)
        for a in range(-40, 41, 8):
            ang = math.radians(a) if side > 0 else math.pi + math.radians(a)
            px.pt(cx + r * math.cos(ang), cy + r * math.sin(ang), col)


def speakers(px, x, y, t=0.0, buzz=False):
    for dx in (0, 110):
        px.r(x + dx, y, x + dx + 34, y + 54, 'h', 'K')
        px.e(x + dx + 7, y + 24, x + dx + 27, y + 46, 'K', 'g')
        px.e(x + dx + 12, y + 6, x + dx + 22, y + 16, 'K', 'g')
        if buzz and int(t * 14) % 2:
            px.e(x + dx + 9, y + 26, x + dx + 25, y + 44, 'g')


# ======================================================== E1 grésillement GSM
def e1_desk(px, t):
    bg(px)
    speakers(px, 18, 120, t, buzz=t > 0.3)
    px.r(10, 176, 170, 182, 'w', 'k')
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t), 23, 33, 66, 110, 2)
    if t > 0.3:
        arcs(px, 30, 130, t, 'Y', side=-1)
        arcs(px, 154, 130, t, 'Y')


def e1_tower(px, t):
    bg(px)
    # antenne relais
    px.l(140, 60, 126, 200, 'L'); px.l(140, 60, 154, 200, 'L')
    for y in range(80, 200, 20):
        px.l(140 - (y - 60) // 10, y, 140 + (y - 60) // 10, y, 'G')
    px.r(134, 52, 146, 62, 'W', 'G')
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t), 23, 33, 14, 150, 2)
    # paquets qui voyagent
    for k in range(4):
        p = ((t * 0.9 + k * 0.25) % 1)
        x = int(64 + p * 60)
        y = int(170 - p * 100)
        px.r(x, y, x + 5, y + 3, 'Y')


def e1_pulses(px, t):
    bg(px)
    px.l(10, 160, 170, 160, 'G')
    off = snap(t, 30) * 60
    for i in range(14):
        x = int(10 + ((i * 12 - off) % 160))
        px.r(x, 120, x + 3, 160, 'Y')
    px.e(70, 190, 110, 230, 'h', 'Y')


def big_217(big, lt):
    label(big, '217 fois / seconde', 90, 210, 50, fg=px05.NAVY, bg=px05.YEL)


def e1_cable(px, t):
    bg(px)
    speakers(px, 18, 70, t, buzz=True)
    # câble qui serpente
    pts = [(35, 124), (40, 170), (90, 190), (140, 170), (145, 124)]
    for a, b in zip(pts, pts[1:]):
        px.l(*a, *b, 'K'); px.l(a[0] + 1, a[1], b[0] + 1, b[1], 'K')
    # ondes qui frappent le câble
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t), 23, 33, 76, 226, 2)
    arcs(px, 88, 226, t, 'Y', n=3, side=-1)
    if int(t * 10) % 2:
        for (x, y) in pts[1:-1]:
            px.pt(x + 2, y - 3, 'Y'); px.pt(x - 2, y - 2, 'y'); px.pt(x, y - 5, 'Y')


def e1_final(px, t):
    bg(px)
    speakers(px, 18, 90, t, buzz=t < 1.6)
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t), 23, 33, 66, 160, 2)
    if t > 1.6:
        k = int(t * 30) % 2 * 2 - 1
        px05.zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t), 23, 33, 66 + k, 160, 2)


# ======================================================== E2 filtre ADSL
def socket(px, x, y):
    px.r(x, y, x + 40, y + 50, 'W', 'G')
    px.r(x + 10, y + 12, x + 30, y + 38, 'L', 'G')
    for k in range(3):
        px.pt(x + 15 + k * 5, y + 22, 'D')


def filt(px, x, y):
    px.r(x, y, x + 34, y + 40, 'c', 'G')
    px.r(x + 4, y + 30, x + 14, y + 36, 'L', 'G')
    px.r(x + 20, y + 30, x + 30, y + 36, 'L', 'G')


def box(px, x, y, t=0.0, ok=True):
    px.r(x, y, x + 50, y + 22, 'W', 'G')
    for k in range(4):
        on = ok and (k < 2 or int(t * 6 + k) % 2)
        px.pt(x + 8 + k * 6, y + 16, 'O' if on else ('x' if not ok and k == 3 else 'G'))


def e2_socket(px, t):
    wall(px, 0, SH, 'c', 'E')
    socket(px, 70, 80)
    filt(px, 73, 112 - int(max(0, 1 - t / 0.4) * 30))
    px.l(80, 152, 40, 220, 'K'); px.l(100, 152, 140, 220, 'K')
    handset(px, 14, 220)
    box(px, 116, 226, t)


def wave(px, x0, x1, y, amp, freq, t, col):
    for x in range(x0, x1):
        px.pt(x, y + amp * math.sin((x - t * 60) * freq), col)


def e2_wire(px, t):
    bg(px)
    px.r(0, 150, SW, 156, 'G')
    wave(px, 0, SW, 120, 14, 0.06, t, 'O')
    wave(px, 0, SW, 190, 6, 0.6, t, 'C')


def big_wire(big, lt):
    label(big, 'ta voix', 40, 95, 40, fg=px05.NAVY, bg=(99, 185, 91))
    label(big, 'Internet', 140, 215, 40, fg=px05.NAVY, bg=(79, 214, 214))


def e2_freq(px, t):
    bg(px)
    px.l(10, 220, 170, 220, 'W')
    px.r(14, 120, 44, 219, 'O')
    k = min(1, t / 0.8)
    for i in range(6):
        h = int((60 + 20 * math.sin(i + t * 3)) * k)
        px.r(70 + i * 16, 219 - h, 80 + i * 16, 219, 'C')
    px.l(56, 100, 56, 230, 'Y')


def big_freq(big, lt):
    label(big, 'grave', 29, 238, 38, fg=WHITE, bg=(31, 122, 59))
    label(big, 'très aigu', 118, 238, 38, fg=px05.NAVY, bg=(79, 214, 214))


def e2_filter(px, t):
    bg(px)
    filt(px, 70, 60)
    px.e(70, 110, 104, 144, 'c', 'G')
    wave(px, 0, 70, 80, 8, 0.06, t, 'O')
    wave(px, 0, 70, 90, 4, 0.6, t, 'C')
    wave(px, 104, SW, 126, 8, 0.06, t, 'O')
    if int(t * 4) % 2:
        px.l(110, 100, 122, 112, 'x'); px.l(122, 100, 110, 112, 'x')
    handset(px, 110, 180)


def e2_without(px, t):
    wall(px, 0, SH, 'c', 'E')
    socket(px, 70, 80)
    px.l(90, 130, 40, 220, 'K'); px.l(90, 130, 140, 220, 'K')
    handset(px, 14, 220, ring=False)
    if int(t * 12) % 2:
        for k in range(4):
            px.pt(10 + k * 4, 210 - k * 3, 'Y'); px.pt(56 - k * 4, 210 - k * 3, 'Y')
    box(px, 116, 226, t, ok=False)


def sfx_crackle(d=1.6):
    x = sfx.rng.standard_normal(int(d * SR)) * (sfx.rng.random(int(d * SR)) > 0.985) * 0.8
    return sfx.bp(x, 800, 6000) * 2


# ======================================================== E3 télécarte
def e3_booth(px, t):
    sky(px, 'B', 'C', 240)
    px.r(0, 240, SW, SH, 'G')
    px.r(40, 40, 140, 280, 'L', 'g')
    px.r(48, 60, 132, 270, 'n', 'g')
    px.r(40, 40, 140, 56, 'b')
    # appareil
    px.r(70, 110, 110, 180, 'h', 'K')
    px.r(76, 116, 104, 130, 'O')
    for j in range(3):
        for i in range(3):
            px.r(78 + i * 8, 140 + j * 8, 82 + i * 8, 144 + j * 8, 'L')
    # carte qui entre
    k = min(1, t / 0.8)
    zoom(px, lambda q: telecarte(q, 0, 0), 55, 35, 60, int(250 - k * 60), 1)


def big_booth(big, lt):
    label(big, 'CABINE', 90, 48, 36, fg=WHITE, bg=(31, 79, 194))
    if lt > 0.8:
        label(big, '50 unités', 90, 123, 30, fg=px05.NAVY, bg=(99, 185, 91))


def chip(px, x, y, burnt, k=8):
    px.r(x - 4, y - 4, x + 10 * k + 4, y + 5 * k + 4, 'Y', 'o')
    for j in range(5):
        for i in range(10):
            n = j * 10 + i
            c = 'K' if n < burnt else 'C'
            px.r(x + i * k + 1, y + j * k + 1, x + i * k + k - 2, y + j * k + k - 2, c)


def e3_chip(px, t):
    bg(px)
    chip(px, 50, 120, 0)


def e3_burn(px, t):
    bg(px)
    n = int(t / 0.12)
    chip(px, 50, 120, n)
    if int(t / 0.12) != int((t - 0.04) / 0.12):
        x = 50 + (n % 10) * 8
        y = 120 + (n // 10) * 8
        px.e(x - 2, y - 2, x + 10, y + 10, 'Y')


def big_burn(big, lt):
    n = min(50, int(lt / 0.12))
    label(big, f'{50 - n} unités', 90, 200, 48, fg=px05.NAVY, bg=px05.YEL)


def e3_dead(px, t):
    bg(px)
    chip(px, 50, 120, 50)


def e3_collect(px, t):
    floor_wood(px, 0)
    px.r(16, 50, 164, 270, 'r', 'K')
    px.r(24, 58, 156, 262, 'W', 'L')
    rr = random.Random(4)
    for j in range(4):
        for i in range(2):
            x, y = 30 + i * 64, 66 + j * 48
            px.r(x, y, x + 56, y + 38, rr.choice('CRYvqpO'), 'K')
            px.r(x + 6, y + 10, x + 16, y + 20, 'Y', 'o')
            px.e(x + 24, y + 6, x + 50, y + 32, rr.choice('WnyB'))


# ======================================================== E4 VHS
def e4_shop(px, t):
    wall(px, 0, SH, 'S', 'N')
    zoom(px, lambda q: vhs(q, 0, 0), 47, 27, 20, 120, 3)


def big_shop(big, lt):
    label(big, 'Soyez sympa, rembobinez !', 90, 84, 50, fg=WHITE, bg=(150, 32, 36))


def tape_inside(px, t, left, right, head=False):
    px.r(16, 100, 164, 200, 'K', 'h')
    px.r(24, 108, 156, 192, 'h')
    for (cx, r) in ((60, left), (120, right)):
        px.e(cx - r, 150 - r, cx + r, 150 + r, 'm')
        px.e(cx - 8, 142, cx + 8, 158, 'W', 'K')
        a = t * (6 if head else 0)
        px.l(cx, 150, cx + int(6 * math.cos(a)), 150 + int(6 * math.sin(a)), 'K')
    px.l(60 - left, 150, 40, 196, 'm')
    px.l(120 + right, 150, 140, 196, 'm')
    px.l(40, 196, 140, 196, 'm')
    if head:
        px.e(78, 196, 102, 220, 'L', 'G')
        px.l(90, 196, 90, 208, 'G')


def e4_inside(px, t):
    bg(px)
    tape_inside(px, t, 30, 10)


def e4_play(px, t):
    bg(px)
    k = min(1, t / 2.6)
    tape_inside(px, t, int(30 - 20 * k), int(10 + 20 * k), head=True)
    for i in range(5):
        x = int(40 + ((t * 40 + i * 20) % 100))
        px.pt(x, 194, 'Y')


def big_head(big, lt):
    label(big, 'tête de lecture', 90, 228, 38, fg=px05.NAVY, bg=px05.YEL)


def e4_end(px, t):
    bg(px)
    tape_inside(px, t, 10, 30)


def e4_rewind(px, t):
    bg(px)
    k = min(1, t / 2.4)
    tape_inside(px, -t * 8, int(10 + 20 * k), int(30 - 20 * k), head=False)
    for cx in (60, 120):
        a = -t * 40
        px.l(cx, 150, cx + int(7 * math.cos(a)), 150 + int(7 * math.sin(a)), 'Y')


def big_rw(big, lt):
    label(big, '◀◀  REW', 90, 236, 48, fg=WHITE, bg=(16, 18, 28))


def sfx_rewind(d=2.6):
    t = sfx.t_(d)
    f = 90 + 60 * np.minimum(1, t / 0.4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + sfx.bp(sfx.rng.standard_normal(len(t)), 300, 3000) * 0.15
    x[-int(0.15 * SR):] += sfx.thump()[:int(0.15 * SR)] if len(sfx.thump()) >= int(0.15 * SR) else 0
    return x


# ======================================================== E5 cartouches
def e5_blow(px, t):
    bg(px)
    zoom(px, lambda q: cartridge(q, 0, 0), 37, 41, 54, 80, 2)
    for k in range(6):
        p = (t * 2 + k / 6) % 1
        px.pt(90 + int(math.sin(k) * 14), int(230 - p * 50), 'n')
        px.pt(91 + int(math.sin(k) * 14), int(230 - p * 50), 'n')
    hand(px, 20, 250, 30)
    hand(px, 130, 250, 30, flip=True)


def e5_dust(px, t):
    bg(px)
    px.r(20, 100, 160, 200, 'g', 'K')
    px.r(20, 170, 160, 200, 'Y')
    for i in range(12):
        px.l(28 + i * 11, 170, 28 + i * 11, 200, 'o')
    rr = random.Random(2)
    for i in range(18):
        x, y = rr.randint(24, 156), rr.randint(166, 200)
        y -= int(min(1, t) * rr.randint(0, 40) if t > 0.8 else 0)
        px.r(x, y, x + 2, y + 2, 'G')


def e5_truth(px, t):
    bg(px, 'r', 'x')
    zoom(px, lambda q: cartridge(q, 0, 0), 37, 41, 54, 100, 2)
    if t > 0.4:
        for k in range(3):
            px.l(40 + k, 90, 140 + k, 190, 'W')
            px.l(140 + k, 90, 40 + k, 190, 'W')


def e5_reinsert(px, t):
    bg(px)
    # console
    px.r(30, 170, 150, 240, 'L', 'G')
    px.r(56, 160, 124, 172, 'K')
    p = abs(math.sin(min(t, 2.0) * math.pi * 1.0))
    zoom(px, lambda q: cartridge(q, 0, 0), 37, 41, 72, int(90 + (1 - p) * 0 + p * -30) + 40, 1)
    px.pt(40, 228, 'O' if t > 2.0 else 'x')
    px.pt(41, 228, 'O' if t > 2.0 else 'x')


def e5_rust(px, t):
    bg(px)
    px.r(20, 100, 160, 200, 'g', 'K')
    px.r(20, 170, 160, 200, 'Y')
    k = min(1, t / 2)
    for i in range(12):
        c = 'o' if random.Random(i).random() > k else 'q'
        px.r(26 + i * 11, 170, 30 + i * 11, 200, c)
    for i in range(8):
        p = (t + i / 8) % 1
        px.pt(30 + i * 16, 160 - p * 40, 'n')


# ======================================================== E6 infrarouge
def e6_eye(px, t):
    wall(px, 0, SH, 'c', 'E')
    zoom(px, lambda q: remote(q, 0, 2, t), 15, 56, 60, 40, 4)
    hand(px, 54, 250, 64)


def e6_cam(px, t):
    px.r(0, 0, SW, SH, 'K')
    # écran du téléphone qui filme
    px.r(20, 30, 160, 300, 'h', 'K')
    px.r(26, 40, 154, 290, 'c')
    zoom(px, lambda q: remote(q, 0, 2, t), 15, 56, 66, 80, 3)
    if int(t * 6) % 2:
        px.e(78, 72, 102, 92, 'v')
        px.e(84, 76, 96, 88, 'p')
        px.e(87, 79, 93, 85, 'W')
    px.e(84, 266, 96, 278, 'x', 'W')


def e6_spectrum(px, t):
    bg(px)
    cols = 'vbBCOYoxr'
    for i, c in enumerate(cols):
        px.r(10 + i * 14, 120, 24 + i * 14, 170, c)
    px.r(136, 120, 170, 170, 'K', 'G')
    px.check(137, 121, 170, 170, 'K', 'r')
    px.l(10, 180, 132, 180, 'W')
    px.l(136, 180, 170, 180, 'G')


def big_spec(big, lt):
    label(big, 'ce que tu vois', 71, 196, 36, fg=px05.NAVY, bg=(255, 255, 255))
    label(big, 'infrarouge', 153, 105, 34, fg=WHITE, bg=(150, 32, 36))


def e6_code(px, t):
    bg(px)
    zoom(px, lambda q: remote(q, 0, 2, t), 15, 56, 20, 120, 2)
    bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0]
    off = int(t * 24)
    for i, b in enumerate(bits):
        x = 60 + i * 9
        if i * 3 < off:
            px.r(x, 150 - (14 if b else 0), x + 6, 150, 'v' if b else 'G')
    px.l(56, 151, 170, 151, 'G')


def e6_phones(px, t):
    bg(px)
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t, col='g'), 23, 33, 14, 120, 2)
    zoom(px, lambda q: phone_flip(q, 0, 0, False, t=t, col='x'), 23, 33, 122, 120, 2)
    p = (t * 1.2) % 1
    x = int(62 + p * 56)
    px.r(x, 150, x + 4, 152, 'v')
    k = min(1, t / 2.4)
    px.r(40, 220, 140, 230, 'K', 'W')
    px.r(41, 221, 41 + int(98 * k), 229, 'O')


def big_irda(big, lt):
    label(big, 'sonnerie.mid', 90, 196, 40, fg=px05.NAVY, bg=px05.YEL)


# ======================================================== E7 flash jetable
def e7_cam(px, t):
    bg(px)
    zoom(px, lambda q: camera_disposable(q, 0, 4, t > 1.6, t), 51, 33, 14, 100, 3)
    hand(px, 140, 230, 30, flip=True)


def e7_charge(px, t):
    bg(px)
    # pile -> condensateur
    px.r(20, 140, 44, 190, 'K', 'G'); px.r(20, 140, 44, 150, 'o'); px.r(28, 134, 36, 140, 'L')
    px.r(120, 120, 150, 200, 'b', 'K'); px.r(124, 124, 146, 196, 'N')
    k = min(1, t / 2.4)
    px.r(124, int(196 - 72 * k), 146, 196, 'Y')
    for i in range(6):
        p = (t * 1.6 + i / 6) % 1
        px.pt(48 + int(p * 68), 164 + int(math.sin(p * 20) * 4), 'Y')
    px.l(44, 164, 120, 164, 'G')


def big_charge(big, lt):
    label(big, 'condensateur', 135, 212, 36, fg=px05.NAVY, bg=px05.YEL)
    label(big, 'pile 1,5 V', 32, 210, 36, fg=WHITE, bg=(16, 18, 28))


def e7_whine(px, t):
    bg(px)
    px.r(40, 120, 140, 200, 'q', 'K')
    for i in range(6):
        px.r(50 + i * 14, 140, 58 + i * 14, 150, 'K')
    vib = int(t * 40) % 2
    px.r(70 + vib, 160, 110 + vib, 190, 'L', 'K')
    for k in range(3):
        r = 10 + ((t * 30 + k * 8) % 24)
        px.e(90 - r, 175 - r, 90 + r, 175 + r, None or 'q', None) if False else None
    arcs(px, 112, 175, t, 'Y', sp=2)
    arcs(px, 68, 175, t, 'Y', side=-1, sp=2)


def e7_flash(px, t):
    bg(px)
    zoom(px, lambda q: camera_disposable(q, 0, 4, True, t), 51, 33, 14, 100, 3)
    if 0.9 < t < 1.25:
        px.r(0, 0, SW, SH, 'W')


def big_volts(big, lt):
    if lt < 0.9:
        label(big, '≈ 300 volts', 90, 210, 52, fg=WHITE, bg=(224, 67, 58))


def e7_roll(px, t):
    bg(px)
    px.r(30, 110, 70, 170, 'K', 'G'); px.r(34, 104, 66, 110, 'G')
    k = min(1, t / 1.5)
    px.r(70, 118, 70 + int(90 * k), 162, 'o', 'k')
    for i in range(int(90 * k) // 10):
        px.r(74 + i * 10, 122, 80 + i * 10, 126, 'K')
        px.r(74 + i * 10, 154, 80 + i * 10, 158, 'K')
        px.r(73 + i * 10, 130, 81 + i * 10, 150, 'm')


def big_27(big, lt):
    label(big, '27 poses', 90, 200, 50, fg=px05.NAVY, bg=px05.YEL)


def sfx_whine(d=1.6):
    t = sfx.t_(d)
    f = 2500 + 3500 * np.minimum(1, t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * np.minimum(1, t / 0.1)
    return x


def sfx_flash():
    return sfx.click() * 1.2 + np.concatenate([np.zeros(200), sfx.pop()[:4000]])[:len(sfx.click())] if False else sfx.click() * 1.5


# ======================================================== E8 baladeur CD
def e8_walk(px, t):
    sky(px, 'B', 'C', 220)
    px.r(0, 220, SW, SH, 'L')
    jump = int(abs(math.sin(t * 8)) * 6)
    zoom(px, lambda q: discman(q, 0, 0, t), 61, 61, 30, 90 - jump, 2)
    if int(t * 5) % 3 == 0:
        px.l(10, 60, 30, 70, 'x'); px.l(150, 60, 170, 70, 'x')


def big_skip(big, lt):
    if int(lt * 5) % 3 == 0:
        label(big, 'ZZT', 90, 60, 60, fg=WHITE, bg=(224, 67, 58))


def tracks(px, cx, cy, laser_r, t, jump=0):
    for r in range(14, 64, 6):
        px.d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=P['L'])
    px.e(cx - 10, cy - 10, cx + 10, cy + 10, 'h')
    lx = cx + laser_r + jump
    px.l(lx, cy + 70, lx, cy, 'x')
    px.e(lx - 2, cy - 2, lx + 2, cy + 2, 'R')


def e8_laser(px, t):
    bg(px)
    j = 0 if t < 1.2 else random.Random(int(t * 10)).randint(-14, 14)
    tracks(px, 90, 150, 30, t, j)


def buffer_bar(px, fill, t):
    px.r(30, 190, 150, 204, 'K', 'W')
    px.r(31, 191, 31 + int(118 * fill), 203, 'O')


def e8_buffer(px, t):
    bg(px)
    tracks(px, 90, 112, 30, t)
    buffer_bar(px, min(1, t / 2.0), t)


def big_mem(big, lt):
    label(big, 'mémoire antichoc', 90, 220, 36, fg=px05.NAVY, bg=px05.YEL)


def e8_shock(px, t):
    bg(px)
    j = random.Random(int(t * 10)).randint(-16, 16) if t < 1.6 else 0
    tracks(px, 90, 112, 30, t, j)
    fill = 1 - min(0.6, t / 1.6 * 0.6) if t < 1.6 else 0.4 + (t - 1.6) * 0.5
    buffer_bar(px, min(1, fill), t)


def e8_batt(px, t):
    bg(px)
    zoom(px, lambda q: discman(q, 0, 0, t), 61, 61, 30, 70, 2)
    for i in range(2):
        x = 50 + i * 50
        px.r(x, 220, x + 30, 236, 'K', 'G'); px.r(x + 30, 224, x + 33, 232, 'G')
        k = max(0, 1 - t / 2.2)
        px.r(x + 2, 222, x + 2 + int(26 * k), 234, 'O' if k > 0.3 else 'x')


REELS = {}


def R(name, hook, hl, scenes, **kw):
    REELS[name] = dict(name=name, hook=hook, hl=tuple(w.lower() for w in hl), scenes=scenes, dots=True,
                       music=kw.pop('music', dict(bpm=96, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj')))),
                       music_gain=0.14, **kw)


D = 3.2
R('T1', 'Pourquoi tes enceintes grésillaient avant un appel ?', ['grésillaient'], [
    Scene(D, e1_desk, 'Ce bruit-là. Juste avant que ton portable sonne.', sfx=[(0.3, 'gsm', 1.0), (1.9, 'gsm', 0.9)]),
    Scene(D, e1_tower, 'Ton portable discutait avec l\'antenne par petits paquets…'),
    Scene(D, e1_pulses, '…des rafales d\'ondes radio, très rapides.', big=big_217, sfx=[(0.2, 'gsm', 0.6)]),
    Scene(D, e1_cable, 'Le câble des enceintes captait ces rafales comme une antenne.', sfx=[(0.1, 'gsm', 0.8)]),
    Scene(D, e1_final, 'L\'ampli les transformait en son. Ton portable sonnait… avant de sonner.', sfx=[(0.0, 'gsm', 0.8), (1.6, 'ring', 0.6)]),
])

R('T2', 'À quoi servait le petit boîtier blanc sur la prise ?', ['boîtier', 'blanc'], [
    Scene(D, e2_socket, 'Le filtre ADSL. Il y en avait un sur chaque prise.', sfx=[(0.4, 'click')]),
    Scene(D, e2_wire, 'Dans le même fil de téléphone : ta voix ET Internet.', big=big_wire),
    Scene(D, e2_freq, 'La voix en sons graves. Internet en sons si aigus qu\'on ne les entend pas.', big=big_freq),
    Scene(D, e2_filter, 'Le boîtier ne laissait passer que la voix vers le téléphone.'),
    Scene(D, e2_without, 'Sans lui : ça grésillait au téléphone et Internet coupait.', sfx=[(0.1, 'crackle', 0.7)]),
])

R('T3', 'Comment la cabine savait combien d\'unités il te restait ?', ['unités'], [
    Scene(D, e3_booth, 'La télécarte. 50 unités, achetée au tabac.', big=big_booth, sfx=[(0.8, 'click')]),
    Scene(D, e3_chip, 'La puce, c\'était une grille de minuscules cases mémoire.'),
    Scene(D, e3_burn, 'Chaque unité consommée « grillait » une case. Pour toujours.', big=big_burn, sfx=[(0.12 * i, 'tick', 0.4) for i in range(0, 25, 2)]),
    Scene(D, e3_dead, 'Plus de cases libres ? Carte morte. Impossible de la recharger.', sfx=[(0.2, 'blip_lo')]),
    Scene(D, e3_collect, 'Alors on les gardait. Certains en ont encore un classeur.'),
])

R('T4', 'Pourquoi il fallait rembobiner les cassettes vidéo ?', ['rembobiner'], [
    Scene(D, e4_shop, 'Écrit dans tous les vidéoclubs.', big=big_shop),
    Scene(D, e4_inside, 'Dedans : un ruban magnétique enroulé sur deux bobines.'),
    Scene(D, e4_play, 'Le film passait devant la tête de lecture, d\'une bobine à l\'autre.', big=big_head, sfx=[(0.1, 'click')]),
    Scene(D, e4_end, 'À la fin du film, tout le ruban était à droite.'),
    Scene(D, e4_rewind, 'Pour revoir le début : rembobiner. Et attendre.', big=big_rw, sfx=[(0.1, 'click'), (0.2, 'rewind', 0.7)]),
])

R('T5', 'Souffler dans les cartouches, ça marchait vraiment ?', ['vraiment'], [
    Scene(D, e5_blow, 'Écran qui bug ? Réflexe : on soufflait dedans.', sfx=[(0.2, 'whoosh'), (1.0, 'whoosh')]),
    Scene(D, e5_dust, 'L\'idée : chasser la poussière des contacts dorés.'),
    Scene(D, e5_truth, 'En vrai ? Ça ne servait presque à rien.', sfx=[(0.4, 'blip_lo')]),
    Scene(D, e5_reinsert, 'Ce qui marchait : retirer et remettre. Les contacts se recalaient.', sfx=[(0.5, 'click'), (2.0, 'win', 0.5)]),
    Scene(D, e5_rust, 'Pire : l\'humidité du souffle faisait rouiller les contacts.'),
])

R('T6', 'Ton œil ne voit pas cette lumière. Ta caméra, si.', ['caméra'], [
    Scene(D, e6_eye, 'Appuie sur un bouton de la télécommande : rien ne s\'allume.', sfx=[(0.5, 'click'), (1.5, 'click')]),
    Scene(D, e6_cam, 'Filme-la avec ton téléphone : elle clignote !', sfx=[(0.3, 'click')]),
    Scene(D, e6_spectrum, 'C\'est de l\'infrarouge, une lumière trop « rouge » pour nos yeux.', big=big_spec),
    Scene(D, e6_code, 'Elle clignote en code : chaque bouton envoie son message.', sfx=[(0.1 + i * 0.12, 'tick', 0.4) for i in range(12)]),
    Scene(D, e6_phones, 'En 2005, les portables s\'envoyaient des sonneries comme ça. Collés.', big=big_irda),
])

R('T7', 'Pourquoi le flash de l\'appareil jetable sifflait ?', ['sifflait'], [
    Scene(D, e7_cam, 'Tu appuyais sur le bouton… « iiiiiiiiii ».', sfx=[(0.2, 'whine', 0.6)]),
    Scene(D, e7_charge, 'Une petite pile remplissait un condensateur.', big=big_charge),
    Scene(D, e7_whine, 'Le circuit vibrait si vite qu\'on l\'entendait siffler.', sfx=[(0.1, 'whine', 0.6), (1.6, 'whine', 0.6)]),
    Scene(D, e7_flash, 'Voyant allumé : tout était prêt. FLASH.', big=big_volts, sfx=[(0.9, 'click', 1.0), (0.92, 'pop')]),
    Scene(D, e7_roll, 'Puis une semaine d\'attente pour voir les photos.', big=big_27, sfx=[(0.1, 'flick'), (0.6, 'flick'), (1.1, 'flick')]),
])

R('T8', 'Comment le baladeur CD a arrêté de sauter ?', ['sauter'], [
    Scene(D, e8_walk, 'Tu marchais. Ça sautait.', big=big_skip, sfx=[(0.1, 'blip_lo'), (0.7, 'blip_lo'), (1.3, 'blip_lo')]),
    Scene(D, e8_laser, 'Un laser lisait le CD. Une secousse, il perdait sa place.'),
    Scene(D, e8_buffer, 'L\'antichoc : le lecteur lisait en avance et gardait de la musique en mémoire.', big=big_mem),
    Scene(D, e8_shock, 'Secousse ? Il jouait la mémoire le temps que le laser se replace.'),
    Scene(D, e8_batt, 'Le prix à payer : des piles vides beaucoup plus vite.'),
])

SFX_crackle = sfx_crackle
SFX_rewind = sfx_rewind
SFX_whine = sfx_whine

if __name__ == '__main__':
    px05.SND_EXTRA.update({'crackle': sfx_crackle, 'rewind': sfx_rewind, 'whine': sfx_whine})
    px05.main(REELS)
