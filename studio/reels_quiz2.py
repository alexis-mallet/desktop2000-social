"""Quiz « Devine l'objet », version courte (série du 16/12) : 3 objets x 3,2 s, coupe toutes les 0,8 s,
mouvement dès la 1re image, sans son généré par code (rendu avec SILENT=1)."""
import math
from PIL import Image
import px05
from px05 import Scene, SW, SH, zoom, pill, NAVY
from props05 import *
from reels_quiz import OBJ, T_AWARE, BGS


def floppy(px, x, y, t=0.0):
    px.r(x, y, x + 40, y + 40, 'B', 'K')
    px.r(x + 9, y, x + 31, y + 13, 'h', 'K')
    px.r(x + 23, y + 2, x + 28, y + 11, 'g')
    px.r(x + 6, y + 19, x + 34, y + 40, 'W', 'K')
    for i in range(3):
        px.l(x + 9, y + 25 + i * 5, x + 31, y + 25 + i * 5, 'x')


def cd_rom(px, x, y, t=0.0):
    px.e(x, y, x + 44, y + 44, 'h', 'K')
    px.e(x + 4, y + 4, x + 40, y + 40, 'C', 'p')
    px.e(x + 8, y + 8, x + 24, y + 24, 'W')
    px.e(x + 17, y + 17, x + 27, y + 27, 'h', 'K')
    px.e(x + 20, y + 20, x + 24, y + 24, 'K')


def calculatrice(px, x, y, t=0.0):
    px.r(x, y, x + 30, y + 48, 'D', 'K')
    px.r(x + 4, y + 4, x + 26, y + 13, 'g', 'K')
    px.l(x + 8, y + 9, x + 22, y + 9, 'K')
    for r in range(4):
        for c in range(4):
            px.r(x + 4 + c * 6, y + 17 + r * 7, x + 8 + c * 6, y + 21 + r * 7, 'O' if c == 3 else 'W', 'K')


def stylo4(px, x, y, t=0.0):
    px.r(x, y, x + 14, y + 56, 'W', 'K')
    for i, c in enumerate('BRGK'):
        px.r(x + 1 + i * 3, y - 8, x + 3 + i * 3, y, c)
    px.poly([(x, y + 56), (x + 14, y + 56), (x + 7, y + 66)], 'W', 'K')
    px.pt(x + 7, y + 66, 'K')


OBJ2 = dict(OBJ)
OBJ2.update({
    'disquette': (floppy, 41, 41, 'La disquette'),
    'cd': (cd_rom, 45, 45, 'Le CD gravé'),
    'calc': (calculatrice, 31, 49, 'La calculatrice'),
    'stylo': (lambda q, x, y, t: stylo4(q, x, y + 9, t), 15, 77, 'Le stylo 4 couleurs'),
    'modem': (lambda q, x, y, t: modem(q, x, y, t), 36, 12, 'Le modem'),
    'cartable': (lambda q, x, y, t: cartable(q, x, y), 26, 22, 'Le cartable'),
})
T2 = T_AWARE | {'disquette', 'cd', 'calc', 'stylo', 'modem', 'cartable'}
BLOCKS = [(0.0, 24), (0.8, 12), (1.6, 6), (2.4, 1)]
DUR = 3.2


def obj_scene(key, n, total, bgc):
    fn, w, h, name = OBJ2[key]
    k = max(1, min(6, round(min(150 / w, 150 / h))))

    def draw(px, t):
        px.grad(0, 0, SW, SH, *bgc)
        bob = int(round(3 * math.sin(t * 7)))  # mouvement dès la 1re image
        zoom(px, lambda q: fn(q, 0, 0, t) if key in T2 else fn(q, 0, 0), w + 1, h + 1,
             90 - (w + 1) * k // 2, 160 - (h + 1) * k // 2 + bob, k)
        b = [bs for (st, bs) in BLOCKS if t >= st][-1]
        if b > 1:
            small = px.im.resize((max(1, SW // b), max(1, SH // b)), Image.BILINEAR)
            px.im.paste(small.resize((SW, SH), Image.NEAREST))

    def big(bigim, t):
        if t < 2.4:
            pill(bigim, f'{n}/{total}  ·  {3 - int(t / 0.8)}', 1470, 60, fg=NAVY, bg=(255, 255, 255))
        else:
            pill(bigim, name, 1470, 66, fg=(255, 255, 255), bg=(224, 67, 58))

    return Scene(DUR, draw, '', sfx=[], big=big)


REELS = {}


def R(name, hook, keys, hl=()):
    i = len(REELS)
    REELS[name] = dict(name=name, hook=hook, hl=tuple(hl), hook_size=70, music=None,
                       scenes=[obj_scene(k, j + 1, len(keys), BGS[(i + j) % len(BGS)]) for j, k in enumerate(keys)])


R('Q7', 'Devine l\'objet avant qu\'il soit net', ['disquette', 'tamago', 'remote'], ['devine'])
R('Q8', 'Si tu reconnais les 3, t\'as grandi en 2005', ['cd', 'walkman', 'clapet'], ['3', '2005'])
R('Q9', 'Seuls ceux nés avant 1998 trouvent les 3', ['modem', 'telecarte', 'k7'], ['1998', '3'])
R('Q10', 'Devine l\'objet avant qu\'il soit net', ['calc', 'lava', 'vhs'], ['devine'])
R('Q11', 'Si tu reconnais les 3, t\'as grandi en 2005', ['stylo', 'discman', 'jetable'], ['3', '2005'])
R('Q12', 'Seuls ceux nés avant 1998 trouvent les 3', ['cartable', 'souris', 'console'], ['1998', '3'])
R('Q13', 'Devine l\'objet avant qu\'il soit net', ['mp3', 'radio', 'fixe'], ['devine'])
R('Q14', 'Si tu reconnais les 3, t\'as grandi en 2005', ['cartouche', 'yoyo', 'tele'], ['3', '2005'])

if __name__ == '__main__':
    px05.main(REELS)
