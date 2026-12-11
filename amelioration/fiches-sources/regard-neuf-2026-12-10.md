# Regard neuf sur data/modeles.json (81 fiches) — 10 décembre 2026

Lecture seule. Rien n'a été modifié dans /home/claude/vroum. Scripts d'essai : `/tmp/fiches/boucle/titres40.py` et `/tmp/fiches/boucle/essai_motifs.py`.

Budget web : 13 pages ouvertes (web_fetch, extraits ciblés) + 2 recherches = 15.
Limite à connaître : web_fetch renvoie des extraits, pas la page entière. Une affirmation « hors page ouverte » peut se trouver dans une autre source citée par la fiche ; j'ai recoupé avec `amelioration/fiches-sources/` pour le dire.

## Notes par axe

| Axe | Note | Preuve |
|---|---|---|
| Exactitude sourcée | 7 | 42 affirmations contrôlables sur la page ouverte : 35 retrouvées, 7 retrouvées sur le fond mais sans le chiffre, 0 contredite. Soit 83 % au sens strict, sous l'objectif de 9 sur 10. |
| Couverture | 6 | 4 fiches sur 12 ont une panne chère absente, appuyée par une page (Seat, Clio, Boxster, W124) ; 3 autres de mémoire seulement. Presque aucun coût chiffré. |
| Détection | 7 | 38 titres sur 40 bien classés (95 %), versions justes sur les 38. Les 2 ratés sont des cas courants : année en tête (format britannique) et motif `impreza` seul. |
| Repère de prix | 6 | 60 fiches sur 80 ont un repère sourcé et une note honnête. Mais une quinzaine de versions sortent à un facteur 2 du marché, et 6 repères mélangent encore des générations. |
| Utilité à la visite | 7 | La plupart des pannes disent comment les voir, 5 contrôles par fiche. La fiche Seat reste générique (aucun geste sur le moteur). |

## 1. Contrôle de 4 affirmations par fiche (48 au total)

Légende : R = retrouvée ; P = fond retrouvé, chiffre ou précision absent de la page ouverte ; H = hors page ouverte (rattachée par le projet à une autre source citée) ; C = contredite.

