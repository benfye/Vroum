# Rapport verif-V3 : mercedes-190, mercedes-w124, mercedes-sl-r129, bmw-e30, bmw-e36, bmw-e34

Validateur : `OK : 6 fiches (bmw-e30, bmw-e34, bmw-e36, mercedes-190, mercedes-sl-r129, mercedes-w124)`.
Contrôle croisé : les 641 titres de test de tous les lots présents dans /tmp/fiches/out (dont nouv-bmw-mercedes : Z3, E31, E39, SLK R170, W126) passent avec mes motifs, aucun vol.
`demande`, `provision_eur`, `bonus`, `id`, `recherche` : inchangés partout.

Abréviations des sources (toutes ouvertes pendant la tâche) :
- CT190 = https://www.classic-trader.com/en/magazine/mercedes-benz-190-w201-buying-guide
- CD190 = https://www.classicdriver.com/en/article/cars/dont-buy-a-mercedes-benz-190-e-without-reading-first
- CSC190 = https://www.classicandsportscar.com/features/buyers-guide-mercedes-benz-w201
- CW190 = https://classicsworld.co.uk/guides/mercedes-190e-w102-buyers-guide (lue, non listée dans `sources`, limite de 4)
- TCV = pages https://www.theclassicvaluer.com/ citées par fiche
- CW124 = https://classicsworld.co.uk/guides/mercedes-w124-buying-guide
- HAG124 = https://www.hagerty.co.uk/articles/buyers-guide-mercedes-w124
- AP124 = https://www.autoplus.fr/occasion/occasion-bien-choisir-une-mercedes-w124-1406975.html
- CSC129 = https://www.classicandsportscar.com/features/buyers-guide-mercedes-benz-sl-r129
- CW129 = https://www.classicsworld.co.uk/guides/mercedes-r129-sl-buyers-guide
- CT129 = https://www.classic-trader.com/en/magazine/mercedes-benz-sl-r129-buying-guide
- HAG129 = https://www.hagerty.com/media/buying-and-selling/definitive-1990-2002-mercedes-benz-r129-sl-buyers-guide
- CWE30 = https://classicsworld.co.uk/guides/bmw-e30-3-series-buyers-guide/
- CSCE30 = https://www.classicandsportscar.com/features/buyers-guide-bmw-e30-3-series
- CJM3 = https://www.carjager.com/blog/article/guide-dachat-bmw-m3-e30-gd.html
- HAGE30 = https://www.hagerty.com/media/car-profiles/bmw-e30-3-series-buyers-guide (lue, non listée, limite de 4)
- CARWOW = https://www.carwow.co.uk/editorial/classic-cars/buying-guides/bmw-e30-3-series-buyers-guide (lue, non listée)
- CWE36 = https://classicsworld.co.uk/guides/bmw-e36-buyers-guide
- PPE36 = https://prestigeandperformancecar.com/bmw/bmw-3-series-e36-buyers-guide
- PHE36 = https://www.pistonheads.com/news/general/bmw-m3-e36--ph-used-buying-guide/41121
- GWE36 = https://insurance.goodwood.com/buyers-guide/bmw-m3-e36
- CWE34 = https://classicsworld.co.uk/guides/bmw-5-series-e34-buyers-guide
- CSCM5 = https://www.classicandsportscar.com/features/buyers-guide-bmw-m5-e34
- PHM5 = https://www.pistonheads.com/news/ph-buying-guides/bmw-m5-e34--ph-used-buying-guide/38136
- DM60 = https://drive-my.com/bmw-m60-and-m62-engines

---

## Bugs de détection communs (corrigés, avec titres de test)

Tous vérifiés sur les motifs d'origine avec la fonction `detecte` du validateur (colonne « avant »).

