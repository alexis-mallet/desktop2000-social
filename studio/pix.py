"""Outils pixel art + interface pour les reels Desktop 2000."""
import math
from PIL import Image, ImageDraw, ImageFont

FD = '/tmp/claude-0/-home-claude/1d913633-b6c6-58c9-a6e1-f5b89ce31c29/scratchpad/fonts/'
JERSEY = FD + 'Jersey15.ttf'
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

# Palette pixel (16 couleurs) — tons de l'app (bureau bleu XP, tapis vert, barre de titre marine)
PAL = {
    'K': (16, 18, 28), 'W': (255, 255, 255), 'L': (217, 214, 207), 'G': (167, 163, 155),
    'D': (95, 91, 85), 'N': (10, 28, 77), 'B': (58, 123, 213), 'b': (31, 79, 194),
    'F': (31, 122, 59), 'f': (23, 94, 46), 'R': (224, 67, 58), 'Y': (242, 194, 48),
    'E': (233, 223, 196), 'e': (191, 178, 145), 'C': (79, 214, 214), 'O': (99, 185, 91),
}
P = PAL

_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def canvas(w, h, col='N'):
    return Image.new('RGB', (w, h), P[col])


def pdraw(im):
    d = ImageDraw.Draw(im)
    d.fontmode = '1'  # pas d'anticrénelage
    return d


def sprite(im, grid, x, y, scale=1, flip=False):
    rows = [r for r in grid.strip('\n').split('\n')]
    px = im.load()
    W, H = im.size
    for j, r in enumerate(rows):
        r = r.strip() if False else r
        if flip:
            r = r[::-1]
        for i, ch in enumerate(r):
            if ch in P:
                for dy in range(scale):
                    for dx in range(scale):
                        xx, yy = x + i * scale + dx, y + j * scale + dy
                        if 0 <= xx < W and 0 <= yy < H:
                            px[xx, yy] = P[ch]


def dither(im, box, c1, c2, mode='check'):
    x0, y0, x1, y1 = box
    px = im.load()
    W, H = im.size
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            if mode == 'check':
                c = c1 if (x + y) % 2 else c2
            elif mode == 'sparse':
                c = c2 if (x % 4 == 0 and y % 4 == 0) else c1
            else:  # vertical gradient bayer
                f = (y - y0) / max(1, (y1 - y0))
                c = c2 if f * 16 > bayer[y % 4][x % 4] else c1
            px[x, y] = P[c]


DEFER = []  # textes à redessiner nets, en pleine résolution
DEFER_ON = [False]


def ptext(im, xy, s, col='W', size=15, anchor='la', shadow=None):
    if DEFER_ON[0]:
        DEFER.append((xy, s, col, size, anchor, shadow))
        return
    d = pdraw(im)
    f = font(JERSEY, size)
    if shadow:
        d.text((xy[0] + 1, xy[1] + 1), s, fill=P[shadow], font=f, anchor=anchor)
    d.text(xy, s, fill=P[col], font=f, anchor=anchor)


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


# ---------- sprites ----------
CURSOR = """
K..........
KK.........
KWK........
KWWK.......
KWWWK......
KWWWWK.....
KWWWWWK....
KWWWWWWK...
KWWWWWWWK..
KWWWWWWWWK.
KWWWWWKKKKK
KWWKWWK....
KWK.KWWK...
KK..KWWK...
K....KWWK..
.....KWWK..
......KK...
"""
FLAG = """
..RR...
..RRRR.
..RRRRR
..RR...
..K....
..K....
.KKK...
KKKKK..
"""
SUITS = {
    'h': ".R.R.\nRRRRR\nRRRRR\n.RRR.\n..R..",
    'd': "..R..\n.RRR.\nRRRRR\n.RRR.\n..R..",
    's': "..K..\n.KKK.\nKKKKK\nKKKKK\n..K..",
    'c': ".KKK.\n.KKK.\nKKKKK\nKKKKK\n..K..",
}
GLYPH = {  # 3x5
    'A': ".X.\nX.X\nXXX\nX.X\nX.X", 'K': "X.X\nXX.\nX..\nXX.\nX.X", 'Q': ".X.\nX.X\nX.X\nXX.\n.XX",
    'J': "..X\n..X\n..X\nX.X\n.X.", '7': "XXX\n..X\n.X.\n.X.\n.X.", '9': "XXX\nX.X\nXXX\n..X\nXXX",
    '8': "XXX\nX.X\nXXX\nX.X\nXXX", '1': ".X.\nXX.\n.X.\n.X.\nXXX", '2': "XX.\n..X\n.X.\nX..\nXXX",
    '3': "XX.\n..X\n.X.\n..X\nXX.", '5': "XXX\nX..\nXX.\n..X\nXX.",
}

