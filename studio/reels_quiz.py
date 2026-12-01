"""Format « Devine l'objet » : un objet des années 2000 pixelisé qui devient net, 3 objets par Reel."""
import math, random
from PIL import Image
import px05
from px05 import Scene, P, SW, SH, label, zoom, pill, NAVY, YEL
from props05 import *


def k7_audio(px, x, y, t=0.0):
    px.r(x, y, x + 50, y + 32, 'h', 'K')
    px.r(x + 4, y + 3, x + 46, y + 14, 'W')
    px.l(x + 6, y + 7, x + 40, y + 7, 'x')
    px.r(x + 10, y + 15, x + 40, y + 25, 'K', 'g')
    for cx in (x + 17, x + 33):
        px.e(cx - 4, y + 16, cx + 4, y + 24, 'W', 'K')
    px.poly([(x + 10, y + 32), (x + 14, y + 26), (x + 36, y + 26), (x + 40, y + 32)], 'g', 'K')
    # crayon
    px.l(x + 33, y + 20, x + 60, y - 10, 'Y'); px.l(x + 34, y + 20, x + 61, y - 10, 'Y'); px.l(x + 35, y + 20, x + 62, y - 10, 'o')


def yoyo(px, x, y, t=0.0):
    px.e(x, y + 20, x + 30, y + 50, 'x', 'K')
    px.e(x + 8, y + 28, x + 22, y + 42, 'R', 'r')
    px.l(x + 15, y + 35, x + 15, y, 'W')
    px.r(x + 12, y - 4, x + 18, y, 'W')


def radio_clock(px, x, y, t=0.0):
    px.r(x, y, x + 50, y + 28, 'K', 'h')
    px.r(x + 4, y + 4, x + 46, y + 18, 'K')
    for i, ch in enumerate((1, 1, 0, 1)):
        px.r(x + 7 + i * 10, y + 6, x + 13 + i * 10, y + 16, 'x')
        px.r(x + 8 + i * 10, y + 8, x + 12 + i * 10, y + 14, 'K')
    px.pt(x + 25, y + 9, 'x'); px.pt(x + 25, y + 13, 'x')
    for i in range(6):
        px.l(x + 6 + i * 7, y + 21, x + 6 + i * 7, y + 26, 'g')


def console_port(px, x, y, t=0.0):
    px.r(x, y, x + 34, y + 52, 'v', 'K')
    px.r(x + 4, y + 4, x + 30, y + 24, 'h', 'K')
    px.r(x + 7, y + 7, x + 27, y + 21, 'O')
    px.r(x + 6, y + 32, x + 8, y + 40, 'K'); px.r(x + 3, y + 35, x + 11, y + 37, 'K')
    px.e(x + 22, y + 32, x + 27, y + 37, 'R'); px.e(x + 26, y + 28, x + 31, y + 33, 'R')


def ball_mouse(px, x, y, t=0.0):
    px.e(x, y, x + 30, y + 46, 'E', 'D')
    px.l(x + 15, y + 1, x + 15, y + 16, 'D')
    px.l(x + 2, y + 16, x + 28, y + 16, 'D')
    px.l(x + 15, y, x + 15, y - 14, 'K')
    px.l(x + 15, y - 14, x + 24, y - 20, 'K')