| Fiche | Page ouverte | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| peugeot-205-gti | hagerty.co.uk/articles/buying-guide-peugeot-205-gti-1984-1994 | R roulements à aiguilles du train arrière, carrossage négatif, essieux reconditionnés | R cale entre bloc et carter propre au 1.9 | R tôle derrière les phares, longerons, tablier, plancher sous banquette, coffre, supports de pare-chocs | R débitmètre usé, CO irréglable |
| renault-clio-sport | automobile-sportive.com/guide/renault/clio16s.php | R 140 ch puis 137 ch catalysée (la page dit juillet 1992) | R surconsommation d'huile et casses 1993-95 | R seconde qui saute, boîte fragile | R rouille des ailes arrière, pannes électriques listées |
| citroen-xantia-activa | automobile-sportive.com/guide/citroen/xantiav6activa.php | R 10 sphères, 30 à 130 € | R environ 2 750 V6 Activa (page : 2 747) | H pompe HP qui fuit sur l'alternateur | H courroie tous les 120 000 km |
| bmw-e30 | classicsworld.co.uk/guides/bmw-e30-3-series-buyers-guide/ | H courroie M20 « tous les 4 ans » (la page dit 36 000 miles, sans durée) | R culasse fissurée sous l'arbre à cames | P arbre à cames M10 et M40 oui, « 3 ans » non | P petit pont qui siffle oui, « 120 000 miles » non |
| mercedes-w124 | hagerty.co.uk/articles/buyers-guide-mercedes-w124 | R faisceau biodégradable (page : voitures dès 1993, 1 200 £) | R rouille aggravée après 1993, peinture à l'eau | H fuite au couvre-chaîne sur l'alternateur (la page dit : l'huile descend le long du faisceau) | H chaîne des 4 cylindres vers 60 000 miles |
| porsche-boxster-986 | hagerty.co.uk/.../buying-guide-porsche-boxster-986-1996-2004/ | R IMS double puis simple rangée dès 2000, 1 400 £ | P chemises fissurées et mayonnaise oui, « avant 50 000 miles » non | P radiateurs avant corrodés oui, « 6 à 8 ans, 1 200 £ » non | R vase d'expansion, coffre humide, environ 250 £ |
| mazda-mx5-na | hagerty.co.uk/articles/buyers-guide-mazda-mx-5-mk1-1989-1998/ | R vilebrequin short nose, poulie à 4 fentes | R rouille bas d'aile arrière devant la roue, écoulements | H courroie 60 000 miles ou 6 ans | R joint torique du capteur d'arbre à cames |
| honda-s2000 | hagerty.co.uk/articles/buying-guide-1999-2010-honda-s2000 | R 1 litre aux 1 000 miles | R vidange 6 000 miles ou 6 mois | R capote environ 1 000 £ | P silentblocs grippés oui, « 70 000 à 80 000 miles » non |
| subaru-impreza-gt | hagerty.co.uk/articles/buying-guide-subaru-impreza-turbo | P rouille des tourelles arrière oui, « dépose de l'aile » non | R 5e qui saute, réparable sans dépose | R longerons avant à contrôler | R claquement de piston, bielles, segments, joints de culasse, cache-culbuteurs |
| lancia-delta-integrale | hagerty.co.uk/articles/buying-guide-lancia-delta-integrale | R courroie 36 000 miles (8v), 24 000 (16v) | R pression d'huile d'au moins 1 bar au ralenti | R bord arrière du toit, charnières de hayon | R 22 400 £ (8v bon état), 44 100 £ (Evo I) |
| mg-f | classicsworld.co.uk/guides/mgf-buyers-guide | R joint de culasse, joint multicouche, trappe et clé de 10 | R berceaux rouillés = passer son chemin | P 35 cm oui ; « sphères plus fabriquées depuis 2000 » non, la page parle d'unités regonflables de nouveau disponibles | R direction assistée : fusible 40 A, boîtier derrière la boîte à gants |
| seat-ibiza-cupra | automobile-sportive.com/guide/seat/ibizacupra.php et ibiza2cupra.php | R moteur ABF 150 ch, 1996 | R commande par câbles imprécise | R Cupra R 180 ch, OZ 16 pouces, Brembo, cache Seat Sport | R débitmètre et lève-vitres sur 1.8T |

Décompte : R 35, P 7, H 6, C 0.
- Sur les 42 contrôlables : 35 retrouvées en entier (83 %), 42 sur le fond (100 %).
- Les 7 P viennent d'une même cause : une phrase de fiche fusionne deux sources, et le chiffre vient de l'autre page.

Écarts de détail relevés au passage :
- Xantia : la fiche dit « V6 dès janvier 1997 », la page donne la production de la phase 1 à partir de 09/1996.
- W124 : la fiche ne reprend pas le coût du faisceau (1 200 £ posé, Hagerty).
- E30 : la fiche ne donne aucun kilométrage pour la courroie M20 alors que Classics World écrit 36 000 miles.
- Clio : la page cite le joint de pare-brise qui se décolle, absent de la fiche.
- Integrale : Hagerty signale le piège des voitures vendues neuves en Suisse, absent de la fiche.

## 2. Pannes chères manquantes

Appuyées par une page :

| Fiche | Panne manquante | Appui |
|---|---|---|
| seat-ibiza-cupra | Courroie de distribution du 1.8T : casses vers 70 000 à 80 000 miles, moteur irréparable ; à refaire avec tendeur et pompe à eau tous les 60 000 miles ou 4 à 5 ans | https://www.caradvertcheck.co.uk/problems/seat/ibiza ; https://www.torquecars.com/volkswagen/1-8t-problems.php ; https://uk.haynes.com/blogs/tips-tutorials/16-cars-that-use-the-vag-1-8-20v-turbo-engine |
| seat-ibiza-cupra | 1.8T : boues d'huile qui bouchent la crépine (jusqu'à 3 000 €), pompe à eau à turbine plastique, bobines | https://www.carchecker.pro/reports/seat_ibiza_mk3_fr_1.8t.html (même moteur, Ibiza suivante) ; https://www.bar-tek.com/common-problems-with-the-1.8t-engine |
| renault-clio-sport | Courroie de distribution, galets et pompe à eau (« parmi les opérations les plus chères ») et joint de culasse si l'huile n'est pas chaude. Aucune ligne sur la distribution dans la fiche, ni dans `a_verifier` | https://www.automobile-sportive.com/guide/renault/clio16s.php (source déjà citée) |
| porsche-boxster-986 | Trains roulants : silentblocs et bras à refaire tous les 5 ans environ. La fiche n'a aucune ligne sur la suspension | https://www.hagerty.co.uk/articles/buying-guides/buying-guide-porsche-boxster-986-1996-2004/ (source déjà citée) |
| mercedes-w124 | Évaporateur de climatisation : planche de bord à déposer (20 heures selon le guide 500 E), 1 000 à 2 000 £ | https://drive-my.com/mercedes-benz-500e-e500-and-e60-w124-series-buying-guide ; https://legendscars.pl/en/news/w-c-a124-poradnik-zakupowy |
| mercedes-w124 | Coûts absents : joint de culasse M104 environ 1 000 à 1 500 £, faisceau 750 à 1 200 £ | https://www.practicalclassics.co.uk/articles/buying/mercedes-benz-w124 ; https://forums.mbclub.co.uk/threads/w124-coupe-buyers-guide.220983 |