CW, CH = 15, 21


def card(im, x, y, rank='A', suit='h', back=False):
    d = pdraw(im)
    if back:
        d.rectangle([x, y, x + CW - 1, y + CH - 1], fill=P['N'], outline=P['K'])
        dither(im, (x + 2, y + 2, x + CW - 2, y + CH - 2), 'b', 'N')
        d.rectangle([x + 1, y + 1, x + CW - 2, y + CH - 2], outline=P['W'])
        return
    d.rectangle([x, y, x + CW - 1, y + CH - 1], fill=P['W'], outline=P['D'])
    col = 'R' if suit in 'hd' else 'K'
    sprite(im, GLYPH[rank].replace('X', col), x + 2, y + 2)
    sprite(im, SUITS[suit], x + 5, y + 10)


def mascot(im, x, y, pose='neutral', blink=False):
    """Ordi pixel (logo Desktop 2000) — 40x44 environ."""
    d = pdraw(im)
    # moniteur
    d.rectangle([x, y, x + 39, y + 31], fill=P['E'], outline=P['D'])
    d.line([x + 1, y + 30, x + 38, y + 30], fill=P['e'])
    d.line([x + 38, y + 1, x + 38, y + 30], fill=P['e'])
    d.line([x + 1, y + 1, x + 37, y + 1], fill=P['W'])
    # écran
    d.rectangle([x + 4, y + 4, x + 35, y + 26], fill=P['b'], outline=P['D'])
    dither(im, (x + 5, y + 5, x + 35, y + 9), 'b', 'B')
    # visage
    ex1, ex2, ey = x + 12, x + 25, y + 11
    if blink or pose == 'wink':
        d.line([ex1, ey + 2, ex1 + 2, ey + 2], fill=P['W'])
    else:
        d.rectangle([ex1, ey, ex1 + 2, ey + 3], fill=P['W'])
    if blink:
        d.line([ex2, ey + 2, ex2 + 2, ey + 2], fill=P['W'])
    else:
        d.rectangle([ex2, ey, ex2 + 2, ey + 3], fill=P['W'])
    if pose == 'talk':
        d.rectangle([x + 16, y + 18, x + 23, y + 22], fill=P['K'], outline=P['W'])
    elif pose == 'surprise':
        d.rectangle([x + 18, y + 18, x + 21, y + 22], fill=P['K'], outline=P['W'])
    else:
        d.line([x + 15, y + 19, x + 15, y + 20], fill=P['W'])
        d.line([x + 24, y + 19, x + 24, y + 20], fill=P['W'])
        d.line([x + 16, y + 21, x + 23, y + 21], fill=P['W'])
    # led + pied
    d.point((x + 34, y + 28), fill=P['O'])
    d.rectangle([x + 14, y + 32, x + 25, y + 35], fill=P['e'], outline=P['D'])
    d.rectangle([x + 8, y + 36, x + 31, y + 39], fill=P['E'], outline=P['D'])


def win_frame(im, box, title='', active=True):
    """Fenêtre style XP en pixels."""
    x0, y0, x1, y1 = box
    d = pdraw(im)
    d.rectangle(box, fill=P['L'], outline=P['b'])
    d.rectangle([x0, y0, x1, y0 + 12], fill=P['b'] if active else P['G'])
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=P['B'])
    d.rectangle([x1 - 10, y0 + 2, x1 - 2, y0 + 10], fill=P['R'], outline=P['W'])
    if title:
        ptext(im, (x0 + 3, y0 + 6), title, 'W', 15, 'lm')


# ---------- interface pleine résolution ----------
UI_BG = (232, 236, 244)
UI_BG2 = (214, 222, 236)
NAVY = (10, 28, 77)
YEL = (242, 194, 48)


