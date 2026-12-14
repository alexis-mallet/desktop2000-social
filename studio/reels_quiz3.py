"""Série quiz du 24/12 : 18 objets jamais montrés, 3 par Reel, fin « Envoie ça à… » (leçons du bilan du 09/12).
Rendu : SILENT=1 python3 reels_quiz3.py Q15 puis ajout du piano CC0 (voir mix_piano.sh)."""
import px05
from px05 import Scene, pill, NAVY, end_card
import reels_quiz2 as rq2
from objets3 import *

rq2.OBJ2.update({
    'talkie': (talkie, 23, 53, 'Le talkie-walkie'),
    'apn': (appareil_num, 51, 35, 'L\'appareil photo numérique'),
    'usb': (cle_usb, 15, 51, 'La clé USB de 128 Mo'),
    'casque': (casque, 53, 45, 'Le gros casque audio'),
    'hifi': (chaine_hifi, 65, 41, 'La chaîne hi-fi'),
    'cube': (cube, 40, 40, 'Le casse-tête cube'),
    'billes': (billes, 45, 49, 'Les billes'),
    'scoubidou': (scoubidou, 21, 73, 'Le scoubidou'),
    'toupie': (toupie, 49, 48, 'La toupie de combat'),
    'trott': (trottinette, 55, 57, 'La trottinette pliante'),
    'correcteur': (correcteur, 65, 31, 'Le correcteur à ruban'),
    'effaceur': (lambda q, x, y, t: effaceur(q, x, y + 7, t), 11, 80, 'L\'effaceur'),
    'repondeur': (repondeur, 55, 37, 'Le répondeur'),
    'dvd': (lecteur_dvd, 71, 17, 'Le lecteur DVD'),
    'neige': (boule_neige, 45, 51, 'La boule à neige'),
    'dynamo': (lambda q, x, y, t: lampe_dynamo(q, x, y + 5, t), 57, 50, 'La lampe dynamo'),
    'agenda': (agenda, 45, 53, 'L\'agenda de collège'),
    'calcg': (calc_graph, 31, 65, 'La calculatrice graphique'),
})
rq2.T2 |= {'talkie', 'apn', 'usb', 'casque', 'hifi', 'cube', 'billes', 'scoubidou', 'toupie', 'trott',
           'correcteur', 'effaceur', 'repondeur', 'dvd', 'neige', 'dynamo', 'agenda', 'calcg'}


def fin_big(big, lt):
    pill(big, 'Envoie ça à quelqu\'un', 1120, 76, fg=NAVY, bg=(255, 255, 255))
    pill(big, 'qui avait les 3', 1230, 76, fg=(255, 255, 255), bg=(224, 67, 58))
    pill(big, 'desktop2000.com', 1420, 48, fg=NAVY, bg=(255, 255, 255))


FIN = Scene(1.8, end_card, '', sfx=[], big=fin_big)
px05.END = FIN  # pas de titre sur la carte de fin
REELS = {}


def R(name, hook, keys, hl=()):
    i = len(REELS) + 3
    REELS[name] = dict(name=name, hook=hook, hl=tuple(hl), hook_size=70, music=None, end=False,
                       scenes=[rq2.obj_scene(k, j + 1, len(keys), rq2.BGS[(i + j) % len(rq2.BGS)]) for j, k in enumerate(keys)] + [FIN])


R('Q15', 'Le cadeau de Noël 2005 : tu les reconnais ?', ['talkie', 'apn', 'casque'], ['Noël', '2005'])
R('Q16', 'Si tu reconnais les 3, t\'as grandi en 2005', ['billes', 'scoubidou', 'toupie'], ['3', '2005'])
R('Q17', 'Seuls ceux nés avant 1998 trouvent les 3', ['repondeur', 'dvd', 'hifi'], ['1998', '3'])
R('Q18', 'Ta trousse de collège en 2005', ['correcteur', 'effaceur', 'agenda'], ['collège', '2005'])
R('Q19', 'Devine l\'objet avant qu\'il soit net', ['usb', 'cube', 'calcg'], ['devine'])
R('Q20', 'Si tu reconnais les 3, t\'as grandi en 2005', ['trott', 'neige', 'dynamo'], ['3', '2005'])

if __name__ == '__main__':
    px05.main(REELS)
