"""Scripts v2 — promesse / build / payoff, sans pub pour l'app."""
LS = 0.8

# Reel A — « Le cri du modem, traduit »
A = [
    dict(step=0, say="Ce cri, c'était une négociation.", gap_before=0.8, keys=('négociation.',)),
    dict(step=0, say="Traduction, son, par son.", gap_before=0.15),
    dict(step=1, say="Bip bip : il compose le numéro.", show="Bip-bip : il compose le numéro.", gap_before=0.35),
    dict(step=2, say="Le sifflement : ici une machine, coupez l'écho.", show="Le sifflement : « ici une machine, coupez l'écho »", gap_before=0.85),
    dict(step=3, say="Le crépitement : ils mesurent la ligne.", gap_before=0.75),
    dict(step=4, say="Puis, silence.", gap_before=0.7),
    dict(step=4, say="Et si ça coupait d'un coup ?", gap_before=0.2),
    dict(step=4, say="Quelqu'un venait de décrocher le téléphone.", gap_before=0.25, keys=('décrocher',)),
]

# Reel B — « La leçon cachée de Windows »
B = [
    dict(step=0, say="Ce jeu cachait un cours.", gap_before=0.2, keys=('cours.',)),
    dict(step=0, say="Et tu l'as suivi sans le savoir.", gap_before=0.15),
    dict(step=1, say="En quatre-vingt-dix, la souris est un objet inconnu.", show="1990 : la souris est un objet inconnu.", gap_before=0.35),
    dict(step=2, say="Le Solitaire t'apprend à glisser-déposer.", gap_before=0.35, keys=('glisser-déposer.',)),
    dict(step=3, say="Le Démineur t'apprend le clic droit.", gap_before=0.35, keys=('clic', 'droit.')),
    dict(step=4, say="Ça a trop bien marché.", gap_before=0.3),
    dict(step=4, say="En deux mille six, le maire de New York vire un employé.", show="2006 : le maire de New York vire un employé.", gap_before=0.15),
    dict(step=4, say="Sa faute ? Un Solitaire ouvert.", gap_before=0.15, keys=('solitaire',)),
]
for L in A + B:
    L.setdefault('ls', LS)