OBJ = {
    'tamago': (tamago, 31, 42, 'L\'animal virtuel'),
    'walkman': (walkman, 41, 29, 'Le baladeur cassette'),
    'telecarte': (telecarte, 55, 35, 'La télécarte'),
    'k7': (k7_audio, 64, 44, 'La cassette… et le crayon'),
    'clapet': (lambda q, x, y, t: phone_flip(q, x, y, True, 'sms', t, 'L'), 23, 61, 'Le téléphone à clapet'),
    'lava': (lava_lamp, 17, 43, 'La lampe à lave'),
    'discman': (discman, 61, 61, 'Le baladeur CD'),
    'cartouche': (cartridge, 37, 41, 'La cartouche de jeu'),
    'mp3': (mp3, 13, 45, 'Le lecteur MP3'),
    'jetable': (lambda q, x, y, t: camera_disposable(q, x, y + 4, True, t), 51, 33, 'L\'appareil photo jetable'),
    'vhs': (vhs, 47, 27, 'La cassette vidéo'),
    'fixe': (handset, 41, 31, 'Le téléphone fixe'),
    'yoyo': (yoyo, 31, 51, 'Le yo-yo'),
    'radio': (radio_clock, 51, 29, 'Le radio-réveil'),
    'console': (console_port, 35, 53, 'La console portable'),
    'souris': (ball_mouse, 31, 47, 'La souris à boule'),
    'tele': (lambda q, x, y, t: crt_tv(q, x, y, 70, 56, t, 'cartoon'), 71, 57, 'La télé cathodique'),
    'remote': (lambda q, x, y, t: remote(q, x, y + 2, t), 15, 56, 'La télécommande… à piles'),
}

T_AWARE = {'tamago', 'discman', 'walkman', 'mp3', 'lava', 'tele', 'remote', 'clapet', 'jetable', 'k7', 'yoyo', 'radio', 'console', 'souris'}
BLOCKS = [(0.0, 30), (1.3, 15), (2.5, 8), (3.5, 1)]
DUR = 4.8


def obj_scene(key, n, total, bgc):
    fn, w, h, name = OBJ[key]
    k = max(1, min(4, round(min(150 / w, 150 / h))))

    def draw(px, t):
        px.grad(0, 0, SW, SH, *bgc)
        zoom(px, lambda q: fn(q, 0, 0, t) if key in T_AWARE else fn(q, 0, 0), w + 1, h + 1,
             90 - (w + 1) * k // 2, 160 - (h + 1) * k // 2, k)
        b = [bs for (st, bs) in BLOCKS if t >= st][-1]
        if b > 1:
            small = px.im.resize((max(1, SW // b), max(1, SH // b)), Image.BILINEAR)
            px.im.paste(small.resize((SW, SH), Image.NEAREST))

    def big(bigim, t):
        if t < 3.5:
            sec = 3 - int(t / 3.5 * 3)
            pill(bigim, f'Objet {n}/{total}  ·  {sec}', 1470, 60, fg=NAVY, bg=(255, 255, 255))
        else:
            pill(bigim, name, 1470, 66, fg=(255, 255, 255), bg=(224, 67, 58))

    return Scene(DUR, draw, '', sfx=[(0.05, 'tick'), (1.3, 'tick'), (2.5, 'tick'), (3.5, 'ding', 0.8)], big=big)


REELS = {}
BGS = [('C', 'B'), ('y', 'o'), ('p', 'v'), ('O', 'q'), ('n', 'B'), ('Y', 'o')]


def R(name, hook, keys, hl=()):
    i = len(REELS)
    REELS[name] = dict(name=name, hook=hook, hl=tuple(hl), hook_size=70,
                       scenes=[obj_scene(k, j + 1, len(keys), BGS[(i + j) % len(BGS)]) for j, k in enumerate(keys)],
                       music=dict(bpm=132, prog=((48, 'maj'), (43, 'maj'), (45, 'min'), (41, 'maj'))), music_gain=0.16)


R('Q1', 'Devine l\'objet avant qu\'il soit net', ['tamago', 'walkman', 'telecarte'], ['devine'])
R('Q2', 'Si tu reconnais les 3, t\'as grandi en 2005', ['k7', 'clapet', 'lava'], ['3', '2005'])
R('Q3', 'Devine l\'objet avant qu\'il soit net', ['discman', 'cartouche', 'mp3'], ['devine'])
R('Q4', 'Si tu reconnais les 3, t\'as grandi en 2005', ['jetable', 'vhs', 'fixe'], ['3', '2005'])
R('Q5', 'Devine l\'objet avant qu\'il soit net', ['souris', 'yoyo', 'radio'], ['devine'])
R('Q6', 'Si tu reconnais les 3, t\'as grandi en 2005', ['console', 'tele', 'remote'], ['3', '2005'])

if __name__ == '__main__':
    px05.main(REELS)
