"""Carrousel « Les meilleures années finalement » : souvenirs d'école en pixel art (1080x1350)."""
import math
from PIL import Image, ImageDraw
import pix
from pix import P, pdraw, dither, ptext, mascot, win_frame, CURSOR, sprite

SW, SH, K = 180, 225, 6
pix.DEFER_ON[0] = True


def up(im):
    big = im.resize((SW * K, SH * K), Image.NEAREST)
    pix.flush_text(big, K)
    return big


def tiles(im, box, c1='W', c2='L', s=12):
    d = pdraw(im)
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=P[c1])
    for x in range(x0, x1, s):
        d.line([x, y0, x, y1], fill=P[c2])
    for y in range(y0, y1, s):
        d.line([x0, y, x1, y], fill=P[c2])


def s1_savon():
    im = pix.canvas(SW, SH)
    tiles(im, (0, 0, SW, SH), 'W', 'L', 14)
    d = pdraw(im)
    # support métal
    d.polygon([(40, 70), (66, 64), (70, 96), (44, 104)], fill=P['G'], outline=P['D'])
    d.ellipse([50, 78, 58, 86], fill=P['L'], outline=P['D'])
    d.line([60, 84, 92, 92], fill=P['D'], width=5)
    d.line([60, 82, 92, 90], fill=P['L'], width=2)
    # savon citron
    d.ellipse([84, 70, 150, 130], fill=P['Y'], outline=P['e'])
    d.ellipse([112, 96, 146, 128], fill=P['e']); d.ellipse([86, 72, 140, 124], fill=P['Y'])
    d.ellipse([84, 70, 150, 130], outline=P['D'])
    d.ellipse([96, 80, 108, 90], fill=P['W'])
    # lavabo
    d.rounded_rectangle([20, 160, 160, 200], 10, fill=P['W'], outline=P['G'])
    d.rectangle([84, 150, 96, 162], fill=P['G'], outline=P['D'])
    return im


def s2_sieste():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, 70), 'E', 'W', 'grad')
    d = pdraw(im)
    d.rectangle([0, 70, SW, SH], fill=P['G'])
    dither(im, (0, 70, SW, SH), 'G', 'L', 'sparse')
    d.rectangle([10, 12, 70, 50], fill=P['C'], outline=P['D'])  # fenêtre
    d.line([40, 12, 40, 50], fill=P['D'])
    for i, c in enumerate('RYOBC'):
        d.rectangle([90 + i * 16, 20, 100 + i * 16, 34], fill=P[c])  # dessins au mur
    cols = ['R', 'Y', 'O', 'C', 'B', 'R']
    k = 0
    for r in range(3):
        for c in range(2):
            x, y = 14 + c * 84 + (r % 2) * 6, 84 + r * 44
            d.rectangle([x, y, x + 70, y + 30], fill=P['b'], outline=P['N'])
            d.rounded_rectangle([x + 18, y + 4, x + 68, y + 27], 6, fill=P[cols[k]], outline=P['D'])
            d.ellipse([x + 4, y + 8, x + 18, y + 22], fill=P['W'], outline=P['G'])  # coussin
            k += 1
    return im


def s3_salle_info():
    im = pix.canvas(SW, SH)
    d = pdraw(im)
    dither(im, (0, 0, SW, 140), 'L', 'W', 'grad')
    d.rectangle([0, 140, SW, SH], fill=P['e'])
    d.line([0, 140, SW, 140], fill=P['D'])
    # écran cathodique
    d.rectangle([40, 40, 140, 126], fill=P['E'], outline=P['D'])
    d.rectangle([48, 48, 132, 112], fill=P['W'], outline=P['D'])
    # dessin dans le logiciel de dessin
    d.rectangle([48, 48, 132, 54], fill=P['b'])
    d.polygon([(70, 100), (70, 80), (90, 66), (110, 80), (110, 100)], fill=P['R'], outline=P['K'])
    d.rectangle([84, 88, 94, 100], fill=P['B'])
    d.ellipse([116, 58, 128, 70], fill=P['Y'])
    d.rectangle([48, 100, 132, 112], fill=P['O'])
    d.rectangle([80, 126, 100, 134], fill=P['e'], outline=P['D'])
    d.rectangle([20, 150, 130, 168], fill=P['E'], outline=P['D'])  # clavier
    for i in range(10):
        d.rectangle([24 + i * 10, 154, 31 + i * 10, 158], fill=P['L'])
        d.rectangle([24 + i * 10, 161, 31 + i * 10, 165], fill=P['L'])
    d.rounded_rectangle([140, 150, 158, 176], 6, fill=P['E'], outline=P['D'])  # souris
    d.line([149, 150, 149, 160], fill=P['D'])
    return im


