import compose, sfx
from trials import text_box, YEL
from compose import tag
segs = [('rh_z0', 0, 75), ('rh_z0', 75, 60), ('rh_z1', 5, 45), ('rh_z2', 5, 45), ('rh_z3', 5, 45), ('rh_z4', 5, 45), ('rh_z4', 50, 80)]
# temps : 0-2.5 / 2.5-4.5 / 4.5-6 / 6-7.5 / 7.5-9 / 9-10.5 / 10.5-13.17
ov = [
    (0, 2.5, lambda b, t: (text_box(b, "Tu te souviens du jeu de l'hélico ?", 1450, 66), text_box(b, 'Appuie pour monter. Relâche pour descendre.', 1620, 44, bg=YEL))),
    (2.5, 4.5, lambda b, t: (text_box(b, "Avant Flappy Bird, il y avait lui.", 1450, 66))),
    (4.5, 6.0, lambda b, t: text_box(b, 'On l’a refait. En tortue de mer.', 1450, 66)),
    (6.0, 7.5, lambda b, t: text_box(b, 'Récif, forêt d’algues, épave…', 1450, 66)),
    (7.5, 9.0, lambda b, t: text_box(b, '…volcan…', 1450, 66)),
    (9.0, 10.5, lambda b, t: text_box(b, '…jusqu’aux abysses.', 1450, 66)),
    (10.5, 99, lambda b, t: (text_box(b, 'Tu tiens combien de mètres ?', 1440, 70, bg=YEL), tag(b, 'Mission Tortue · Desktop 2000'))),
]
extra = [(4.5, sfx.ding(), 0.5), (6.0, sfx.ding(), 0.5), (7.5, sfx.ding(), 0.5), (9.0, sfx.ding(), 0.5)]
compose.build('jeu_mission_tortue', segs, ov, music=dict(bpm=132, prog=((45, 'min'), (41, 'maj'), (48, 'maj'), (43, 'maj'))), extra_sfx=extra)
