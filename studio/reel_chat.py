import compose, sfx
from trials import text_box, YEL
from compose import tag
segs = [('rc_s1', 175, 75), ('rc_s2', 545, 70), ('rc_s1', 95, 55), ('rc_s3', 170, 50), ('rc_s1', 430, 75), ('rc_s2', 360, 70)]
# 0-2.5 / 2.5-4.83 / 4.83-6.67 / 6.67-8.33 / 8.33-10.83 / 10.83-13.17
ov = [
    (0, 2.5, lambda b, t: text_box(b, 'Tu te souviens de Worms ?', 420, 64)),
    (2.5, 4.83, lambda b, t: (text_box(b, 'Même idée.', 420, 72), text_box(b, 'Mais avec des chats.', 530, 72, bg=YEL))),
    (4.83, 6.67, lambda b, t: text_box(b, 'Poissons, pelotes, croquettes…', 420, 64)),
    (6.67, 8.33, lambda b, t: text_box(b, '…tout explose.', 420, 72)),
    (8.33, 10.83, lambda b, t: text_box(b, 'Et le terrain se creuse à chaque tir.', 420, 62)),
    (10.83, 99, lambda b, t: (text_box(b, 'Contre l’ordi, ou à deux sur le même téléphone.', 420, 60, bg=YEL), tag(b, 'Chatapulte · Desktop 2000', 700))),
]
compose.build('jeu_chatapulte', segs, ov, music=dict(bpm=118, prog=((48, 'maj'), (45, 'min'), (41, 'maj'), (43, 'maj'))))