| Titre | Avant | Après |
|---|---|---|
| Fiat 500e électrique 2021 | mercedes-w124 / 500e (+250 %) | aucun |
| Peugeot 205 GTI 1.9 moins de 500 km depuis révision | mercedes-w124 / 500e (« de 500 » attrapé par `e ?500`) | peugeot-205-gti |
| Renault Clio Williams 124 000 km | mercedes-w124 (« s 124 » attrapé par `s ?124`) | renault-clio-sport |
| Mercedes 300 E essence 1990 | version coupe-cabrio (`ce\b` attrape « essence ») | pas de version |
| Mercedes 280 E W123 1979, Mercedes E 220 CDI W211, Mercedes C 220 d 2016 | mercedes-w124 | aucun |
| Mercedes 190 SL roadster 1958 | mercedes-190 | aucun |
| Mercedes E 220 CDI 190 ch | mercedes-190 (« 190 » = puissance) | aucun |
| Mercedes 190E 2.0 142.600 km | version 2.6 (« 2.6 » dans le kilométrage) | pas de version |
| Mercedes 300 SL Gullwing 1955, 500 SL R107 1985, SL 500 R230 2004 | mercedes-sl-r129 | aucun |
| Peugeot 205 GTI 1.9 plus de 30 ans | bmw-e30 (« de 30 » attrapé par `e ?30\b`) | peugeot-205-gti |
| BMW 325i E36 coupé, 318is E36, 323i E36 | bmw-e30 (fiche placée avant E36) | bmw-e36 |
| BMW M3 1988 2.3 S14 | bmw-e36 / m3 | bmw-e30 / m3 |
| BMW Z3 M Roadster E36/7, BMW Z3 2.8 E36 | bmw-e36 | aucun (libre pour bmw-z3) |
| BMW M3 E46, BMW 328i E46 | bmw-e36 | aucun |
| BMW 540i E39, 530i E39, 535i E28 | bmw-e34 | aucun (libre pour bmw-e39) |
| BMW 325ix touring 1989, BMW 518i 1993, BMW M5 3.6 1991 | aucun | bmw-e30 / bmw-e34 |

Autre bug : le motif de version W124 `coup[ée]` contenait un accent ; le validateur l'aurait refusé (« minuscules sans accents »). Remplacé par `coupe` (les titres sont normalisés).

Vols vérifiés et absents (aucun changement nécessaire) : « 500 SE », « 500 SEL », « 500 SEC », « 300 SE », « 300 SD » (W126) ne correspondent à aucun motif W124 ni R129 ; « SLK 230 Kompressor », « SLK 320 » ne correspondent à rien dans mon lot ; « 840i », « 850i » ne correspondent pas à E34.