def ui_background(W=1080, H=1920):
    im = Image.new('RGB', (W, H), UI_BG)
    d = ImageDraw.Draw(im)
    for y in range(H):
        f = y / H
        c = tuple(int(UI_BG[i] * (1 - f) + UI_BG2[i] * f) for i in range(3))
        d.line([0, y, W, y], fill=c)
    # trame de points discrète (rappel pixel)
    for y in range(0, H, 24):
        for x in range(0, W, 24):
            d.point((x, y), fill=(205, 212, 226))
    return im


def rounded_paste(base, img, xy, r=34, shadow=True):
    x, y = xy
    if shadow:
        sh = Image.new('L', img.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=70)
        base.paste((150, 160, 185), (x + 10, y + 16), sh)
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=255)
    base.paste(img, (x, y), m)
    ImageDraw.Draw(base).rounded_rectangle([x, y, x + img.width - 1, y + img.height - 1], r, outline=NAVY, width=6)


def dots(base, n, cur, y=190, appear=1.0):
    if n == 0 or appear <= 0:
        return
    d = ImageDraw.Draw(base)
    gap, R = 150, 34
    x0 = 540 - gap * (n - 1) / 2
    f = font(INTER_XB, 34)
    for i in range(n - 1):
        xa, xb = x0 + i * gap + R, x0 + (i + 1) * gap - R
        d.line([xa, y, xb, y], fill=NAVY if i + 1 < cur else (180, 188, 206), width=6)
    for i in range(n):
        cx = x0 + i * gap
        k = i + 1
        rr = R + (6 if k == cur else 0)
        if k == cur:
            d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=NAVY)
            d.text((cx, y), str(k), fill=YEL, font=font(INTER_XB, 40), anchor='mm')
        elif k < cur:
            d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=NAVY)
            d.text((cx, y), str(k), fill=(255, 255, 255), font=f, anchor='mm')
        else:
            d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=(246, 248, 252), outline=(170, 178, 198), width=5)
            d.text((cx, y), str(k), fill=(160, 168, 190), font=f, anchor='mm')


def badge(base, text, y=300, scale=1.0):
    if scale <= 0.05:
        return
    f = font(JERSEY, int(64 * scale))
    d = ImageDraw.Draw(base)
    w = d.textlength(text, font=f)
    h = 70 * scale
    x0, x1 = 540 - w / 2 - 34 * scale, 540 + w / 2 + 34 * scale
    d.rounded_rectangle([x0, y - h / 2, x1, y + h / 2], 16 * scale, fill=(255, 255, 255), outline=NAVY, width=max(2, int(5 * scale)))
    d.text((540, y + 2), text, fill=NAVY, font=f, anchor='mm')


def caption(base, words, cur_idx, y=1520, keys=()):
    """words: liste de mots du morceau ; cur_idx: mot prononcé."""
    if not words:
        return
    f = font(INTER_XB, 70)
    d = ImageDraw.Draw(base)
    sp = d.textlength(' ', font=f)
    ws = [d.textlength(w, font=f) for w in words]
    tw = sum(ws) + sp * (len(words) - 1)
    x0 = 540 - tw / 2
    d.rounded_rectangle([x0 - 36, y - 62, x0 + tw + 36, y + 62], 30, fill=NAVY)
    x = x0
    for i, w in enumerate(words):
        clean = w.strip('.,?!:;').lower()
        col = YEL if (i == cur_idx or clean in keys) else (255, 255, 255)
        if i > cur_idx and clean not in keys:
            col = (255, 255, 255)
        d.text((x, y + 4), w, fill=col, font=f, anchor='lm')
        x += ws[i] + sp


def flush_text(big, k, path=None, scale=0.62):
    """Dessine les textes différés avec une police lisible, à l'échelle k."""
    d = ImageDraw.Draw(big)
    for (x, y), s, col, size, anchor, shadow in DEFER:
        f = font(path or INTER_XB, max(10, int(size * k * scale)))
        if anchor[1] == 'a':
            anchor = anchor[0] + 't'
        if shadow:
            d.text((x * k + 4, y * k + 4), s, fill=P[shadow], font=f, anchor=anchor)
        d.text((x * k, y * k), s, fill=P[col], font=f, anchor=anchor)
    DEFER.clear()
