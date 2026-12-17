# Réseaux sociaux Desktop 2000 : reprendre le travail

Ce fichier suffit pour reprendre la production depuis n'importe quelle conversation Claude.
Dépôt : https://github.com/alexis-mallet/desktop2000-social (public, sert aussi d'hébergement des médias).

## 1. Comptes et outils

| Élément | Valeur |
|---|---|
| Outil de publication | Metricool (connecteur Claude) |
| Marque Desktop 2000 | blogId **7573499**, fuseau Europe/Paris |
| Instagram | @desktop.2000 |
| TikTok | @desktop2000.com |
| YouTube | chaîne UChYiQ0Larcz8qSGgAUR3l8A (non vérifiée, donc pas de miniature perso) |
| Facebook | page 1438525032671273 |
| Marque Discowalk (autre projet) | blogId 7898726 |
| Site | desktop2000.com |

URL d'un média hébergé ici :
`https://raw.githubusercontent.com/alexis-mallet/desktop2000-social/main/<chemin>`

## 2. Règles de marque (non négociables)

- Ne jamais citer le nombre de jeux de l'app.
- Français uniquement, une seule langue par post.
- Typo lisible : **Inter ExtraBold** partout (le pixel « Jersey 15 » a été jugé illisible).
- **Depuis le 01/12 : uniquement des Reels, aucun carrousel** (consigne d'Alexis). Varier les formats, en pixel art dessiné par code (pas d'IA).
- Consigne d'Alexis (01/12) : tester les formats en continu jusqu'à trouver la bonne formule, mesurer, réorienter.
- Reels verticaux 1080×1920, **≤ 20 s**, hook fort dès la première seconde (texte à l'écran dès la frame 0).
- Dernière slide des carrousels : **desktop2000.com** (carte de fin `carrousels/dump/dump_fin.jpg`).
- Horaires : **matin ou fin d'après-midi, jamais en journée**. Créneaux utilisés : 7:30, 8:30, 9:45, 17:00, 18:30.
- Contenu : nostalgie années 2000 **grand public** (références communes des millennials : MSN, PC familial, récré, goûter, été, chambre d'ado…). Pas de sujets niche (disquettes, specs techniques).
- Mettre les **jeux** en avant avec de vrais extraits de gameplay qui montrent le fun (Mission Tortue = l'hélico/Flappy Bird, Chatapulte = Worms, City Ride = runner, Croque-pixels = Pac-Man).
- Photos : vraies photos (Unsplash, licence libre) **sans visages**, objets variés « ère 2005 », pas que de la tech. **Pas de pixel art généré par IA** (rejeté).
- Ne jamais copier un post d'un autre compte : on recrée le format.
- Pas de logos réels. Parodie OK (« Grand Theft Desktop »).

## 3. Règles Metricool apprises

- **Trial Reels Instagram : interdits** pour l'instant (« Not Enough Followers »). Toujours `instagramData.type = "REEL"`.
- **YouTube = post séparé**, sans `videoThumbnailUrl` (sinon avertissement « Could not upload video thumbnail » tant que la chaîne n'est pas vérifiée). `youtubeData.type = "short"`, `madeForKids: false`, catégorie GAMING.
- TikTok : photos en **JPG** uniquement. Carrousel photo : `tiktokData.autoAddMusic = true`.
- Pour la couverture d'une vidéo : `videoCoverMilliseconds` (marche partout).
- Instagram/Facebook se déconnectent parfois dans Metricool (erreurs « Instagram was disconnected », « No Facebook page connected » du 25 au 27/11). Vérifier les statuts avec `getScheduledPosts` sur la période passée et reprogrammer les échecs.
- `updateScheduledPost` demande id + uuid, et l'id change après chaque mise à jour.

## 4. Rythme visé

TikTok 5 posts/jour, Instagram 2/jour, YouTube 3/jour.
Formats qui marchent sur TikTok (25/10–16/11) : « Ce PC dormait depuis 2006 » (1437 vues), le modem (1370), les démarrages Windows (1303). Base habituelle : 250–350 vues.

## 5. Planning en place (au 30/11)

| Date | Heure | Contenu | Réseaux |
|---|---|---|---|
| 01/12 | 7:30 | Trial MSN « Elle a mis 10 minutes à l'écrire » | TT, IG, FB + YT |
| 01/12 | 9:45 | Chatapulte « Le jeu qui a ruiné des amitiés » (reprise) | IG, FB |
| 01/12 | 17:00 | Trial POV « On l'a rallumé après 20 ans » | TT, IG, FB + YT |
| 01/12 | 18:30 | Carrousel « Les étés de ton enfance » (reprise) | IG, FB |
| 02/12 | 7:30 | Trial Démineur A/B/C | TT, IG, FB + YT |
| 02/12 | 9:45 | Écran cathodique (reprise) | IG, FB |
| 02/12 | 17:00 | Trial gravure de CD | TT, IG, FB + YT |
| 02/12 | 18:30 | City Ride « POV : il est 2h » (reprise) | IG, FB |
| 03/12 | 7:30 | Trial Top 5 PC familial | TT, IG, FB + YT |
| 03/12 | 9:45 | Défragmentation (reprise) | IG, FB |
| 03/12 | 17:00 | Trial vrai/faux Démineur | TT, IG, FB + YT |
| 03/12 | 18:30 | « Arrête de scroller » (reprise) | IG, FB |
| 04/12 | 7:30 | Trial Snake satisfaisant | TT, IG, FB + YT |
| 04/12 | 17:00 | Trial « 3 bruits » | TT, IG, FB + YT |
| 04/12 | 18:30 | Logo animé Grand Theft Desktop | TT, IG, FB + YT |

### Série pixel art du 05/12 au 15/12 (44 posts Metricool programmés en publication auto le 01/12, accord d'Alexis)

Créés d'abord en brouillon, puis passés en **programmé** (draft: false) le 01/12 après l'accord d'Alexis. Mesure des vues par format (P / T / Q) prévue le 07/12, puis suite à partir du 16/12 en doublant le format gagnant.

**08/12 :** à la demande d'Alexis, plus de musique synthé. Les 15 Reels restants (P8 du 08/12 17:00 → P6 du 15/12) ont été refaits sans musique, bruitages discrets seuls (`NOMUSIC=1 python3 reels_X.py …`, fichiers `videos/px/*_v2.mp4`), et remplacés dans Metricool. Pour la suite : pas de son généré par code, viser de vrais bruitages CC0 ou la musique de la bibliothèque IG/TikTok.
2 Reels par jour, 7:30 et 17:00, TikTok + Instagram + Facebook (+ YouTube Short séparé). Fichiers : `videos/px/`. Textes : `studio/planning_px.json`.
Trois formats testés en parallèle :
- **P = « POV : … en 2005 »** (`studio/reels_pov.py`) : 5 à 7 vignettes pixel, légende en bas. P1 sortie d'école, P2 décembre, P3 24 décembre, P4 mercredi, P5 22h, P6 vacances de Noël, P7 vendredi soir, P8 ta chambre.
- **T = « Comment ça marchait ? »** (`studio/reels_tech.py`) : 5 étapes expliquées. T1 grésillement GSM, T2 filtre ADSL, T3 télécarte, T4 rembobiner VHS, T5 souffler dans les cartouches, T6 infrarouge vu par la caméra, T7 flash du jetable, T8 antichoc CD.
- **Q = « Devine l'objet »** (`studio/reels_quiz.py`) : 3 objets pixelisés qui deviennent nets.

| Date | 7:30 | 17:00 |
|---|---|---|
| 05/12 | T1 | P1 |
| 06/12 | Q1 | T2 |
| 07/12 | P2 | T3 |
| 08/12 | Q2 | P8 |
| 09/12 | T4 | P5 |
| 10/12 | P4 | Q3 |
| 11/12 | T5 | Q4 |
| 12/12 | T6 | P7 |
| 13/12 | Q5 | T7 |
| 14/12 | P3 | T8 |
| 15/12 | Q6 | P6 |

**Rien n'est programmé après le 15/12.** Prochaine étape : comparer les vues par format (P / T / Q) sur TikTok et Instagram, puis produire la suite en doublant le format gagnant.

## 6. Questions encore ouvertes

- Vérifier la chaîne YouTube Desktop 2000 (youtube.com/verify) pour réactiver les miniatures personnalisées.
- Les extraits Coupe-légumes et Croque-pixels filmés par le robot sont trop pauvres en action : il faut améliorer le bot (viser les légumes, suivre les pastilles) avant d'en faire des reels.

## 7. Atelier de production (`studio/`)

Scripts Python/Node utilisés pour fabriquer les reels et carrousels :

| Fichier | Rôle |
|---|---|
| `pix.py` | Palette, polices, helpers de dessin |
| `sfx.py` | Sons synthétisés (clics, ding MSN, modem, chiptune, accord final) |
| `trials.py` | `text_box()` (pilules de texte Inter), les 8 formats de trial reels |
| `compose.py` | `build(name, segs, overlays, music, extra_sfx)` : monte un reel à partir de dossiers de frames JPG 1080×1920 + textes + son, sortie `out/<name>.mp4` |
| `reels_batch.py` | Les 5 reels « jeu + hook » du 24/11 (exemple à copier) |
| `reel_tortue.py`, `reel_chat.py` | Reels Mission Tortue et Chatapulte |
| `rec_stage.js` | Filme un jeu arcade image par image : `node rec_stage.js <jeu> <secondes> <dossier> [seed]` |
| `rec2.js`, `rec3.js` | Enregistreurs Mission Tortue (bot) et Chatapulte (CPU contre CPU) |
| `covers.py` | Couvertures texte des carrousels (1080×1350) |
| `gta.py`, `logo.py` | Parodie Grand Theft Desktop (reels + logo animé) |
| `voice.py`, `asr.py` | Voix piper-tts (fr_FR-tom-medium) et vérification whisper |
| `px05.py`, `props05.py` | Moteur des Reels pixel art (toile 180×320 ×6, hook en haut, légendes, fondu pixel, carte de fin) et décors/objets réutilisables. `python3 reels_pov.py P1` → `out/P1.mp4`, `python3 reels_pov.py P1 check` → planche de contrôle |
| `patches/` | Fichiers du jeu modifiés **uniquement en local** pour filmer (voir ci-dessous) |

### Remonter l'atelier dans une nouvelle session

1. Cloner ce dépôt et copier le code de l'app (dossier `~/Apps/Desktop 2000`, ou l'archive `marketing/_d2k_web_snapshot.tgz` sur le Mac) dans `d2k/`.
2. Copier `studio/patches/src/...` par-dessus `d2k/src/...` (ajoute `window.__manual`, `window.__stage.frame(dt)`, `window.__helico.frame()`, `window.__autoplay` pour Chatapulte, et le journal des sons `window.__sfxLog`). **Ne jamais pousser ces patchs dans l'app en production.**
3. `cd d2k && python3 -m http.server 8420`, puis Playwright (viewport 360×640, deviceScaleFactor 3 → frames 1080×1920). Le bandeau d'aide du jeu se saute avec `localStorage['recre:seen-<id>'] = 'true'`.
4. Dépendances : Pillow, numpy, ffmpeg, polices Inter (`/usr/share/fonts/opentype/inter/`), piper-tts + voix fr_FR-tom-medium (à télécharger depuis les releases GitHub de sherpa-onnx/piper, Hugging Face est bloqué).
5. Écrire un script sur le modèle de `reels_batch.py`, rendre dans `out/`, regarder 3 images clés, pousser la vidéo dans `videos/…` de ce dépôt, puis programmer dans Metricool avec l'URL raw.

### Photos

Unsplash est bloqué depuis l'atelier : on choisit les photos dans Chrome (unsplash.com, filtre licence libre, pas de `premium_photo`) et on passe directement l'URL à Metricool :
`https://images.unsplash.com/photo-<ID>?w=1080&h=1350&fit=crop&q=85&fm=jpg`

Photos déjà utilisées (à ne pas réutiliser trop vite) : Tamagotchi 1781409701110-18cad955a0a1, bocal de bonbons 1705591395362-6af983146611, cartes Pokémon 1613771404784-3a5686aa2be3, téléphone à clapet 1731909008517-e8ece183974d, bracelets 1766560359809-3a727c487fe6, iPod 1784985763124-7d58b5028ead, yo-yos 1646954843635-126c0fe8f3d7, rollers 1661977597038-09720d68badf, CD 1618034100983-e1d78be0dc80, lampe à lave 1709177674961-49c9a36b9799, pile de CD 1584980959228-79409574bef2, boule à facettes 1560987617-6de57e3d0574, ressort 1594352482403-21fa735068ce, iPod classic 1641060265920-8e4f31d5828c, Rubik's Cube 1496354265829-17b1c7b7c363, tente 1504280390367-361c6d9f38f4, seau de plage 1606459881381-2240e5f87bd4, glace 1497034825429-c343d7c6a68f, appareil jetable 1592044799155-1d00a3c80792, carte postale 1742415888252-10b1cdbb643e, marelle 1654917475197-e5b701b1dee8, corde à sauter 1516876345887-6dd74f80787a, pop-corn 1691480213129-106b2c7d1ee8.

## 8. Idées prêtes à produire

- Reels jeux avec hooks : « Fruit Ninja… mais avec des légumes » (Coupe-légumes), « Tu te souviens de Pac-Man ? » (Croque-pixels), « Ne cligne pas des yeux » (Mission Tortue).
- Carrousels souvenirs : « La récré » (billes, élastique, osselets, cartes), « Le goûter / la boum » (gâteau d'anniversaire, sodas, pop-corn, boule à facettes), « Les vacances en 2005 ».
- Format couverture : texte Inter sur fond bleu nuit, mot-clé en jaune, « Swipe → ».


### ARRÊT (14/12, 23h59) : quiz et rendu pixel art rejetés par Alexis
« les quizz c'est nul, le rendu est moche rien ne va » puis « arrête tout de suite de publier les objets à découvrir ». Les 18 posts quiz restants (Q6 du 15/12 7:30 + Q7-Q14 du 16 au 23/12) sont passés en BROUILLON dans Metricool : ne jamais les reprogrammer. Q15-Q20 abandonnés. Ne plus produire de quiz ni ce style pixel art par code ; attendre 1-2 Reels de référence d'Alexis avant de repartir. Reste programmé : POV « vacances de Noël » 15/12 17:00 (question posée à Alexis).

### (Historique) Série quiz du 16 au 23/12, retirée le 14/12
Gagnant du test 05-15/12 : « Devine l'objet » (TT 282 vues moy., zapping IG 37 % vs 48-57 %). 8 Reels Q7-Q14, `studio/reels_quiz2.py` (`SILENT=1 python3 reels_quiz2.py Q7`), 11,4 s, 3 objets x 3,2 s, coupe toutes les 0,8 s, objet qui bouge dès la 1re image, rendu muet puis musique = valse de Chopin en la mineur, enregistrement CC0 (`studio/music/`, voir LICENCE.txt), fichiers `videos/quiz/Q*_piano.mp4`. 1 Reel/jour à 17:00, du 16 au 23/12. Fichiers : `videos/quiz/Q7..Q14.mp4`.

### 17/12 : Reels filmés sur de vraies parties de l'app (aperçus, rien de programmé)
Après le rejet du pixel art par code, Alexis a demandé (17/12, 1h) « du contenu incroyable, forts hooks, rendu beau ». desktop2000.com est maintenant autorisé dans le réseau du cloud.
Méthode : `studio/vraies-parties/` (Playwright + horloge simulée, capture image par image 1080×1920 ; module du jeu patché en local pour piloter un bot ; montage `*_edit.py` + `comp.py`, piano Chopin CC0).
Vidéos : `videos/vraies-parties/` R1 Démineur A ou B, R2 Gratte-ciel 100 étages, R3 Snake tout l'écran, R4 Mission Tortue 1000 m. **Programmés le 17/12 (accord d'Alexis « tout ») : 1 par jour à 18:30 du 17 au 20/12, IG+FB+TT + YouTube séparé, publication auto.**
À savoir : dans Snake, remplir tout l'écran affiche « PERDU » (die() appelé sur la victoire) ; le Reel s'arrête sur l'écran plein.
