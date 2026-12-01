"""Format « POV : … en 2005 » (pixel art)."""
import math, random
import px05
from px05 import Scene, P, SW, SH, snap, label
from props05 import *


# ------------------------------------------------------------------ scènes communes
def sc_school(px, t):
    sky(px, y1=200)
    cloud(px, 20 + int(t * 4), 50, 34)
    cloud(px, 120, 70, 26)
    px.r(10, 90, 170, 205, 'c', 'e')
    px.r(10, 82, 170, 92, 'x')
    for j in range(2):
        for i in range(5):
            px.r(20 + i * 30, 100 + j * 36, 38 + i * 30, 124 + j * 36, 'C', 'W')
    px.r(76, 170, 104, 205, 'k', 'K')
    px.e(80, 94, 100, 114, 'W', 'K')  # horloge
    px.l(90, 104, 90, 97, 'K')
    px.l(90, 104, 95, 106, 'K')
    px.r(0, 205, SW, SH, 'G')
    px.r(0, 205, SW, 210, 'D')
    # grille qui s'ouvre
    op = min(1, t / 1.2)
    for side in (0, 1):
        x0 = 0 if side == 0 else 90 + int(op * 80)
        x1 = 90 - int(op * 80) if side == 0 else SW
        for x in range(x0, x1, 6):
            px.l(x, 180, x, 290, 'N')
        if x1 > x0:
            px.l(x0, 184, x1, 184, 'N')
            px.l(x0, 280, x1, 280, 'N')
    for i, (kx, c) in enumerate(((40, 'b'), (120, 'R'), (70, 'q'))):
        if t > 0.6 + i * 0.25:
            kid(px, kx + int((t - 0.6) * 22) * (1 if i % 2 else -1), 236, t, col=c)


def big_school(big, lt):
    label(big, 'ÉCOLE', 90, 87, 34, fg=(255, 255, 255), bg=pix_navy())


def pix_navy():
    return px05.NAVY


def sc_bakery(px, t):
    sky(px, y1=120)
    px.r(0, 60, SW, 230, 'E', 'e')
    for i in range(9):
        px.r(i * 20, 60, i * 20 + 10, 82, 'R')
        px.r(i * 20 + 10, 60, i * 20 + 20, 82, 'W')
    px.poly([(0, 82)] + [(i * 10 + 5, 88 if i % 2 == 0 else 82) for i in range(19)] + [(SW, 82)], 'R')
    px.r(14, 96, 166, 196, 'y', 'k')
    px.r(14, 168, 166, 196, 'w', 'k')
    # viennoiseries en vitrine
    for i in range(5):
        x = 22 + i * 28
        px.e(x, 150, x + 22, 166, 'o', 'k')
        px.l(x + 6, 152, x + 6, 164, 'k')
        px.l(x + 14, 152, x + 14, 164, 'k')
    for i in range(4):
        x = 26 + i * 34
        px.r(x, 118, x + 20, 128, 'k', 'm')
    px.r(0, 230, SW, SH, 'G')
    # main qui tient la viennoiserie (POV)
    up = int(max(0, 1 - t / 0.5) * 60)
    hand(px, 96, 252 + up, 30)
    px.e(80, 232 + up, 140, 262 + up, 'o', 'k')
    px.l(96, 236 + up, 96, 258 + up, 'm')
    px.l(112, 236 + up, 112, 258 + up, 'm')
    px.l(126, 238 + up, 126, 256 + up, 'm')
    # bonbon
    if t > 0.9:
        px.r(40, 250, 60, 256, 'Y', 'o')
        px.poly([(36, 248), (40, 253), (36, 258)], 'Y')
        px.poly([(64, 248), (60, 253), (64, 258)], 'Y')