De mémoire de marchand, non vérifié sur une page (à contrôler avant d'écrire) :
- bmw-e30 : M3, réfection du moteur S14 (chaîne, jeu aux soupapes, bas moteur) ; la fiche ne traite que les fausses M3.
- subaru-impreza-gt : courroie de distribution de l'EJ20 (moteur à interférence), embrayage.
- peugeot-205-gti : courroie de distribution du XU, roulements et synchros de boîte BE.
- porsche-boxster-986 : embrayage et volant bimasse, séparateur d'huile.
- citroen-xantia-activa : boîte automatique ZF 4HP20 des V6 Exclusive (la fiche couvre aussi les V6 non Activa).

Rien à ajouter au-dessus de 1 000 € pour mazda-mx5-na, honda-s2000, lancia-delta-integrale et mg-f.

Point de contradiction entre sources à trancher : la fiche W124 dit « chaîne à remplacer vers 100 000 km » (Classics World), Practical Classics écrit qu'elle n'a pas d'intervalle et dure la vie de la voiture.

## 3. Cohérence des prix

Calcul : valeur × (1 + bonus), GBP × 1,15. Mon estimation du marché fin 2026 est une opinion de marchand, non sourcée.

### Trop bas d'un facteur 2 ou plus

| Fiche / version | Calcul | Marché selon moi | Remarque |
|---|---|---|---|
| mercedes-190 / evo | 67 500 € | Evo I plus de 100 000 €, Evo II plus de 250 000 € | un seul motif `evo` pour deux voitures |
| bmw-e31 / csi | 34 500 € | 100 000 € et plus | relevé de 2019 |
| porsche-928 / gts | 36 800 € | 70 000 à 100 000 € | gt à 25 800 € aussi bas |
| porsche-944-968 / turbo-s2 | 18 100 € | Turbo 35 000 à 50 000 € | Turbo et S2 dans la même version |
| peugeot-405-mi16 / t16 | 10 800 € | 25 000 à 40 000 € | |
| renault-21-turbo (base) | 6 000 € | 15 000 à 25 000 € | article de 2019 |
| citroen-bx-sport / sport | 5 000 € | 15 000 à 25 000 € | article de 2019 |
| peugeot-106-sport / rallye | 7 150 € | 12 000 à 20 000 € | L'argus 2020 |
| citroen-ax-sport / sport | 7 000 € | 12 000 à 18 000 € | la note elle-même dit « à partir de 7 500 € » |
| peugeot-306-sport / gti6 | 5 270 € | 8 000 à 15 000 € | médiane de toutes les 306 ; Rallye sans version, à 4 050 € |
| vw-corrado / vr6-g60 | 5 870 € | 12 000 à 20 000 € | la note de la fiche donne la VR6 à 8 400 £, soit 9 660 € |
| fiat-coupe / 20v-turbo | 5 260 € | 10 000 à 18 000 € | |
| alpine-gta-a610 / a610 | 23 000 € | 40 000 à 60 000 € | v6-turbo à 16 100 € aussi bas |
| lancia-delta-integrale / evo | 38 600 € | 60 000 à 90 000 € | la note de la fiche donne l'Evo I à 44 100 £, soit 50 700 € |
| saab-900-turbo / turbo, t16 | 6 900 et 8 300 € | 10 000 à 18 000 € | médiane qui inclut les 900 NG ; la note dit 7 000 à 8 000 £ |

### Trop haut d'un facteur 2 ou plus

| Fiche / version | Calcul | Marché selon moi | Remarque |
|---|---|---|---|
| bmw-e30 (base, 316i ou 318i) | 14 400 € | 5 000 à 8 000 € | le repère est la médiane 325i, puis la 325i reprend +35 % (19 400 €) : c'est le piège « version haute × son propre bonus » de la grille |
| alfa-155 (base, 1.8 ou 2.0 TS) | 13 000 € | 3 000 à 6 000 € | médiane de 20 ventes dont beaucoup de V6 américaines |
| subaru-impreza-gt (base) | 19 000 € | une Impreza non turbo vaut 2 000 à 5 000 € | le motif `impreza` seul prend toutes les Impreza |
| mazda-mx5-nb (base) | 10 000 € | 4 000 à 6 500 € | même valeur que la NA (9 970 €) alors que la NB vaut nettement moins |

Même défaut en plus petit : bmw-e36 (repère = 328i, puis 328i +20 %), nissan-skyline (médiane GT-R comprises, puis gtr +80 %).

### Repères qui mélangent des générations sans être à null

honda-prelude (1979-2001), honda-crx (toutes générations, ventes américaines), nissan-skyline, nissan-300zx (Z31 et Z32), saab-900-turbo (900 NG comprise), peugeot-306-sport (toutes les 306). La grille demande null dans ce cas pour un 7.

### `provision_eur` incohérents

- Provision proche ou au-dessus du repère : mg-f (2 000 pour 1 954 €), citroen-bx-sport (3 000 pour 2 500 €), opel-calibra (3 000 pour 3 680 €), citroen-xantia-activa (4 000 pour 5 000 €), fiat-coupe (3 000 pour 4 050 €), mercedes-slk-r170 (2 500 pour 3 450 €). Toute annonce de ces modèles ressort perdante.
- Mêmes mécaniques, provisions différentes : peugeot-106-sport 1 500, citroen-saxo-vts 2 000, citroen-ax-sport 2 000 ; peugeot-205-gti 2 000 et peugeot-309-gti 2 500.
- Petites sportives comparables : ford-fiesta-xr2 3 500 et fiat-uno-turbo 3 500 contre vw-golf-gti 1 800 et peugeot-205-gti 2 000.

### `demande` incohérents

- citroen-saxo-vts 4 contre peugeot-106-sport 3 : la 106 (Rallye, S16) est la plus recherchée des deux.
- jaguar-xk8 : bonus coupé à −20 % alors que le coupé, plus rare, se vend au niveau du cabriolet.

## 4. Détection : 40 titres inventés

Résultat : 38 sur 40 bonnes fiches (95 %), et la version est juste sur les 38. Liste complète dans `/tmp/fiches/boucle/titres40.py` (12 pièges : Clio 2 RS, Xantia HDi, W211, 987, MX-5 NC, Impreza diesel, Delta HF Turbo, Ibiza TDI, etc.).

Ratés :
1. `2002 Porsche Boxster S 3.2 manual 78k miles` → aucune fiche. Le motif exige l'année après « boxster » ; le format britannique met l'année en tête.
2. `Subaru Impreza 2.0D 150 Sport 2010` → subaru-impreza-gt. Le motif `impreza` seul prend les générations suivantes et les diesels, puis leur applique 19 000 €.

Correctifs essayés en mémoire, sans toucher au dépôt : les 724 titres de `tests/titres_modeles.json` passent toujours (724 sur 724) et les 2 ratés sont corrigés.
- porsche-boxster-986, ajouter à `motifs` : `\b(199[6-9]|200[0-3])\b(?! ?(km|kms|miles|euros?|€)).{0,25}boxster(?!.{0,30}\b98[127]\b)`
- subaru-impreza-gt, remplacer `motifs` par : `^(?!.*(\b20(0[89]|[12]\d)\b|diesel|\b2[.,]0 ?d\b|\bxv\b)).*impreza`
- Reste ouvert : une Impreza 1.6 ou 2.0 non turbo d'avant 2008 est encore prise par la fiche.

## 5. Les 3 écarts les plus coûteux, par gain attendu

### Écart 1 — Prix de revente faux par version (axe repère de prix, de 6 vers 7)

C'est le chiffre qui décide d'un achat. Trois correctifs se déduisent des pages déjà citées :

- `bmw-e30.versions` : passer `325i.bonus` de 0.35 à 0.0 (le repère est déjà la médiane 325i) ; passer `318is.bonus` de 0.20 à 0.0 ; ajouter après elles `{"cle": "4-cylindres", "motif": "\\b31[68] ?i?\\b", "bonus": -0.45, "nom": "316 / 316i / 318i"}`. Appui : https://www.theclassicvaluer.com/cars/BMW/3-Series-(E30)-325i. Le −0.45 est mon estimation, à sourcer.
- `vw-corrado.versions` : scinder `vr6-g60` en `{"cle": "vr6", "motif": "vr6", "bonus": 1.0}` (8 400 / 4 252 = 1,98, chiffre de la note) et `{"cle": "g60", "motif": "g60", "bonus": 0.2}`. Appui : https://www.theclassicvaluer.com/cars/volkswagen/corrado.
- `lancia-delta-integrale.versions.evo.bonus` : de 0.5 à 1.0 (44 100 / 22 400 = 1,97). Appui : https://hagerty.co.uk/articles/buying-guide-lancia-delta-integrale.

À faire ensuite avec une source datée : scinder `mercedes-190.evo` (Evo I, Evo II) et `porsche-944-968.turbo-s2`, rafraîchir les repères de 2019-2020 (R21 Turbo, BX Sport, 106 Rallye, E31 CSi), mettre à null les 6 repères toutes générations.

### Écart 2 — Fiche seat-ibiza-cupra : aucune panne moteur, pas de repère (couverture et prix)

- `problemes`, ajouter en gravité `critique` : « Cupra 1.8T et Cupra R : courroie de distribution. Des courroies ont cassé vers 110 000 à 130 000 km (70 000 à 80 000 miles) et le moteur est alors irréparable. À refaire avec tendeur, galets et pompe à eau (turbine plastique d'origine) tous les 100 000 km (60 000 miles) ou 4 à 5 ans. Sans facture, à faire tout de suite. » Appui : https://www.caradvertcheck.co.uk/problems/seat/ibiza et https://www.torquecars.com/volkswagen/1-8t-problems.php.
- `problemes`, ajouter en gravité `important` : « Cupra 1.8T : huile de synthèse obligatoire et vidanges rapprochées. Des vidanges espacées laissent des boues qui bouchent la crépine d'huile ; le turbo est le premier à en souffrir. Bobines d'allumage : ratés et voyant moteur, panne connue. » Appui : https://uk.haynes.com/blogs/tips-tutorials/16-cars-that-use-the-vag-1-8-20v-turbo-engine et https://www.bar-tek.com/common-problems-with-the-1.8t-engine.
- `a_verifier`, ajouter : « Facture de courroie de distribution et de pompe à eau (date et kilométrage) ; carnet de vidanges ».
- `prix_repere` : `{"valeur": 4000, "devise": "EUR", "note": "cote Cupra 2.0 16V donnée par L'Automobile Sportive en 2018 ; Cupra 1.8T : pas moins de 5 000 € pour un exemplaire d'origine (même site, 2013). Relevés anciens", "source": "https://www.automobile-sportive.com/guide/seat/ibizacupra.php"}`.
- Au passage : la Cupra R est une série de 210 exemplaires selon la page déjà citée (ibiza2cupra.php) ; à ajouter dans `a_verifier`.

### Écart 3 — Pannes chères absentes de trois fiches bien sourcées (couverture, de 6 vers 7)

- `renault-clio-sport.problemes`, ajouter en `important` : « Courroie de distribution, galets tendeurs et pompe à eau : une des opérations les plus chères de l'entretien. Demander la facture datée. Joint de culasse : il lâche si le moteur est sollicité avant que l'huile soit chaude. » Appui : https://www.automobile-sportive.com/guide/renault/clio16s.php. Ajouter « Facture de courroie de distribution » à `a_verifier`.
- `porsche-boxster-986.problemes`, ajouter en `important` : « Trains roulants : silentblocs et bras de suspension à remplacer tous les 5 ans environ pour garder la tenue de route. Chercher les factures ; écouter les claquements sur route dégradée. » Appui : https://www.hagerty.co.uk/articles/buying-guides/buying-guide-porsche-boxster-986-1996-2004/.
- `mercedes-w124.problemes` : compléter la ligne faisceau par « environ 1 200 £ posé par un professionnel (Hagerty) » (https://www.hagerty.co.uk/articles/buyers-guide-mercedes-w124) et ajouter en `important` : « Climatisation : évaporateur qui fuit, placé derrière la planche de bord (une vingtaine d'heures de main-d'œuvre). Vérifier que l'air sort froid et que les moquettes avant sont sèches. » Appui : https://drive-my.com/mercedes-benz-500e-e500-and-e60-w124-series-buying-guide.

### Hors podium, peu coûteux

- Les deux motifs de la section 4 (Boxster année en tête, Impreza récente ou diesel), déjà essayés sur les 724 titres.
- `bmw-e30` : écrire « courroie M20 tous les 4 ans ou 36 000 miles » (Classics World).
- Écrire les chiffres avec leur source dans la phrase quand ils viennent d'une autre page que le reste de la ligne : c'est ce qui fait tomber l'échantillon de 100 % à 83 %.