def s4_gouter():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'E', 'W', 'grad')
    d = pdraw(im)
    d.rectangle([0, 150, SW, SH], fill=P['R'])
    for x in range(0, SW, 12):
        for y in range(150, SH, 12):
            if (x // 12 + y // 12) % 2 == 0:
                d.rectangle([x, y, x + 11, y + 11], fill=P['W'])  # nappe vichy
    # pain + barre de chocolat
    d.rounded_rectangle([20, 110, 110, 150], 14, fill=P['e'], outline=P['D'])
    dither(im, (28, 114, 102, 124), 'e', 'Y', 'check')
    d.rectangle([40, 100, 96, 112], fill=(92, 50, 24), outline=P['K'])
    for i in range(4):
        d.line([40 + i * 14, 100, 40 + i * 14, 112], fill=(60, 30, 14))
    # verre de grenadine
    d.polygon([(124, 80), (164, 80), (158, 150), (130, 150)], fill=P['W'], outline=P['G'])
    d.polygon([(126, 98), (162, 98), (158, 148), (130, 148)], fill=P['R'])
    d.line([132, 84, 134, 146], fill=P['W'])
    return im


def s5_billes():
    im = pix.canvas(SW, SH)
    d = pdraw(im)
    d.rectangle([0, 0, SW, SH], fill=P['e'])
    dither(im, (0, 0, SW, SH), 'e', 'E', 'sparse')
    # sac en filet
    d.ellipse([30, 60, 110, 150], fill=P['R'], outline=P['D'])
    for k in range(0, 80, 8):
        d.line([30 + k, 60, 70, 150], fill=P['D'])
    d.rectangle([60, 52, 80, 64], fill=P['R'], outline=P['D'])
    # billes
    cols = ['B', 'C', 'O', 'Y', 'R', 'b', 'C']
    for i, (x, y) in enumerate([(120, 140), (140, 120), (128, 170), (150, 160), (100, 180), (60, 175), (160, 190)]):
        r = 8 if i else 13
        d.ellipse([x - r, y - r, x + r, y + r], fill=P[cols[i]], outline=P['D'])
        d.ellipse([x - r // 2, y - r // 2, x - r // 2 + 3, y - r // 2 + 3], fill=P['W'])
        d.line([x - r + 3, y + 1, x + r - 3, y - 2], fill=P['W'])
    return im


def s6_tele():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'L', 'G', 'grad')
    d = pdraw(im)
    # chariot à roulettes
    d.rectangle([40, 120, 140, 126], fill=P['D'])
    d.rectangle([40, 180, 140, 186], fill=P['D'])
    d.line([44, 120, 44, 200], fill=P['K'], width=3)
    d.line([136, 120, 136, 200], fill=P['K'], width=3)
    for x in (44, 136):
        d.ellipse([x - 6, 198, x + 6, 210], fill=P['K'])
    d.rectangle([56, 160, 124, 180], fill=P['K'], outline=P['D'])  # magnétoscope
    d.rectangle([64, 166, 104, 170], fill=P['D'])
    ptext(im, (114, 168), '12:00', 'O', 9, 'mm')
    # télé
    d.rectangle([44, 50, 136, 120], fill=P['D'], outline=P['K'])
    d.rectangle([52, 58, 118, 112], fill=P['b'], outline=P['K'])
    dither(im, (53, 59, 118, 112), 'b', 'C', 'check')
    for i in range(2):
        d.ellipse([122, 64 + i * 14, 132, 74 + i * 14], fill=P['G'], outline=P['K'])
    return im


def s7_msn():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
    win_frame(im, (14, 40, 166, 180), 'Conversation')
    d = pdraw(im)
    d.rectangle([20, 58, 160, 150], fill=P['W'])
    ptext(im, (26, 64), 'Lea dit :', 'D', 13)
    ptext(im, (32, 80), 'tu viens au cyber ?', 'K', 14)
    ptext(im, (26, 100), 'Toi :', 'D', 13)
    ptext(im, (32, 116), 'jdemande a ma mere', 'B', 14)
    d.rectangle([20, 156, 160, 174], fill=P['W'], outline=P['G'])
    return im


def s8_fin():
    im = pix.canvas(SW, SH)
    dither(im, (0, 0, SW, SH), 'B', 'b', 'grad')
    d = pdraw(im)
    d.rectangle([0, SH - 14, SW, SH], fill=P['b'])
    d.line([0, SH - 14, SW, SH - 14], fill=P['C'])
    mascot(im, 70, 60, 'neutral')
    return im


SLIDES = [s1_savon, s2_sieste, s3_salle_info, s4_gouter, s5_billes, s6_tele, s7_msn, s8_fin]


def main():
    for i, fn in enumerate(SLIDES):
        big = up(fn())
        d = ImageDraw.Draw(big)
        if i == 0:
            from trials import text_box
            text_box(big, 'Les meilleures années finalement', 90, 66)
        if i == len(SLIDES) - 1:
            from trials import text_box
            text_box(big, 'Et le soir, l\'ordi familial.', 640, 64)
            d.rounded_rectangle([240, 1080, 840, 1180], 50, fill=pix.NAVY)
            d.text((540, 1130), 'desktop2000.com', fill=(255, 255, 255), font=pix.font(pix.INTER_XB, 58), anchor='mm')
        big.convert('RGB').save(f'out/dump_{i + 1}.jpg', quality=92)


if __name__ == '__main__':
    main()
