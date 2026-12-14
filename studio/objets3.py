"""18 nouveaux objets pixel art pour la série quiz du 24/12 (aucun déjà montré)."""


def talkie(px, x, y, t=0.0):
    px.r(x + 4, y, x + 7, y + 14, 'K')
    px.r(x, y + 12, x + 22, y + 52, 'Y', 'K')
    px.r(x + 3, y + 16, x + 19, y + 30, 'h', 'K')
    for i in range(4):
        px.l(x + 5, y + 19 + i * 3, x + 17, y + 19 + i * 3, 'K')
    px.e(x + 6, y + 34, x + 16, y + 44, 'R', 'K')


def appareil_num(px, x, y, t=0.0):
    px.r(x, y + 6, x + 50, y + 34, 'L', 'K')
    px.r(x + 34, y + 2, x + 44, y + 6, 'G', 'K')
    px.e(x + 8, y + 10, x + 30, y + 32, 'h', 'K')
    px.e(x + 13, y + 15, x + 25, y + 27, 'b')
    px.pt(x + 16, y + 18, 'W')
    px.r(x + 36, y + 10, x + 46, y + 16, 'y', 'K')


def cle_usb(px, x, y, t=0.0):
    px.r(x, y + 12, x + 14, y + 50, 'B', 'K')
    px.r(x + 3, y, x + 11, y + 12, 'L', 'K')
    px.r(x + 5, y + 3, x + 6, y + 6, 'K'); px.r(x + 8, y + 3, x + 9, y + 6, 'K')
    px.e(x + 4, y + 40, x + 10, y + 46, 'W', 'K')


def casque(px, x, y, t=0.0):
    from px05 import P
    for i in range(4):
        px.d.arc([x + 4 + i, y + i, x + 48 - i, y + 44 - i], 180, 360, fill=P['K' if i in (0, 3) else 'h'])
    px.r(x, y + 22, x + 12, y + 44, 'v', 'K')
    px.r(x + 40, y + 22, x + 52, y + 44, 'v', 'K')
    px.r(x + 2, y + 26, x + 10, y + 40, 'p'); px.r(x + 42, y + 26, x + 50, y + 40, 'p')


def chaine_hifi(px, x, y, t=0.0):
    for sx in (x, x + 46):
        px.r(sx, y, sx + 18, y + 40, 'h', 'K')
        px.e(sx + 3, y + 18, sx + 15, y + 30, 'K'); px.e(sx + 6, y + 21, sx + 12, y + 27, 'g')
        px.e(sx + 6, y + 5, sx + 12, y + 11, 'K')
    px.r(x + 20, y + 4, x + 44, y + 40, 'G', 'K')
    px.r(x + 23, y + 8, x + 41, y + 14, 'C', 'K')
    px.r(x + 23, y + 18, x + 41, y + 24, 'K')
    px.r(x + 23, y + 28, x + 41, y + 34, 'K')


def cube(px, x, y, t=0.0):
    cols = ['R', 'W', 'Y', 'O', 'B', 'o', 'R', 'Y', 'W']
    px.r(x, y, x + 39, y + 39, 'K')
    for i in range(3):
        for j in range(3):
            px.r(x + 2 + i * 12, y + 2 + j * 12, x + 12 + i * 12, y + 12 + j * 12, cols[(i * 3 + j + int(t * 2)) % 9])


def billes(px, x, y, t=0.0):
    for (cx, cy, c, d) in ((10, 26, 'B', 'b'), (28, 14, 'R', 'r'), (36, 32, 'O', 'F'), (18, 40, 'Y', 'o')):
        px.e(x + cx - 8, y + cy - 8, x + cx + 8, y + cy + 8, c, d)
        px.l(x + cx - 4, y + cy - 1, x + cx + 4, y + cy + 1, 'W')
        px.pt(x + cx - 3, y + cy - 4, 'W')


def scoubidou(px, x, y, t=0.0):
    for i in range(14):
        c = 'R' if i % 2 else 'Y'
        px.r(x + 6, y + 8 + i * 4, x + 14, y + 12 + i * 4, c, 'K')
    for dx, c in ((0, 'R'), (4, 'Y'), (16, 'R'), (20, 'Y')):
        px.l(x + 10, y + 8, x + dx, y, c)
        px.l(x + 10, y + 64, x + dx, y + 72, c)


def toupie(px, x, y, t=0.0):
    px.poly([(x, y + 18), (x + 44, y + 18), (x + 22, y + 46)], 'R', 'K')
    px.e(x - 2, y + 10, x + 46, y + 24, 'h', 'K')
    px.e(x + 14, y + 12, x + 30, y + 22, 'Y', 'K')
    px.r(x + 20, y, x + 24, y + 12, 'G', 'K')
    px.pt(x + 22, y + 47, 'K')