def sc_walk(px, t):
    sky(px, y1=220)
    cloud(px, 140 - int(t * 6), 40)
    off = int(snap(t, 12) * 40)
    for i in range(-1, 6):
        x = i * 46 - off % 46
        c = 'cpny'[(i + off // 46) % 4]
        px.r(x, 110, x + 40, 220, c, 'D')
        px.poly([(x - 4, 112), (x + 20, 86), (x + 44, 112)], 'x', 'r')
        px.r(x + 6, 130, x + 16, 146, 'C', 'W')
        px.r(x + 24, 130, x + 34, 146, 'C', 'W')
        px.r(x + 14, 190, x + 26, 220, 'k')
    px.r(0, 220, SW, 236, 'L')
    px.r(0, 236, SW, SH, 'h')
    for i in range(-1, 8):
        x = i * 30 - (off * 2) % 30
        px.r(x, 276, x + 16, 278, 'W')
    kid(px, 80, 198, t, col='b')


def sc_gouter(px, t):
    wall(px, 0, 230, 'y', 'c')
    window(px, 12, 70, 40, 46)
    crt_tv(px, 66, 112, 96, 74, t, 'cartoon')
    px.r(60, 186, 170, 230, 'k', 'm')
    table(px, 236)
    bowl(px, 30, 246)
    # tartine
    px.r(110, 250, 150, 258, 'e', 'k')
    px.r(112, 248, 148, 251, 'm')


def sc_pc(px, t):
    wall(px, 0, 250, 'n', 'C')
    pc_family(px, 26, 120, t, 'connect' if t < 1.6 else 'desktop')
    modem(px, 136, 108, t)
    floor_wood(px, 250)


def sc_chat(px, t):
    px.grad(0, 0, SW, SH, 'B', 'C')
    px.r(20, 60, 160, 240, 'L', 'b')
    px.r(20, 60, 160, 72, 'b')
    px.r(148, 62, 157, 70, 'R', 'W')
    names_on = min(7, int(t * 5))
    for k in range(7):
        y = 82 + k * 20
        on = k < names_on
        px.e(28, y, 38, y + 10, 'O' if on else 'G', 'K')
        px.r(44, y + 3, 44 + 40 + (k * 13) % 50, y + 7, 'D' if on else 'G')
    # popup
    if t > 1.2:
        k = min(1, (t - 1.2) / 0.2)
        y = int(320 - k * 70)
        px.r(70, y, 176, y + 40, 'c', 'b')
        px.r(70, y, 176, y + 8, 'b')
        px.e(78, y + 14, 92, y + 28, 'O', 'K')
        px.r(98, y + 16, 160, y + 19, 'D')
        px.r(98, y + 24, 140, y + 27, 'G')


def sc_phone(px, t):
    wall(px, 0, 230, 'c', 'E')
    px.r(40, 180, 140, 196, 'w', 'k')
    px.r(46, 196, 50, 300, 'k')
    px.r(130, 196, 134, 300, 'k')
    handset(px, 70, 146, ring=(int(t * 2) % 2 == 0), t=t)
    px.l(110, 166, 150, 200, 'K')
    px.l(150, 200, 150, 230, 'K')
    floor_wood(px, 230)
    # prise / modem débranché
    px.r(146, 230, 158, 240, 'W', 'G')


# ------------------------------------------------------------------ scènes décembre
def sc_catalogue(px, t):
    floor_wood(px, 0)
    px.r(20, 40, 160, 250, 'W', 'G')
    px.r(20, 40, 160, 58, 'R')
    for j in range(3):
        for i in range(2):
            x, y = 30 + i * 66, 66 + j * 60
            px.r(x, y, x + 56, y + 50, 'n', 'L')
            [gift_robot, gift_console, gift_doll, gift_car, gift_lego, gift_book][j * 2 + i](px, x + 8, y + 6, t)
    # cercles au feutre
    circled = [(0, 1), (1, 0), (2, 1)]
    n = min(3, int(t / 0.6))
    for k in range(n):
        j, i = circled[k]
        x, y = 30 + i * 66, 66 + j * 60
        for a in range(0, 360, 12):
            px.pt(x + 28 + 31 * math.cos(math.radians(a)), y + 25 + 28 * math.sin(math.radians(a)), 'R')
            px.pt(x + 28 + 32 * math.cos(math.radians(a)), y + 25 + 29 * math.sin(math.radians(a)), 'R')
    # feutre
    px.r(130, 250, 140, 300, 'R', 'K')
    px.poly([(130, 250), (140, 250), (135, 240)], 'k')


def gift_robot(px, x, y, t):
    px.r(x + 12, y + 4, x + 28, y + 16, 'L', 'D'); px.r(x + 8, y + 18, x + 32, y + 36, 'g', 'D'); px.pt(x + 16, y + 9, 'R'); px.pt(x + 24, y + 9, 'R')


def gift_console(px, x, y, t):
    px.r(x + 4, y + 8, x + 36, y + 30, 'v', 'K'); px.r(x + 12, y + 12, x + 28, y + 24, 'n'); px.r(x + 6, y + 16, x + 9, y + 19, 'K'); px.e(x + 30, y + 15, x + 33, y + 18, 'R')


def gift_doll(px, x, y, t):
    px.e(x + 14, y + 2, x + 26, y + 14, 'Y'); px.poly([(x + 20, y + 14), (x + 8, y + 38), (x + 32, y + 38)], 'p', 'K')


def gift_car(px, x, y, t):
    px.r(x + 4, y + 18, x + 38, y + 28, 'R', 'K'); px.r(x + 12, y + 10, x + 28, y + 18, 'R', 'K'); px.e(x + 6, y + 24, x + 14, y + 32, 'K'); px.e(x + 28, y + 24, x + 36, y + 32, 'K')


def gift_lego(px, x, y, t):
    for i, c in enumerate('RYBO'):
        px.r(x + 4 + i * 8, y + 30 - i * 6, x + 18 + i * 8, y + 36 - i * 6, c, 'K')


def gift_book(px, x, y, t):
    px.r(x + 8, y + 4, x + 34, y + 36, 'q', 'K'); px.r(x + 12, y + 10, x + 30, y + 14, 'Y')


def sc_advent(px, t):
    wall(px, 0, SH, 'r', 'x')
    px.r(16, 40, 164, 270, 'F', 'f')
    for j in range(6):
        for i in range(4):
            n = j * 4 + i + 1
            x, y = 24 + i * 35, 52 + j * 35
            px.r(x, y, x + 28, y + 28, 'f', 'y')
    # case du jour qui s'ouvre
    x, y = 24 + 1 * 35, 52 + 1 * 35
    op = min(1, max(0, (t - 0.5) / 0.5))
    px.r(x, y, x + 28, y + 28, 'k')
    px.e(x + 6, y + 6, x + 22, y + 22, 'm', 'k')
    px.r(x + 10, y + 12, x + 18, y + 16, 'k')
    w = int(28 * (1 - op))
    if w > 0:
        px.r(x, y, x + w, y + 28, 'f', 'Y')
    # main
    hand(px, 60, 120 + int(op * 120), 30)


def big_advent(big, lt):
    pass


def sc_snow_window(px, t):
    wall(px, 0, SH, 'c', 'E')
    window(px, 30, 50, 120, 150, t, snowy=True)
    px.r(20, 204, 160, 214, 'W', 'L')
    # radiateur
    px.r(40, 230, 140, 270, 'L', 'G')
    for x in range(46, 140, 8):
        px.l(x, 232, x, 268, 'G')
    # bol de chocolat chaud qui fume
    px.e(66, 192, 92, 204, 'x', 'r')
    for k in range(3):
        yy = 186 - int((t * 20 + k * 7) % 20)
        px.pt(72 + k * 6 + int(math.sin(t * 4 + k) * 2), yy, 'W')


def sc_tree(px, t):
    wall(px, 0, 240, 'q', 'F')
    window(px, 120, 60, 44, 60, t, snowy=True, nightsky=True)
    tree_xmas(px, 66, 90, t, 110)
    floor_wood(px, 240)
    gift(px, 30, 214, 22, 18, 'R')
    gift(px, 60, 220, 16, 14, 'B', 'W')
    gift(px, 84, 210, 26, 22, 'Y', 'R')


def sc_tv_film(px, t):
    wall(px, 0, 230, 'S', 'N')
    crt_tv(px, 30, 90, 120, 92, t, 'film')
    px.r(24, 182, 156, 230, 'k', 'm')
    floor_wood(px, 230)
    # plaid / canapé au premier plan
    px.r(0, 262, SW, SH, 'x', 'r')
    for x in range(0, SW, 12):
        px.l(x, 262, x + 12, SH, 'r')


def sc_table_noel(px, t):
    wall(px, 0, 160, 'r', 'x')
    px.r(0, 160, SW, SH, 'W')
    for x in range(0, SW, 10):
        px.l(x, 160, x, SH, 'n')
    # assiettes
    for i in range(3):
        x = 20 + i * 54
        px.e(x, 200, x + 40, 224, 'L', 'G')
        px.e(x + 8, 205, x + 32, 219, 'W')
    # dinde
    px.e(60, 236, 120, 276, 'o', 'k')
    px.e(70, 240, 110, 262, 'w')
    # bougies
    for x in (30, 150):
        px.r(x, 170, x + 4, 196, 'W', 'L')
        px.e(x - 1, 162 - int(math.sin(t * 10) * 1), x + 5, 170, 'Y')
    # horloge : 23h…
    px.e(70, 40, 110, 80, 'W', 'K')
    a = -math.pi / 2 + min(1, t / 2.2) * math.pi * 0.95
    px.l(90, 60, 90 + int(14 * math.cos(a)), 60 + int(14 * math.sin(a)), 'K')
    px.l(90, 60, 90, 48, 'K')


def sc_gifts_open(px, t):
    floor_wood(px, 0)
    tree_xmas(px, 140, 30, t, 90)
    # papier déchiré partout
    rr = random.Random(5)
    for i in range(20):
        x, y = rr.randint(0, 170), rr.randint(150, 310)
        px.r(x, y, x + rr.randint(4, 12), y + rr.randint(3, 8), rr.choice('RBYp'))
    # boîte ouverte avec console
    px.r(40, 170, 110, 230, 'R', 'K')
    px.poly([(40, 170), (30, 150), (100, 150), (110, 170)], 'x', 'K')
    gift_console(px, 52, 176, t)
    # étiquette « piles non fournies »
    if t > 0.9:
        px.r(54, 240, 126, 262, 'W', 'K')
        px.r(60, 246, 70, 256, 'x')
        px.l(60, 246, 70, 256, 'W')


def big_piles(big, lt):
    if lt > 0.9:
        label(big, 'Piles non fournies', 92, 251, 46, fg=(224, 67, 58), bg=(255, 255, 255))


# ------------------------------------------------------------------ mercredi / chambre / soir
def sc_wake(px, t):
    wall(px, 0, 260, 'p', 'c')
    window(px, 110, 50, 50, 60)
    # lit
    px.r(10, 180, 130, 230, 'b', 'N')
    px.r(10, 170, 40, 196, 'W', 'L')
    px.r(36, 186, 130, 230, 'B', 'b')
    # radio-réveil
    px.r(140, 196, 172, 214, 'K')
    px.r(143, 200, 169, 210, 'x')
    floor_wood(px, 260)


def big_wake(big, lt):
    label(big, '9:47', 150, 205, 50, fg=(255, 80, 60), bg=(16, 18, 28))


def sc_cereal(px, t):
    wall(px, 0, 220, 'y', 'c')
    crt_tv(px, 50, 60, 90, 72, t, 'cartoon')
    table(px, 220)
    px.r(20, 160, 54, 218, 'o', 'K')  # boîte de céréales
    px.e(26, 172, 48, 194, 'Y')
    px.e(70, 236, 130, 256, 'W', 'G')
    for i in range(10):
        rr = random.Random(i)
        cx, cy = 76 + rr.randint(0, 46), 236 + rr.randint(0, 8)
        px.e(cx, cy, cx + 4, cy + 4, 'o')
    px.r(128, 226, 134, 262, 'L', 'G')


def sc_console_bed(px, t):
    wall(px, 0, 320, 'N', 'b')
    px.r(0, 200, SW, SH, 'B', 'b')
    # console portable tenue en main
    px.r(36, 140, 144, 220, 'v', 'K')
    px.r(62, 150, 118, 192, 'h', 'K')
    px.r(66, 154, 114, 188, 'O' if True else 'n')
    rr = random.Random(int(t * 8))
    px.r(66, 180, 114, 188, 'F')
    bx = 70 + int((t * 30) % 40)
    px.r(bx, 172 - int(abs(math.sin(t * 6)) * 10), bx + 5, 179 - int(abs(math.sin(t * 6)) * 10), 'R')
    px.r(46, 170, 50, 182, 'K'); px.r(42, 174, 54, 178, 'K')
    px.e(126, 168, 134, 176, 'R'); px.e(132, 176, 140, 184, 'R')
    # voyant batterie
    px.pt(56, 156, 'x' if int(t * 3) % 2 else 'K')
    hand(px, 24, 200, 24)
    hand(px, 132, 200, 24, flip=True)


def sc_dinner(px, t):
    wall(px, 0, 200, 'c', 'E')
    table(px, 200, 'x')
    px.e(60, 222, 120, 250, 'W', 'G')
    px.e(70, 226, 110, 244, 'Y')
    for i in range(6):
        px.r(76 + i * 5, 230, 78 + i * 5, 240, 'o')
    # la porte et la voix
    px.r(10, 60, 50, 200, 'k', 'm')
    px.e(42, 130, 46, 134, 'Y')


def sc_flashlight(px, t):
    px.r(0, 0, SW, SH, 'S')
    # couette
    px.poly([(0, 120), (90, 90), (SW, 120), (SW, SH), (0, SH)], 'N')
    # cône de lampe
    for k in range(70):
        w = int(k * 0.8)
        y = 260 - k * 2
        px.l(60 - w, y, 60 + w, y, 'y' if (k + int(t * 20)) % 9 else 'Y')
    px.r(52, 260, 68, 300, 'R', 'K')
    # livre / BD
    px.r(40, 160, 120, 210, 'W', 'K')
    px.l(80, 160, 80, 210, 'G')
    for j in range(4):
        px.r(46, 166 + j * 10, 74, 172 + j * 10, 'n', 'L')
        px.r(86, 166 + j * 10, 114, 172 + j * 10, 'n', 'L')


def sc_mp3_sms(px, t):
    px.r(0, 0, SW, SH, 'S')
    px.poly([(0, 150), (90, 120), (SW, 150), (SW, SH), (0, SH)], 'N')
    phone_flip(px, 76, 140, True, 'sms', t, 'L')
    px.r(78, 145, 96, 162, 'n')
    mp3(px, 30, 180, t)


def sc_bigphone(px, t):
    px.r(0, 0, SW, SH, 'S')
    px.poly([(0, 230), (90, 200), (SW, 230), (SW, SH), (0, SH)], 'N')
    px05.zoom(px, lambda q: phone_flip(q, 0, 0, True, 'sms', t, 'L'), 23, 61, 56, 90, 3)
    hand(px, 40, 270, 30)


def sc_lamp(px, t):
    wall(px, 0, 250, 'v', 'p')
    px05.zoom(px, lambda q: lava_lamp(q, 1, 4, t), 17, 43, 56, 70, 4)
    px.r(30, 242, 150, 250, 'w', 'k')
    floor_wood(px, 250)


def sc_bigmp3(px, t):
    px.r(0, 0, SW, SH, 'S')
    px.poly([(0, 230), (90, 200), (SW, 230), (SW, SH), (0, SH)], 'N')
    px05.zoom(px, lambda q: mp3(q, 0, 0, t), 13, 45, 64, 70, 4)
    for k in range(3):
        if int(t * 3 + k) % 3 == 0:
            px.pt(40 + k * 4, 90 - k * 10, 'y'); px.pt(41 + k * 4, 90 - k * 10, 'y')


def big_sms(big, lt):
    label(big, 'slt tu dor ?', 90, 66, 64, fg=px05.NAVY, bg=(255, 255, 255))


def big_forfait(big, lt):
    label(big, 'Crédit restant : 0,12 €', 90, 66, 52, fg=(255, 255, 255), bg=(224, 67, 58))


def sc_sledge(px, t):
    sky(px, 'n', 'W', SH)
    px.poly([(0, 120), (SW, 200), (SW, SH), (0, SH)], 'W')
    px.l(0, 120, SW, 200, 'n')
    snow(px, t, 40)
    p = min(1, t / 1.8)
    x = int(10 + p * 140)
    y = int(120 + p * 80) - 14
    px.r(x - 2, y + 10, x + 22, y + 13, 'x', 'r')
    kid(px, x + 4, y - 10, 0, walk=False, col='R', bag=False)
    for k in range(3):
        px.pt(x - 6 - k * 6, y + 12 - k * 3, 'n')


def sc_snowball(px, t):
    sky(px, 'n', 'W', 150)
    px.r(0, 150, SW, SH, 'W')
    snow(px, t, 50, 3)
    # bonhomme de neige
    px.e(110, 160, 160, 210, 'W', 'n')
    px.e(118, 126, 152, 162, 'W', 'n')
    px.e(124, 100, 146, 128, 'W', 'n')
    px.poly([(134, 112), (146, 115), (134, 117)], 'o')
    px.r(122, 92, 148, 100, 'K')
    # boule qui vole
    p = (t * 1.4) % 1
    bx, by = int(20 + p * 100), int(240 - math.sin(p * math.pi) * 90)
    px.e(bx, by, bx + 8, by + 8, 'W', 'n')
    hand(px, 0, 270, 30)


def sc_back_school(px, t):
    night(px, 220, t)
    px.r(0, 220, SW, SH, 'h')
    # réveil 7h
    px.r(50, 100, 130, 150, 'K')
    px.r(56, 106, 124, 144, 'x')
    if int(t * 4) % 2:
        for k in range(3):
            px.l(40 - k * 3, 100 + k * 6, 46, 104 + k * 5, 'Y')
            px.l(140 + k * 3, 100 + k * 6, 134, 104 + k * 5, 'Y')
    cartable(px, 76, 260)


def big_back(big, lt):
    label(big, '7:00', 90, 125, 64, fg=(255, 80, 60), bg=(16, 18, 28))


# ------------------------------------------------------------------ vendredi soir
def sc_pizza(px, t):
    wall(px, 0, 200, 'y', 'c')
    table(px, 200)
    px.e(30, 210, 150, 280, 'o', 'k')
    px.e(38, 216, 142, 274, 'x')
    rr = random.Random(2)
    for i in range(14):
        x, y = rr.randint(48, 128), rr.randint(222, 262)
        px.e(x, y, x + 8, y + 6, 'Y' if i % 3 else 'r')
    # part qui part
    if t > 0.8:
        k = min(1, (t - 0.8) / 0.6)
        px.poly([(90, 245), (142, 230 - int(k * 80)), (142, 260 - int(k * 80))], 'Y', 'o')


def sc_videoclub(px, t):
    px.r(0, 0, SW, SH, 'S')
    px.r(0, 40, SW, 64, 'x')
    for j in range(4):
        px.r(6, 40 + j * 62, 174, 44 + j * 62, 'k')
        for i in range(8):
            x = 10 + i * 20
            c = 'RBYvqoxp'[(i + j * 3) % 8]
            px.r(x, 46 + j * 62, x + 16, 100 + j * 62, c, 'K')
            px.r(x + 3, 50 + j * 62, x + 13, 60 + j * 62, 'W')
    # boîte vide (déjà louée)
    j, i = 1, 3
    x = 10 + i * 20
    px.r(x, 46 + j * 62, x + 16, 100 + j * 62, 'h', 'K')


def big_videoclub(big, lt):
    label(big, 'VIDÉO CLUB', 90, 52, 52, fg=(255, 255, 255), bg=(150, 32, 36))


def sc_sleepover(px, t):
    px.r(0, 0, SW, SH, 'S')
    crt_tv(px, 50, 60, 80, 64, t, 'film')
    for i, c in enumerate('RBqp'):
        x = 10 + i * 42
        px.e(x, 200, x + 38, 300, c, 'K')
        px.e(x + 8, 190, x + 30, 210, 'W', 'L')
    # bol de pop-corn
    px.poly([(70, 160), (110, 160), (104, 190), (76, 190)], 'R', 'W')
    for i in range(12):
        rr = random.Random(i)
        cx, cy = 72 + rr.randint(0, 30), 150 + rr.randint(0, 10)
        px.e(cx, cy, cx + 6, cy + 6, 'y')


# ------------------------------------------------------------------ chambre d'ado
def sc_room(px, t, focus=0):
    wall(px, 0, 250, 'v', 'p')
    # poster
    px.r(14, 30, 64, 100, 'Y', 'K')
    px.r(18, 34, 60, 70, 'o')
    px.e(26, 40, 52, 66, 'x')
    # étagère
    px.r(80, 70, 170, 74, 'k')
    for i in range(6):
        px.r(84 + i * 10, 50, 92 + i * 10, 70, 'RBYqox'[i], 'K')
    lava_lamp(px, 140, 120, t)
    px.r(110, 158, 170, 164, 'w', 'k')
    # lit
    px.r(0, 190, 100, 250, 'b', 'N')
    px.r(0, 180, 30, 204, 'W', 'L')
    phone_flip(px, 120, 128, False, t=t)
    floor_wood(px, 250)
    # CD par terre
    for i in range(3):
        px.r(110 + i * 14, 280 - i * 3, 124 + i * 14, 294 - i * 3, 'n', 'G')


REELS = {}


def R(name, hook, hl, scenes, **kw):
    REELS[name] = dict(name=name, hook=hook, hl=tuple(w.lower() for w in hl), scenes=scenes, **kw)


R('P1', "POV : tu sors de l'école en 2005", ['2005'], [
    Scene(2.6, sc_school, '16h30. La sonnerie.', sfx=[(0.05, 'bell', 0.7)], big=big_school),
    Scene(2.4, sc_bakery, 'Pain au chocolat + un bonbon avec la monnaie', sfx=[(0.9, 'pop')]),
    Scene(2.2, sc_walk, 'Le cartable de 8 kilos', sfx=[(0.1, 'step', 0.4), (0.9, 'step', 0.4), (1.7, 'step', 0.4)]),
    Scene(2.4, sc_gouter, 'Goûter devant les dessins animés', sfx=[(0.1, 'click')]),
    Scene(2.6, sc_pc, '« Je peux aller sur l\'ordi ? »', sfx=[(0.1, 'dial', 0.6), (0.9, 'screech', 0.5), (1.7, 'boot', 0.6)]),
    Scene(2.6, sc_chat, 'Toute la classe en ligne. Que tu venais de quitter.', sfx=[(1.2, 'msn')]),
    Scene(2.2, sc_phone, '« LIBÈRE LA LIGNE, J\'ATTENDS UN APPEL ! »', sfx=[(0.0, 'phone', 0.6)]),
], music=dict(bpm=124))

R('P2', "Décembre en 2005", ['2005'], [
    Scene(2.6, sc_catalogue, 'Le catalogue de jouets, entouré au feutre', sfx=[(0.6, 'tick'), (1.2, 'tick'), (1.8, 'tick')]),
    Scene(2.4, sc_advent, 'Une case par jour. (Ou trois.)', sfx=[(0.6, 'pop')]),
    Scene(2.4, sc_snow_window, 'Il neige. Tu colles ton nez à la vitre.', sfx=[]),
    Scene(2.6, sc_tree, 'La guirlande qui clignote en 3 modes', sfx=[(0.3, 'blip'), (1.3, 'blip')]),
    Scene(2.4, sc_tv_film, 'Le même téléfilm de Noël tous les ans', sfx=[]),
    Scene(2.4, sc_pc, 'Et l\'écran de veille du PC familial', sfx=[(0.1, 'boot', 0.5)]),
], music=dict(bpm=104, prog=((48, 'maj'), (53, 'maj'), (55, 'maj'), (48, 'maj'))))

R('P3', "Le 24 décembre en 2005", ['24', 'décembre'], [
    Scene(2.6, sc_table_noel, 'Le repas dure 4 heures', sfx=[]),
    Scene(2.4, sc_tv_film, 'La télé allumée pour personne', sfx=[(0.1, 'click')]),
    Scene(2.6, sc_tree, 'Interdit de toucher les cadeaux avant minuit', sfx=[(0.3, 'blip')]),
    Scene(2.8, sc_gifts_open, 'Minuit : la console. Et…', sfx=[(0.2, 'whoosh'), (0.9, 'blip_lo')], big=big_piles),
    Scene(2.6, sc_console_bed, '…tu joues jusqu\'à 3h, sous la couette', sfx=[(0.2, 'blip'), (1.0, 'blip'), (1.8, 'blip')]),
], music=dict(bpm=100, prog=((48, 'maj'), (45, 'min'), (53, 'maj'), (55, 'maj'))))

R('P4', "Le mercredi en 2005", ['mercredi'], [
    Scene(2.4, sc_wake, 'Pas d\'école. Réveil à 9h47.', big=big_wake),
    Scene(2.4, sc_cereal, 'Céréales devant les dessins animés', sfx=[(0.2, 'click')]),
    Scene(2.6, sc_pc, '« 30 minutes d\'ordi, pas plus »', sfx=[(0.1, 'boot', 0.6)]),
    Scene(2.6, sc_console_bed, '3 heures plus tard…', sfx=[(0.3, 'blip'), (1.2, 'blip')]),
    Scene(2.4, sc_phone, 'Ton pote appelle sur le fixe', sfx=[(0.0, 'phone', 0.6)]),
    Scene(2.4, sc_dinner, '« À TABLE ! » (3e fois)', sfx=[(0.2, 'thump')]),
], music=dict(bpm=128))

R('P5', "Il est 22h en 2005", ['22h'], [
    Scene(2.4, sc_flashlight, 'Lampe torche sous la couette', sfx=[(0.1, 'click')]),
    Scene(2.8, sc_bigphone, 'Un SMS qui coûte cher', sfx=[(0.3, 'ring', 0.5)], big=big_sms),
    Scene(2.6, sc_bigphone, 'Forfait bloqué. Réponse impossible.', big=big_forfait),
    Scene(2.4, sc_lamp, 'La lampe à lave pour l\'ambiance', sfx=[]),
    Scene(2.4, sc_dinner, 'Un parent ouvre la porte. Tu fais semblant de dormir.', sfx=[(0.1, 'thump')]),
], music=dict(bpm=92, prog=((45, 'min'), (41, 'maj'), (43, 'maj'), (40, 'min'))))

R('P6', "Les vacances de Noël en 2005", ['noël'], [
    Scene(2.4, sc_wake, 'Grasse mat\' tous les jours', big=big_wake),
    Scene(2.6, sc_console_bed, 'La console du 25, sans pause', sfx=[(0.2, 'blip'), (1.0, 'blip')]),
    Scene(2.4, sc_sledge, 'Luge sur un sac poubelle', sfx=[(0.1, 'whoosh')]),
    Scene(2.4, sc_snowball, 'Bataille de boules de neige', sfx=[(0.6, 'thump')]),
    Scene(2.4, sc_snow_window, 'Chocolat chaud. Doigts gelés.'),
    Scene(2.4, sc_back_school, 'Et la rentrée. Déjà.', sfx=[(0.0, 'bell', 0.5)], big=big_back),
], music=dict(bpm=116, prog=((48, 'maj'), (53, 'maj'), (45, 'min'), (55, 'maj'))))

R('P7', "Vendredi soir en 2005", ['vendredi'], [
    Scene(2.4, sc_pizza, 'Pizza devant la télé', sfx=[(0.8, 'pop')]),
    Scene(2.6, sc_videoclub, 'Le vidéoclub. Le film que tu voulais est déjà loué.', big=big_videoclub),
    Scene(2.4, sc_tv_film, 'Tu prends le même que la semaine dernière', sfx=[(0.1, 'click')]),
    Scene(2.6, sc_sleepover, 'Soirée pyjama. Personne ne dort.', sfx=[(0.5, 'pop'), (1.2, 'pop')]),
    Scene(2.4, sc_chat, '1h du mat\', encore tout le monde en ligne', sfx=[(1.2, 'msn')]),
], music=dict(bpm=120))

R('P8', "Ta chambre en 2005", ['2005'], [
    Scene(2.6, sc_room, 'Le poster du groupe du moment'),
    Scene(2.4, sc_lamp, 'La lampe à lave (hypnotisante)'),
    Scene(2.4, sc_bigmp3, 'Le lecteur MP3 de 512 Mo'),
    Scene(2.4, sc_console_bed, 'La console sous l\'oreiller', sfx=[(0.3, 'blip')]),
    Scene(2.4, sc_flashlight, 'Les BD lues 40 fois', sfx=[(0.1, 'click')]),
    Scene(2.2, sc_pc, 'Et l\'ordi… dans le salon, évidemment', sfx=[(0.1, 'boot', 0.6)]),
], music=dict(bpm=110))

if __name__ == '__main__':
    px05.main(REELS)