Risques restants, non résolubles par le titre seul (la fiche qui gagne est la première dans le fichier) :
- « BMW 325i 1992 » ou « BMW 320i 1993 » sans code : va à bmw-e30 alors que ce peut être une E36. « BMW 323i » sans code ni année : bmw-e30.
- « BMW 520i 1996 », « BMW 540i 1996 » sans code : bmw-e34 (E39 possible). « BMW 530i » sans code ni année : bmw-e34 (E39 ou E60 possibles). L'alerte d'année de `signaux.py` ne joue que si l'année est extraite.
- « Mercedes E 220 1998 » (W210) ou « Mercedes E 500 2004 » sans code : mercedes-w124. « Mercedes 280 E 1979 » sans « W123 » : mercedes-w124.
- « Mercedes 500 SL » sans année ni code (R107 possible) et « SL 500 » sans année (R230 possible) : mercedes-sl-r129.
- « Mercedes 190 D » des années 60 (W110/W121) : mercedes-190.
- « BMW 316i Compact » sans « E36 » : aucune fiche (le motif E36 n'a jamais contenu 316i, 320i, 325i ; non ajouté, hors bug net).
- 400 E / E 420 / E 60 AMG (sans « W124 ») ne sont pas attrapées ; non ajoutées.

---

## mercedes-190

### Affirmation → source
| Affirmation | Source |
|---|---|
| Production déc. 1982 à 1993, environ 1,88 million ; restylage 1988 | CSC190, CD190, CT190 |
| 2.3-16 dès sept. 1983, 2.5-16 en 1988, Evo I et II 502 ex. chacune | CSC190, CD190 |
| Chaîne simple avant mi-1988 sur M102 (dont 2.3-16) et M103, double ensuite (dont 2.5-16) ; s'allonge, peut casser ; bruit à froid ; changer chaîne, guides, tendeur | CD190, CSC190 |
| Rouille points de levage avant et ailes arrière ; 2e série mieux protégée | CT190, CD190 |
| Ailes avant devant le passage de roue, ancrages de berceau arrière, bas de portes, caches plastiques | CW190, CD190 |
| Doublures d'ailes sous lave-glace et batterie | CSC190 |
| Coffre, puits de roue de secours | CD190 |
| Biellettes de direction usées tôt ; fuites de boîte manuelle ; sièges affaissés avant millésime 1989 | CT190 |
| Jeu de plus de deux doigts = boîtier de direction, réfection coûteuse | CD190, CW190 |
| 2.6 : joint de culasse, huile dans le liquide côté 6e cylindre ; fuites d'huile du six cylindres | CD190, CW190 |
| Joint de culasse par manque d'inhibiteur de corrosion | CSC190 |
| KE-Jetronic : fuites doseur et injecteurs, ralenti instable, spécialiste, réparation chère | CD190 |
| 16S : suspension arrière hydropneumatique autonivelante ; pièces 16S rares | CSC190, CD190 |
| Hauts de panneaux de porte qui cassent | CSC190 |
| Prix : 5 000 à 10 000 € (2.0/2.3 état 3), 16S dès 30 000 € environ | CT190 (section marché oct. 2026) |
| Médiane 2.3-16 : 19 116 £ depuis 2020, 138 ventes | https://www.theclassicvaluer.com/cars/mercedes-benz/(w201)-190-e-2.3-16 |

### Avant → après
- `motifs` : `w ?201` → `\bw ?201\b` ; les deux motifs « mercedes … 190 » refusent maintenant « 190 SL » et « 190 ch/cv/km » (bugs ci-dessus).
- `versions` 2.6 : `2\.6|2,6|six|6 ?cyl` → `(?<![\d.,])2[.,]6(?!\d)|\bsix\b|6 ?cyl` (kilométrage « 142.600 » pris pour une 2.6).
- `generations` : « 1re série (1982-88), 2e série restylée (sept. 1988-93…) » → précisé (W201, berline seule, 16S, Evolution). Source CSC190, CD190.
- Problème 1 : « 2.3-16 : chaîne simple rangée ; casse = moteur détruit » → étendu à tous les moteurs d'avant mi-1988 (M102 et M103), « peut casser » (CD190, CSC190). « Moteur détruit » retiré : les sources parlent de dégâts coûteux, pas de destruction systématique.
- Problème « M102/M103 : guides et tendeur, joint de culasse du 2.6 qui suinte l'huile » → scindé : chaîne (problème 1) et joint de culasse du 2.6 décrit selon CD190.
- Problème KE-Jetronic : « relais OVP et doseur, démarrage difficile à chaud », mineur → « fuites doseur et injecteurs, ralenti instable », important (CD190). Relais OVP retiré (voir non vérifié).
- Ajoutés : joint de culasse par liquide négligé (CSC190) ; suspension hydropneumatique et pièces des 16S (CSC190, CD190) ; panneaux de porte (CSC190).
- `rouille` : retiré « encadrement du toit ouvrant » (non confirmé) ; « support de batterie » → « doublures d'ailes sous le bocal de lave-glace et sous la batterie » ; ajoutés ailes avant, ancrages de berceau, coffre.
- `a_verifier` : « authenticité (code moteur M102.983 ou M102.990) » → « numéros de châssis et de moteur concordants » (codes non confirmés).
- `prix_repere` : valeur et note inchangées sur le fond, relues et confirmées (CT190 et TCV) ; précision « depuis 2020 selon The Classic Valuer ».
- `sources` : les 2 existantes s'ouvrent et sont gardées ; ajout CD190 et CSC190.

### Non vérifié, doutes
- Relais OVP : cité seulement par benzin.fr (page sans auteur) → retiré.
- Codes moteur M102.983 / M102.990 : non trouvés sur une page fiable → retirés.
- Fin de production : CW190 donne 1994 dans sa chronologie, CSC190 et CD190 donnent 1993 (août 1993). Gardé 1993.
- La page CT190 indique une mise à jour d'octobre 2026 ; la valeur 7 500 € est le milieu de la fourchette lue, pas un chiffre affiché tel quel.

---

## mercedes-w124

### Affirmation → source
| Affirmation | Source |
|---|---|
| Production lancée nov. 1984 ; break 1985, coupé 1987, cabriolet 1991/92 ; berline finie 1995, break et coupé 1996, cabriolet 1997 | CW124 (chronologie), HAG124 |
| Restylages 1989 et 1993 (Classe E) | AP124, HAG124, CW124 |
| 500 E : 1990/91, conduite à gauche seulement | HAG124, CW124 |
| Faisceau biodégradable avec les multisoupapes 1992-93 ; 220, 280, 320 | CW124, HAG124, AP124 |
| Faisceau aussi sur V8 M119 (boîtier papillon) | CW129 (même moteur, page R129) |
| Rouille pire après 1993 (peinture à l'eau) ; ailes avant, doublures, passages de roue, points de levage, supports de berceau arrière, bas de portes, bord de coffre, sous le lave-glace, traverse sous carter, planchers sous antigravillon | CW124, HAG124 |
| Break : rouille sous les vitres de custode ; coupé : lunette arrière qui fuit | CW124, AP124, HAG124 |
| Six cylindres 24S : fuite au couvre-chaîne qui abîme l'alternateur ; fuites d'huile des six cylindres | CW124, HAG124 |
| Joint de culasse du six cylindres 24S (M104) | HAG129 (même moteur) ; extrait Practical Classics lu via la recherche |
| Cabriolet : capote à tester, remplacement cher | HAG124, CW124 |
| Diesel : culasses fêlées 250 D, pompe à eau jusqu'au millésime 1990, chaîne des diesels et 200 carbu 1985-88 ; boîtes auto d'avant 1989 | AP124 |
| 4 cylindres : chaîne à remplacer vers 60 000 miles | CW124 |
| Break et coupé (option) : correcteur d'assiette à sphères | HAG124, CW124 |
| Présentoirs de ceinture des deux-portes | HAG124 |
| Médiane E 320 : 8 747 £ depuis 2020 (103 ventes) | https://www.theclassicvaluer.com/cars/Mercedes-Benz/(W124)-E-320 |
| Médiane 500 E : 30 753 £ (71 ventes) | https://www.theclassicvaluer.com/cars/mercedes-benz/%28w124%29-500-e |

### Avant → après
- `nom` : « Mercedes Classe E / 200-300 (W124, C124, A124, S124) » → « Mercedes 200-500 E / Classe E (W124, S124, C124, A124) » (la fiche attrape aussi la 500 E).
- `annees` : [1985, 1997] → [1984, 1997] (production dès novembre 1984 : CW124, HAG124).
- `generations` : « 1985-89, restylage 1989, Classe E 1993-96 » → dates par carrosserie (CW124, HAG124).
- `motifs` : bornes de mot sur `w ?124`, `[cas] ?124` (plus refus de « 124 000 », « 124 ch ») ; `500 ?e\b` refuse Fiat/Abarth ; `e ?500` exige une borne et refuse W/S21x ; les deux motifs « mercedes … » refusent W114/W115/W123, les Classe C et autres (« c 220 d »), W21x, CDI, Kompressor, BlueTEC, CGI, hybrid.
- `versions` : 500e `500 ?e\b|e ?500|e ?60` → `\b500 ?e\b|\be ?500\b|\be ?60 ?amg` (« de 60 000 km » passait en 500 E) ; coupe-cabrio `coup[ée]|cabrio|ce\b|c ?124|a ?124` → `coupe|cabrio|\d ?ce\b|\bce\b|\bc ?124\b|\ba ?124\b` (accent refusé par le validateur, « essence » attrapé par `ce\b`).
- Faisceau : « environ 1993-1995, M104/M119 » → « multisoupapes arrivés en 1992-93 (220, 280, 320 ; aussi le V8) ».
- Rouille (problème et liste) : retirés « coupelles de ressorts arrière » et « bac de batterie » (non confirmés pour la W124) ; ajoutés ailes avant, supports de berceau arrière, sous le lave-glace, traverse, planchers, custodes du break, lunette du coupé.
- M104 : « fuite d'huile au joint de culasse » → fuite au couvre-chaîne sur l'alternateur + joint de culasse à contrôler.
- Cabriolet : « hydraulique de capote (vérins, pompe) qui fuit, chère » → capote à tester, remplacement long et cher (les deux guides ne détaillent pas vérins et pompe).
- Diesel : « OM603 (3.0/3.5) fissures de culasse ; OM602 très robuste » → culasses fêlées signalées sur les 250 D (soit le 5 cylindres), pompe à eau, chaîne (AP124). L'ancienne phrase disait l'inverse de la seule source trouvée.
- Ajoutés : chaîne des 4 cylindres, boîtes auto d'avant 1989.
- `prix_repere` : valeur confirmée ; note complétée (103 ventes).
- `sources` : la source existante (TCV 500 E) s'ouvre et est gardée ; ajout CW124, HAG124, AP124.

### Non vérifié, doutes
- Fissures de culasse OM603 : aucune source ouverte ne les cite → retiré.
- Vérins et pompe de capote A124 : cités seulement par un site de vendeur polonais et par Goodwood (lu en extrait) → formulation prudente.
- Date du 2e restylage : CW124 écrit 1992 dans le texte et 1993 dans la chronologie ; HAG124 et AP124 donnent 1993. Gardé 1993.
- Années du faisceau : HAG124 dit « à partir de 1993 », AP124 « surtout avant 1994 », CW124 « avec les moteurs de 1992 ». Formulation large.

---

## mercedes-sl-r129

### Affirmation → source
| Affirmation | Source |
|---|---|
| 1989-2001 ; 300 SL, 300 SL-24, 500 SL au lancement ; 600 SL 1992 ; noms inversés 1993 ; restylages 1995 et 1998 (V6, V8 M113) | CSC129, CW129, CT129 |
| Capote : 11 ou 12 vérins qui fuient, très cher en concession, vérins refaits | HAG129 |
| Fuites à la traverse de pare-brise ; niveau du réservoir sous la roue de secours ; boîtier de commande | CSC129, CW129, CT129 |
| Faisceau biodégradable jusqu'à 1995, pas les 3.0 ; visible sous le cache moteur | HAG129, CSC129 (1993-95) |
| Faisceau de boîtier papillon M119 : ralenti, ASR | CW129 |
| Six cylindres : joint de culasse, avant ou arrière du bloc | CW129, HAG129, CSC129 |
| V12 : joints de culasse, fuites, bien plus cher | CSC129, HAG129 |
| ADS : option, de série sur V12, accumulateurs, test de 35 mm, réparation chère | CT129, HAG129, CSC129 |
| Boîte 5 électronique : fuite au connecteur, calculateur, vidange 40 000 miles | CW129 |
| M119 : rampes d'huile plastique ; têtes d'allumeur des premières 500 SL | CSC129, CW129 |
| Hard-top : suppression possible de mars 1991 à janvier 1993 ; lourd, à deux | CT129, CSC129 |
| Rouille : passages de roue (arrière surtout), bord de capot, joints de hard-top, coffre (3e feu stop), conduites de frein | CW129 |
| Rouille : points de levage sous habillage, tour d'antenne, bac de batterie | CT129 |
| Médiane SL 500 : 12 982 £ depuis 2020, 1 193 ventes | https://www.theclassicvaluer.com/cars/mercedes-benz/r129-sl-500 |

### Avant → après
- `motifs` : `r ?129` → `\br ?129\b` (« moteur 129 ch » passait) ; `(300|500|600) ?sl` refuse R107, W113, W121, W198, R230, R231, Gullwing/papillon/pagode et les années 1950 à 1988 ; `sl ?(280…600)` refuse R107, R230, R231 et les années 2003 et suivantes.
- `generations` : « 1989-2001 » → détail des appellations et restylages.
- `prix_repere` : null → 12 982 GBP (médiane SL 500 lue sur TCV).
- Capote : texte précisé (nombre de vérins, où regarder).
- Faisceau : « environ 1993-1995 sur M104/M119 » → « jusqu'à 1995, pas les 3.0 » + boîtier papillon M119.
- V12 : « entretien très coûteux, à réserver aux connaisseurs » → joints de culasse et fuites, factures plus lourdes (CSC129, HAG129).
- Hard-top : gravité inchangée (mineur), ajout de la fenêtre de suppression usine.
- Ajoutés : joint de culasse des six cylindres, ADS, boîte 5 rapports, M119.
- `rouille` : retirés « bas de caisse » et « contour de coffre » (non confirmés ; CW129 dit les bas de caisse généralement sains) ; liste refaite d'après CW129 et CT129.
- `a_verifier` : « Présence du hard-top et de son support » → « Présence et état du hard-top » (support non cité par les sources).
- `sources` : vide → 4 guides.
- `versions` : laissé vide (pas de bug ; une clé V12 ou AMG serait un ajout de fonctionnalité).

### Non vérifié, doutes
- Deux pages TCV différentes pour la SL 500 affichent 12 982 £ et 13 187 £ (copies de dates différentes). J'ai retenu la page ouverte deux fois avec la même valeur (12 982 £).
- Année d'arrivée de la boîte 5 électronique : 1994 selon CW129, 1995 selon CSC129 → « milieu des années 90 ».
- Total produit : 213 089 (CSC129) ou plus de 237 000 (CW129) ; non repris.

---

## bmw-e30

### Affirmation → source
| Affirmation | Source |
|---|---|
| Annoncée nov. 1982, restylage fin 1987, berlines jusqu'en avril 1991, cabriolet 1993, Touring 1994 | CWE30, CSCE30 |
| M3 1986 à 1991 (coupé 1990, cabriolet 1991), moteur S14 | CJM3, CWE30 |
| M20 : courroie tous les 4 ans (30 000 miles CSC ; 36 000 CW ; 50 000 à 60 000 ou 5 ans Hagerty), pompe à eau en même temps, interférence | CSCE30, CWE30, HAGE30, CARWOW |
| Copies de M3 sur E30 ordinaires, kits polyester, toutes tôles sauf capot spécifiques, certificat BMW Group Classic | CJM3 |
| Faux M-Tech : faire vérifier le VIN | CARWOW |
| Rouille : bas de caisse, points de levage, bas d'ailes avant, passages arrière (pires en phase 2), jupes, baie de pare-brise, boîte à fusibles, toit ouvrant et pavillon, coupelles avant, poutre arrière, coins du joint de coffre | CWE30 |
| Bac de batterie | HAGE30 (dans le coffre), CARWOW |
| M20 : culasse fissurée sous l'arbre à cames ; surchauffe, visco-coupleur | CWE30, CSCE30 |
| M10 et M40 : arbre à cames ; M40 dès fin 1987 (318i), fin 1988 (316i) ; courroie M40 tous les 3 ans | CWE30, CSCE30 |
| Silentblocs de berceau et bras arrière, paliers de jambes avant | CSCE30, CWE30 |
| Boîte auto usée à 120 000 miles sans vidange ; petit pont qui siffle | CSCE30, CWE30 |
| Électricité : essuie-glace, vitres, verrouillage, check-control | CSCE30 |
| M20B25 = 325i | HAGE30 |
| Médiane 325i : 12 520 £ depuis 2020, 575 ventes | https://www.theclassicvaluer.com/cars/BMW/3-Series-(E30)-325i |

### Avant → après
- `motifs` : `e ?30\b` → `\be ?30\b` ; motif « bmw 316…325 » : refuse E21, E36, E46, E8x/E9x, F2x/F3x, « compact », années avant 1982 et après 1994, et « 320 d » ; accepte désormais 325ix, 325e/es, 324d/td (jamais détectés avant) ; motif 3 `\bm3\b.{0,15}e ?30` (redondant avec le motif 1) → « BMW M3 » avec une année 1986 à 1991 (une M3 de 1988 sans « E30 » partait en E36).
- `generations` : précisé (dates par carrosserie, M3).
- Courroie M20 : même fond, ajout tendeur et pompe à eau ; « culasses qui se fissurent » déplacé dans un problème à part avec le symptôme.
- « Fausses M3 et fausses 325i (répliques à partir de 316/318) » → copies de M3 (CJM3) et kits M-Technic rapportés (CARWOW). Les « fausses 325i » ne sont confirmées nulle part telles quelles.
- Rouille : « bac de batterie dans le coffre (325i) » → « bac de batterie » (la restriction à la 325i n'est pas confirmée) ; « arches avant » retirées (CWE30 : les passages avant rouillent peu, ce sont les bas d'ailes) ; ajouts d'après CWE30.
- M40 : « après 1988 » → 318i dès fin 1987, 316i dès fin 1988 ; ajout du M10.
- Ajoutés : boîte auto et pont, électricité.
- `a_verifier` : « Pas de modification lourde (drift) » → « ni de changement de moteur » ; ajout certificat BMW Classic.
- `prix_repere` : valeur confirmée, note complétée (575 ventes).
- `sources` : TCV gardée ; ajout CWE30, CSCE30, CJM3.

### Non vérifié, doutes
- Intervalle de courroie M20 : les guides divergent sur le kilométrage (30 000 à 60 000 miles) ; seul « 4 ans environ » est écrit dans la fiche.
- Carjager donne la M3 de 1986 à 1991 ; CWE30 donne la fin de la M3 standard en décembre 1990. Écrit « 1986 à 1991 ».

---

## bmw-e36

### Affirmation → source
| Affirmation | Source |
|---|---|
| Lancée 1990 (vente 1991), coupé ensuite, cabriolet 1993, Compact 1994, Touring 1995, Compact jusqu'en 2000 | CWE36 |
| M3 3.0 286 ch 1992, 3.2 Evolution 321 ch 1995-99, SMG sur la 3.2 | PHE36, CWE36, GWE36 |
| Supports d'amortisseurs arrière en tôle mince, plaques de renfort | PHE36, PPE36 |
| Silentblocs de berceau point faible, bras tirés | PPE36, PHE36, GWE36 |
| Rouille aux fixations de train arrière (amortisseurs, bras tirés) | GWE36 |
| Pompe à eau : roulement, turbine plastique dès 1993 qui fond ou se cisaille ; radiateur qui se fend ; surchauffe | PPE36, PHE36, CWE36 |
| VANOS bruyant ; M3 : billes, ralenti, couple ; double VANOS sur Evo | CWE36, PHE36 |
| M52 Nikasil, remplacements sous garantie, chemises acier dès février 1998 | PPE36, CWE36 |
| M3 : jeu aux soupapes à chaque révision, écrou de pompe à huile, segments, SMG | CWE36, PHE36 |
| Rouille : ailes avant, passages de roue, bas de caisse autour des points de levage (obturateurs), panneau arrière, coffre, barre stabilisatrice avant, haut du pare-brise, toit ouvrant, hayon Touring | PPE36, PHE36, CWE36, GWE36 |
| Lève-vitres, poignées, garnitures ; finition des premières voitures | PPE36, PHE36 |
| M40 bruyant, courroie des 4 cylindres | CWE36, PPE36 |
| Médiane 328i : 7 238 £ depuis 2020, 124 ventes | https://www.theclassicvaluer.com/cars/bmw/3-series-e36-328i |

### Avant → après
- `motifs` : `e ?36\b` → refuse « Z3 » et « E36/7 », « E36/8 » (codes de la Z3) et exige une borne de mot ; motif « bmw 318is…m3 » refuse E21, E30, E46, E8x/E9x, F-xx, Z3 et les années avant 1990 ou après 2000.
- `versions` 328i : `328|cabrio` → `\b328|cabrio` (« 132800 km » contenait « 328 »).
- `generations` : « 1990-2000 » → dates par carrosserie et M3.
- `prix_repere` : null → 7 238 GBP (médiane 328i lue sur TCV).
- « Fixations du berceau arrière qui fissurent le plancher (M3, 328i surtout) », critique → « Ancrages du train arrière… », important. Les guides E36 décrivent des supports d'amortisseurs minces, des silentblocs de berceau usés et de la rouille aux fixations ; le plancher fissuré au berceau n'est décrit par aucun guide E36 ouvert (c'est le défaut connu de la génération suivante, à vérifier par le chef de projet s'il veut le remettre).
- Refroidissement : « culasse voilée » → « joint de culasse » (ce que disent les sources).
- VANOS : « (M50TU/M52), S50B32 coûteux » → sans codes moteur non confirmés.
- « Lève-vitres et faisceau de hayon/coffre » → lève-vitres, poignées, garnitures ; faisceau de coffre retiré (non confirmé).
- Ajoutés : Nikasil du M52, points propres à la M3, rouille, M40.
- `rouille` : retiré « bas des portes » (cité seulement par un extrait Fast Car non ouvert en entier) ; liste refaite.
- `a_verifier` : « M3 européenne d'origine (pas une 328i rebadgée) » → version, boîte, historique (la « 328i rebadgée » n'est confirmée nulle part).
- `sources` : vide → 4 guides.

### Non vérifié, doutes
- Fissures du berceau lui-même sur voitures menées dur : cité par Fast Car et ZRG (extraits de recherche seulement), formulation prudente dans la fiche.
- Changement de gravité (critique → important) : c'est un jugement, à valider.

---

## bmw-e34

### Affirmation → source
| Affirmation | Source |
|---|---|
| Présentée fin 1987, vendue ensuite, Touring 1991, jusqu'en 1996 ; 518i à 540i, M5 | CWE34 |
| 530i M60 1992-95, 540i M60 1993-95 ; Nikasil attaqué par le soufre, perte de compression | DM60 ; TCV 540i (produite 1993-96) |
| Usure des cylindres des premiers V8 « plus à craindre aujourd'hui », fuites d'huile des V8 | CWE34 |
| Rouille premier souci (spécialistes, club) ; bas de caisse et toit ouvrant ; ailes avant, passages arrière, bas de portes, coffre/hayon, feux arrière, trappe à carburant, plancher, points de levage | CWE34, PHM5 |
| Refroidissement faible ; radiateur, pompe, thermostat, visco-coupleur ; joint de culasse ; culasses fissurées sur certains six cylindres | CWE34, CSCM5, PHM5 |
| M5 : rebuild très cher, jeu aux soupapes 15 000 miles ou annuel, tendeur de chaîne, moteur d'origine | CSCM5, PHM5, CWE34 |
| M5 3.6 dès 1988, 3.8 en 1992, Touring 1992, fin 1995 | CSCM5 |
| M40 (518i) et M20 : courroie tous les 25 000 miles ou 4 ans | CWE34 |
| EDC : amortisseurs neufs introuvables ; correcteur d'assiette arrière | CWE34, PHM5 |
| Triangles avant (50 mph), essieu arrière, boîtier de direction | CWE34, PHM5 |
| Essuie-glaces, combiné, sièges électriques ; boîte ZF sans souci si passages nets | CWE34, CSCM5 |
| Médiane 535i : 9 187 £ depuis 2020 (39 ventes) | https://www.theclassicvaluer.com/cars/bmw/5-series-(e34)-535i |
| Médiane 540i : 13 509 £ (72 ventes) | https://www.theclassicvaluer.com/cars/bmw/5-series-e34-540i |

### Avant → après
- `motifs` : `e ?34\b` → `\be ?34\b` ; motif « bmw 520…540 i » refuse E12, E28, E39, E60/E61, F10/F11 et les années avant 1988 ou après 1996, ajoute la 518i ; motif 3 `\bm5\b.{0,15}e ?34` (redondant avec le motif 1) → « BMW M5 » avec une année 1989 à 1995.
- `generations` : « 1988-1996 » → détail.
- `prix_repere` : null → 9 187 GBP (médiane 535i lue sur TCV).
- Nikasil : « critique… environ 1992-96… test de compression obligatoire » → « important », problème surtout ancien selon CWE34, compression en cas de doute. Années du moteur mises dans `generations` (DM60).
- Rouille : « important » → « critique » (premier souci selon CWE34) ; retiré « coupelles avant » (cité seulement par un blog de vendeur de pièces) ; liste refaite d'après CWE34.
- « M5 S38 : entretien et pièces très coûteux » → points concrets (CSCM5, PHM5).
- « Refroidissement du M50 et boîtes automatiques fatiguées » → refroidissement de toute la gamme (CWE34) ; « boîtes automatiques fatiguées » retiré : CWE34 dit qu'il n'y a pas grand-chose à craindre si elle passe bien.
- Ajoutés : courroie M40/M20, EDC et correcteur d'assiette, trains roulants, électricité.
- `a_verifier` : « Test de compression des V8 » → en cas de doute ; ajouts.
- `sources` : vide → 4 pages.

### Non vérifié, doutes
- DM60 (drive-my.com) est une reprise d'article de magazine sans auteur clairement affiché ; c'est la seule page ouverte qui nomme le Nikasil et donne les années par modèle. CWE34 confirme l'usure des cylindres sans nommer le Nikasil. À remplacer si une meilleure source est trouvée.
- TCV : la médiane 540i varie selon la copie de la page (13 102 £ dans un extrait plus récent, 13 509 £ sur la page ouverte) ; la médiane 535i aussi (9 272 £ / 9 187 £). Valeurs retenues : celles de la page ouverte directement. D'où « environ 13 500 £ » dans la note.
- Fin de la berline (1995) et début du M50 (1990) : lus seulement dans des extraits de sites non retenus → non écrits.