def trottinette(px, x, y, t=0.0):
    px.l(x + 44, y, x + 44, y + 46, 'G'); px.l(x + 45, y, x + 45, y + 46, 'G')
    px.r(x + 36, y, x + 54, y + 3, 'K')
    px.r(x + 4, y + 42, x + 46, y + 47, 'L', 'K')
    px.e(x, y + 44, x + 12, y + 56, 'K'); px.e(x + 3, y + 47, x + 9, y + 53, 'G')
    px.e(x + 40, y + 44, x + 52, y + 56, 'K'); px.e(x + 43, y + 47, x + 49, y + 53, 'G')


def correcteur(px, x, y, t=0.0):
    px.poly([(x, y + 10), (x + 30, y), (x + 50, y + 12), (x + 20, y + 30)], 'W', 'K')
    px.poly([(x + 6, y + 12), (x + 30, y + 4), (x + 44, y + 12), (x + 22, y + 24)], 'B')
    px.r(x + 46, y + 10, x + 56, y + 16, 'W', 'K')
    px.l(x + 56, y + 13, x + 64, y + 13, 'W')


def effaceur(px, x, y, t=0.0):
    px.r(x, y, x + 10, y + 50, 'B', 'K')
    px.r(x, y + 50, x + 10, y + 66, 'W', 'K')
    px.poly([(x + 2, y), (x + 8, y), (x + 5, y - 6)], 'b', 'K')
    px.poly([(x + 2, y + 66), (x + 8, y + 66), (x + 5, y + 72)], 'W', 'K')


def repondeur(px, x, y, t=0.0):
    px.r(x, y + 8, x + 54, y + 36, 'K', 'h')
    px.r(x + 6, y + 12, x + 26, y + 30, 'h', 'D')
    px.e(x + 10, y + 16, x + 16, y + 22, 'K'); px.e(x + 18, y + 16, x + 24, y + 22, 'K')
    px.r(x + 32, y + 12, x + 46, y + 20, 'R' if int(t * 3) % 2 else 'x', 'K')
    for i in range(3):
        px.r(x + 32 + i * 6, y + 24, x + 36 + i * 6, y + 30, 'G')


def lecteur_dvd(px, x, y, t=0.0):
    px.r(x, y, x + 70, y + 16, 'h', 'K')
    px.r(x + 6, y + 5, x + 36, y + 8, 'K')
    px.r(x + 44, y + 4, x + 58, y + 11, 'S', 'K')
    px.l(x + 46, y + 7, x + 54, y + 7, 'C')
    px.e(x + 62, y + 5, x + 67, y + 10, 'G', 'K')


def boule_neige(px, x, y, t=0.0):
    px.e(x, y, x + 44, y + 44, 'n', 'K')
    px.poly([(x + 14, y + 32), (x + 22, y + 16), (x + 30, y + 32)], 'F', 'K')
    for i in range(7):
        px.pt(x + 6 + (i * 13 + int(t * 9)) % 32, y + 6 + (i * 7 + int(t * 14)) % 30, 'W')
    px.r(x + 4, y + 38, x + 40, y + 50, 'k', 'K')


def lampe_dynamo(px, x, y, t=0.0):
    px.r(x, y + 8, x + 30, y + 24, 'Y', 'K')
    px.poly([(x + 30, y + 8), (x + 40, y + 2), (x + 40, y + 30), (x + 30, y + 24)], 'G', 'K')
    px.r(x + 38, y + 4, x + 41, y + 28, 'y')
    if int(t * 4) % 2 == 0:
        px.poly([(x + 42, y + 4), (x + 56, y - 4), (x + 56, y + 36), (x + 42, y + 28)], 'y')
    px.e(x + 6, y + 22, x + 20, y + 36, 'h', 'K')
    px.l(x + 13, y + 29, x + 2, y + 40, 'K'); px.r(x, y + 38, x + 4, y + 44, 'R', 'K')


def agenda(px, x, y, t=0.0):
    px.r(x, y, x + 40, y + 52, 'p', 'K')
    px.r(x + 36, y, x + 40, y + 52, 'v')
    px.r(x + 6, y + 8, x + 30, y + 22, 'W', 'K')
    px.e(x + 10, y + 30, x + 18, y + 38, 'Y'); px.e(x + 20, y + 34, x + 28, y + 42, 'C')
    px.r(x + 38, y + 20, x + 44, y + 30, 'Y', 'K')


def calc_graph(px, x, y, t=0.0):
    px.r(x, y, x + 30, y + 64, 'h', 'K')
    px.r(x + 3, y + 4, x + 27, y + 22, 'e', 'K')
    for i in range(20):
        px.pt(x + 4 + i, y + 13 - int(5 * __import__('math').sin(i / 3 + t * 2)), 'K')
    for r in range(5):
        for c in range(4):
            px.r(x + 3 + c * 7, y + 27 + r * 7, x + 7 + c * 7, y + 31 + r * 7, 'B' if r == 0 else 'L')
