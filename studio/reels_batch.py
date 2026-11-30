"""Batch de reels « vrais jeux + hooks forts » (24-27/11)."""
import sys
import compose, sfx
from trials import text_box, YEL, NAVY
from compose import tag

W = (255, 255, 255)


def hook(b, text, y, size=78, hl=()):
    return text_box(b, text, y, size, fg=W, bg=NAVY, hl=hl)


def sub(b, text, y, size=60, yel=False):
    return text_box(b, text, y, size, bg=YEL if yel else (255, 255, 255))


POP = [(0.0, sfx.pop(), 0.8)]
MUS_SYNTH = dict(bpm=128, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj')))


def city_a():
    segs = [('sl_course1', 60, 75), ('sl_course1', 200, 75), ('sl_course2', 150, 75), ('sl_course1', 330, 90)]
    ov = [
        (0, 2.5, lambda b, t: hook(b, 'Ce jeu va te rendre accro en 3 secondes', 470, hl=('accro',))),
        (2.5, 5.0, lambda b, t: sub(b, 'Gauche. Droite. Saute.', 520, 70)),
        (5.0, 7.5, lambda b, t: sub(b, 'Le zèbre ne s’arrête jamais.', 520, 64)),
        (7.5, 99, lambda b, t: (sub(b, 'Ton record ? Dis-le en commentaire.', 500, 62, yel=True), tag(b, 'City Ride · Desktop 2000', 1760))),
    ]
    compose.build('hook_cityride_accro', segs, ov, music=MUS_SYNTH, extra_sfx=POP)


def city_b():
    segs = [('sl_course2', 20, 70), ('sl_course2', 230, 110), ('sl_course1', 380, 50), ('sl_course1', 0, 75)]
    ov = [
        (0, 2.3, lambda b, t: hook(b, 'POV : il est 2h et tu dis “encore une partie”', 440, 70, hl=('2h',))),
        (2.3, 6.0, lambda b, t: sub(b, 'Juste une. La dernière.', 520, 68)),
        (6.0, 7.7, lambda b, t: sub(b, 'Bon…', 520, 80)),
        (7.7, 99, lambda b, t: (sub(b, 'Allez, encore une.', 520, 74, yel=True), tag(b, 'City Ride · Desktop 2000', 1760))),
    ]
    extra = POP + [(6.0, sfx.boom(), 0.7)]
    compose.build('hook_cityride_2h', segs, ov, music=MUS_SYNTH, extra_sfx=extra)


def tortue_b():
    segs = [('rh_z0', 0, 70), ('rh_z1', 5, 45), ('rh_z2', 5, 45), ('rh_z3', 5, 45), ('rh_z4', 5, 45), ('rh_z4', 50, 80)]
    ov = [
        (0, 2.3, lambda b, t: hook(b, 'Je parie que tu perds avant les algues', 1430, hl=('algues',))),
        (2.3, 3.8, lambda b, t: sub(b, 'Le récif, facile.', 1450, 66)),
        (3.8, 5.3, lambda b, t: sub(b, 'Les algues, déjà moins.', 1450, 66)),
        (5.3, 6.8, lambda b, t: sub(b, 'L’épave…', 1450, 70)),
        (6.8, 8.3, lambda b, t: sub(b, 'Le volcan…', 1450, 70)),
        (8.3, 99, lambda b, t: (sub(b, 'Les abysses. Tu y arrives ?', 1440, 66, yel=True), tag(b, 'Mission Tortue · Desktop 2000'))),
    ]
    extra = POP + [(t, sfx.ding(), 0.5) for t in (2.3, 3.8, 5.3, 6.8, 8.3)]
    compose.build('hook_tortue_pari', segs, ov, music=dict(bpm=136, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj'))), extra_sfx=extra)


def chat_b():
    segs = [('rc_s2', 545, 70), ('rc_s1', 175, 75), ('rc_s3', 170, 50), ('rc_s1', 430, 75), ('rc_s2', 360, 70)]
    ov = [
        (0, 2.3, lambda b, t: hook(b, 'Le jeu qui a ruiné des amitiés en 2005', 400, hl=('amitiés',))),
        (2.3, 4.8, lambda b, t: sub(b, 'Tu visais ton pote. Tu te faisais exploser.', 420, 60)),
        (4.8, 6.5, lambda b, t: sub(b, 'On l’a refait. Avec des chats.', 420, 64, yel=True)),
        (6.5, 9.0, lambda b, t: sub(b, 'Le terrain se creuse à chaque tir.', 420, 62)),
        (9.0, 99, lambda b, t: (sub(b, 'Tague la personne que tu détruirais.', 420, 62, yel=True), tag(b, 'Chatapulte · Desktop 2000', 700))),
    ]
    compose.build('hook_chatapulte_amities', segs, ov, music=dict(bpm=118, prog=((48, 'maj'), (45, 'min'), (41, 'maj'), (43, 'maj'))), extra_sfx=POP)


def compil():
    segs = [('rh_z0', 0, 60), ('rh_z2', 5, 45), ('rc_s1', 175, 60), ('rc_s1', 430, 45), ('sl_croque', 0, 45), ('sl_course1', 200, 60), ('sl_course1', 330, 75)]
    # 0-2 / 2-3.5 / 3.5-5.5 / 5.5-7 / 7-8.5 / 8.5-10.5 / 10.5-13
    ov = [
        (0, 2.0, lambda b, t: hook(b, 'Si tu reconnais ces jeux, t’as grandi en 2005', 1430, 70, hl=('2005',))),
        (2.0, 3.5, lambda b, t: sub(b, 'Le jeu de l’hélico → en tortue', 1450, 60)),
        (3.5, 7.0, lambda b, t: sub(b, 'Worms → avec des chats', 420, 64)),
        (7.0, 8.5, lambda b, t: sub(b, 'Pac-Man → Croque-pixels', 1680, 62)),
        (8.5, 10.5, lambda b, t: sub(b, 'Et un runner en plein coucher de soleil', 500, 60)),
        (10.5, 99, lambda b, t: (sub(b, 'Lequel tu lances en premier ?', 500, 64, yel=True), tag(b, 'Desktop 2000', 1760))),
    ]
    extra = POP + [(t, sfx.ding(), 0.4) for t in (2.0, 3.5, 7.0, 8.5)]
    compose.build('hook_compil_2005', segs, ov, music=dict(bpm=124, prog=((48, 'maj'), (43, 'maj'), (45, 'min'), (41, 'maj'))), extra_sfx=extra)


ALL = dict(city_a=city_a, city_b=city_b, tortue_b=tortue_b, chat_b=chat_b, compil=compil)
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL):
        ALL[k]()
