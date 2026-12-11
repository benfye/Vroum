# Rapport du lot `nouv-britanniques`

6 fiches nouvelles : `lotus-elise-s1`, `mg-f`, `rover-mini`, `jaguar-xjs`, `jaguar-xk8`, `tvr-chimaera-griffith`.
Validateur : `OK : 6 fiches`. 61 titres de test (dont 23 pièges ou non-régressions).

Toutes les URL citées dans `sources` et `prix_repere.source` ont été ouvertes pendant la tâche (extraits ciblés de la page, pas la page intégrale). Abréviations : C&SC = Classic & Sports Car, CW = Classics World, PH = PistonHeads, TCV = The Classic Valuer.

Les champs `demande`, `provision_eur` et `bonus` sont des hypothèses de travail, pas des données sourcées (les bonus sont calés grossièrement sur les écarts de cote lus dans les guides).

## 1. lotus-elise-s1

| Affirmation | URL |
|---|---|
| Production 1996-2001, 10 619 ex. ; Sport 135 (1998), 111S 143 ch (1999), Sport 160 (2000), Sport 190 | https://www.classicandsportscar.com/features/buyers-guide-lotus-elise-s1 |
| Inserts acier collés dans l'alu, corrosion galvanique, ancrages supérieurs les plus exposés, alu qui part en poudre ou se fend, non soudable | https://www.pistonheads.com/features/ph-buying-guides/lotus-elise-s1--ph-used-buying-guide/50044 |
| Coque/châssis complet neuf plus disponible | C&SC (même URL que ligne 1) |
| Ondulations du plancher, dessous abîmé, ancrages endommagés = passer son chemin | https://www.pistonheads.com/news/ph-feed-lotus/lotus-elise-s1-1996-2000--ph-pocket-buying-guide/34483 et C&SC |
| Joint de culasse K, mayonnaise, joint multicouche acier, voitures à faible kilométrage restées d'origine | PH 50044 et PH 34483 |
| Radiateur avant fragile, radiateur alu conseillé | C&SC |
| Berceau arrière acier galvanisé qui rouille, 500 £ hors pose, transfert du moteur ; haubans d'arceau | PH 34483 ; PH 50044 |
| Courroie 54 000 miles, 36 000 sur Sport 160 ; entretien 9 000 miles / 12 mois | PH 34483 |
| Biellettes de pince, rotules, amortisseurs ; jeu de crémaillère ; tringlerie / synchros | PH 34483 ; C&SC |
| Disques MMC chers, capote qui fuit, instruments Stack, osmose autour des portes, pédalier, plancher sous tapis, anneau de remorquage | PH 34483 ; PH 50044 |
| Médiane 20 636 £ depuis 2020, 126 ventes ; ventes UK 2026 de 13 500 à 16 800 £ | https://www.theclassicvaluer.com/cars/lotus/elise-s1 |

Non vérifié / doutes :
- Intervalle de courroie : PH 2015 dit 54 000 miles, PH 2025 dit 50 000 miles ou 5 ans. J'ai gardé le chiffre de 2015 en citant la source.
- La 340R et l'Exige S1 ne sont pas couvertes (pas de motif). Octane signale aussi la rouille des triangles acier et deux rappels (biellettes 1996-98, crémaillère 2001) : vu seulement en extrait de recherche, donc non repris.
- Les motifs exigent « S1 / série 1 / Mk1 » ou une année 1996-2000 à côté de « Lotus Elise ». « 111S » et « Sport 135 » seuls ne suffisent pas (je crois que ces appellations ont existé en S2, non vérifié). Une annonce « Lotus Elise 1.8 » sans année ni « S1 » n'est pas reconnue. L'année 2001 est exclue (chevauchement S1/S2).

## 2. mg-f

| Affirmation | URL |
|---|---|
| Chronologie F 1995-2002, restylage 1999, Trophy 160 et 1.6i en 2001, CVT, TF 115/120/135/160 en 2002, arrêt 2005, reprise NAC 2008, fin 2011 | https://www.classicandsportscar.com/features/buyers-guide-mgf ; https://classicsworld.co.uk/guides/mgf-buyers-guide |
| Joint de culasse ; trappe et clé de 10 ; réparation = surfaçage, joint renforcé, vis et pions | CW MGF ; C&SC |
| Berceaux d'origine Metro qui retiennent l'eau, fixations, devant les roues arrière, bas de caisse aux fixations | https://www.classicsworld.co.uk/guides/mg-tf-buyers-guide-2 ; https://www.mgccmgfregister.org/buyers-guide ; C&SC |
| Hydragas : perte d'azote, environ 35 cm centre de roue/arche, liquide vert, sphères plus fabriquées depuis 2000, regonflage | CW MGF ; MGCC MGF Register |
| Tuyaux sous caisse et radiateur, niveau bas = fuir | MGCC Register ; CW TF ; C&SC |
| Courroie 60 000 miles ou 5 ans ; courroies exposées derrière la roue arrière droite | C&SC ; MGCC Register |
| CVT : huile inadaptée, mal entretenues | CW TF |
| Fuites : joints de portes, boîtier de chauffage avant 2003, feux arrière | CW TF ; MGCC Register |
| Bobines avant restylage, fusible 40 A / boîtier de direction, essuie-glaces, lunette plastique | CW MGF ; MGCC Register |
| Zones de rouille (ailes avant, bas de caisse, coffre, prises d'air, triangles creux) | CW MGF ; MGCC Register |
| Médiane 1 700 £ depuis 2020, 191 ventes | https://www.theclassicvaluer.com/cars/mg/f |

Non vérifié / doutes :
- « Pièces rares » pour la boîte CVT (Auto Express) : vu en extrait de recherche seulement, non repris dans la fiche.
- Bruit des mécanismes VVC : cité par Parkers et Goodwood (extraits de recherche seulement), donc non repris dans la fiche.
- CW donne deux chronologies TF contradictoires dans la même page (texte : 135 et 160 dès 2002 ; frise : 2004 et 2005). J'ai suivi C&SC et le texte (2002).
- COLLISION existante : « MG TF LE500 » est capté par `mercedes-w124` (motif `e ?500`, version 500e). Je ne peux pas le corriger depuis ce lot. La version `le500` n'est donc atteinte que par « 85th ». Correction à faire dans la base : `\be ?500\b` ou exiger « mercedes ».
- Le motif TF exclut les MG TF de 1953-55 par les mots 195x, 1250, 1500, midget. Une annonce de TF ancienne sans aucun de ces mots serait captée.
- Bonus Trophy et LE500 (1,5) : forte incertitude, la médiane de 1 700 £ est très basse et tirée par des épaves.

## 3. rover-mini

| Affirmation | URL |
|---|---|
| Mk6 1990, Cooper de retour en 1990, 1275 partout, SPi sur Cooper 1991, Mk7 1996 MPi 63 ch, airbag, 13 pouces, fin octobre 2000 | https://www.classicandsportscar.com/features/buyers-guide-rover-mini ; https://classicsworld.co.uk/guides/rover-mini-buyers-guide |
| Mini de l'ère BMW plus sujettes à la rouille ; au moins 5 000 £ de réparation pro ; panneaux disponibles | CW |
| Berceau arrière et fixations = refus au contrôle ; liste des zones de rouille | CW |
| Boîte dans le carter, vidanges, fumée bleue, mayonnaise, chaîne bruyante, cognement bas moteur | CW ; C&SC |
| Sifflement normal, synchro de 2e, boîte auto AP et retours du Japon | CW |
| Clones, numéro moteur 12A, VIN retouché | C&SC ; CW |
| Ventilateur électrique Mk7, voyants moteur et airbag, antidémarrage | CW |
| Cardans, fuites, silentblocs de stabilisation, trompettes arrière, rotules | CW ; C&SC |
| Garnitures de séries spéciales difficiles à trouver ; noms des séries spéciales utilisés dans les motifs | CW ; C&SC |
| Cooper S / S Works John Cooper, cabriolet, Sports Pack 1997 | C&SC |
| Médiane 9 599 £ depuis 2020, 352 ventes | https://www.theclassicvaluer.com/cars/rover/mini-cooper |

Non vérifié / doutes :
- Autocar (revue Rover Mini 1991-2000) n'a pas pu être ouvert (erreur 402) : non cité. Deux sources seulement.
- CW parle d'injection « twin-point » pour la Mk7, C&SC de multipoint. J'ai écrit multipoint (MPi).
- CHOIX DE MOTIFS : « austin » et « classic » seuls ne déclenchent PAS la fiche, parce qu'elle ne couvre que 1990-2000 et qu'une Austin Mini de 1979 ou une Cooper des années 60 serait mal notée. Déclencheurs : « rover » collé à « mini » (hors Land/Range Rover), SPi/MPi, « 1.3i », « Mini Cooper » + année 199x, année 199x juste avant « Mini », quelques séries spéciales. Conséquence : une annonce « Mini Cooper » de 2000 sans « Rover » ni « MPi » n'est pas reconnue, et une vraie Mini 1990-2000 titrée seulement « Austin Mini » non plus. La MINI BMW (R50/R53, One, Countryman) n'est captée par aucun titre testé.
- Pas de version « cooper » : le prix repère est déjà celui des Cooper. Les non-Cooper seront donc surévaluées.
- Les motifs utilisent des lookbehind (`(?<!land )`), valides en Python ; à vérifier si un autre moteur de regex lit ce fichier.

## 4. jaguar-xjs

| Affirmation | URL |
|---|---|
| Chronologie 1975-1996, HE 1981, AJ6 3.6 et XJ-SC 1983, XJR-S 1988, restylage 1991, 6.0 en 1992, AJ16 1994, Celebration 1995 | https://classicsworld.co.uk/guides/jaguar-xjs-buyers-guide |
| Cabriolet intégral 1988, freins arrière déportés après 1991, galvanisation partielle | https://www.autocar.co.uk/car-news/used-cars/used-car-buying-guide-jaguar-xjs |
| Rouille : points de levage, planchers et renfort de ceinture, bas d'ailes, bas de caisse, portes, baie de pare-brise, pavillon après 1993 | CW |
| Rouille : arcs-boutants, lunette, berceaux et traverses | Autocar |
| V12 : liquide tous les 2 ans, radiateur qui s'encrasse, liquide brun ; aiguille au-delà du milieu | CW ; https://www.magnetomagazine.com/articles/living-with-a-big-cat-1975-1996-jaguar-xjs-buying-guide-from-magneto-magazine |
| Chaînes de distribution V12 et six cylindres ; chaîne + tendeur AJ6/AJ16 | CW ; Magneto |
| AJ6 : joint de culasse vers 50 000 miles, 40-50 psi à chaud | CW |
| Ratés V12, accès aux bougies, test du billet, fuites de couvre-culasses, joints de collecteurs | Magneto ; Autocar |
| Pont, huile sur les freins accolés au pont avant 1991, étriers et frein à main grippés | Autocar ; Magneto |
| Boîtes : passages, kickdown, supports, Getrag manuelle | CW ; Magneto |
| Habitacle : placages, ciel de toit, climatisation, lève-vitres, eau et boîtiers | Autocar ; Magneto |

Non vérifié / doutes :
- `prix_repere` laissé à null : TCV n'affiche qu'une catégorie « XJS Unspecified » (médiane 7 741 £, 237 ventes, https://www.theclassicvaluer.com/cars/jaguar/xjs-unspecified), sans distinction coupé / cabriolet / V12. Trop peu représentatif à mon avis.
- Date de galvanisation : 1991 selon CW et Magneto ; Autocar précise que seules les grandes pièces l'étaient ; Auto Express (extrait de recherche) dit 1994. J'ai écrit « en partie galvanisée » en 1991.
- La frise de CW indique un V12 « 4.3 litres » en 1975 : coquille, le texte et les autres sources disent 5.3.
- Allumage Marelli des V12 tardifs et risque d'incendie : vu seulement sur une page sans auteur identifiable (benzin.fr), non repris.
- COLLISION existante : un titre du type « XJ-S HE 30 000 km » est capté par `bmw-e30` (motif `e ?30\b`). Même problème pour tout titre contenant « e 30 000 km » (« Lotus Elise 30 000 km »). À corriger dans la base, pas dans ce lot.

## 5. jaguar-xk8

| Affirmation | URL |
|---|---|
| X100 1996-2005, 4.0 294 ch ZF 5, XKR 1998 370 ch boîte Mercedes, 4.2 et ZF 6 en 2002 | https://classicsworld.co.uk/guides/jaguar-xk8-x100-buyers-guide ; https://www.classicandsportscar.com/features/buyers-guide-jaguar-xk8xkr |
| Nikasil jusqu'au VIN 042775, chemises acier en octobre 1999, test de compression | C&SC |
| Symptômes Nikasil, plaque « Genuine Jaguar Exchange Product » | https://www.pistonheads.com/features/ph-buying-guides/ph-buying-guide-jaguar-xk8-xkr-x100/27196 |
| Tendeurs plastique, casse moteur, cliquetis à froid, tendeurs métal, environ 1 200 £ | PH ; CW ; C&SC |
| Circuit à faible volume, turbine plastique de pompe à eau, thermostat, surchauffe | C&SC ; PH |
| Boîtes « à vie » à vidanger vers 50-60 000 miles ; tambour d'embrayage ZF 5 ; boîte Mercedes qui se bloque | C&SC ; CW ; PH |
| Rouille : planchers avant, longerons derrière les tourelles, bas de caisse, arches, bas d'aile arrière, supports de pare-chocs | CW |
| Silentblocs, roulements, CATS, freins avant 1999, module ABS | CW ; C&SC |
| Liquide de capote tous les 5-6 ans, ciel de toit du coupé | CW ; C&SC |
| Médiane 8 152 £ (cabriolet), 692 ventes | https://www.theclassicvaluer.com/cars/jaguar/xk8-convertible |

Non vérifié / doutes :
- Date des tendeurs métalliques : C&SC dit amélioration en 2002 et métal en 2005 ; PH dit métal sur les 4.2 tardives ; Hemmings (extrait de recherche) dit dès le millésime 2002. La fiche demande une preuve de remplacement sans donner d'année.
- Fin du Nikasil : octobre 1999 (C&SC) contre 2000 (CW). J'ai écrit « fin 1999 ».
- Boîte ZF 6 rapports : PH la dit sans souci, CW signale du patinage à fort kilométrage. Non repris dans la fiche.
- Le prix repère est celui du cabriolet (majorité de la production). D'où un bonus négatif pour le coupé (-0,2), hypothèse tirée de l'écart d'environ 2 000 £ donné par CW.
- Motifs XKR : « XKR » seul n'est pas reconnu, parce que la XKR X150 (2006+) porte le même nom. Il faut une année 1998-2005, « 4.0 », « X100 », « Silverstone » ou « XKR 100 ». Une XKR 4.2 sans année n'est pas reconnue.

## 6. tvr-chimaera-griffith

| Affirmation | URL |
|---|---|
| Chimaera 1992-2003 : 4.0, 4.3, 4.0 HC et 500 en 1994, 450 en 1996, LT77 puis T5 en 1994, direction assistée dès 1995 | https://www.hagerty.co.uk/articles/buying-guides/buying-guide-tvr-chimaera-1992-2003 |
| Griffith 1991-2002 : 4.0 240 ch, 4.3 280 ch, 500 340 ch en 1993, série SE | https://www.pistonheads.com/news/ph-buying-guides/tvr-griffith-ph-used-buying-guide/37141 ; https://classicsworld.co.uk/guides/tvr-griffith-buyers-guide |
| Châssis acier doux poudré, eau sous le revêtement, outriggers, 1 000 £ par côté | CW ; PH Griffith |
| Épine centrale, ancrages de suspension, inspection par un spécialiste ; tubes inférieurs | Hagerty ; https://www.pistonheads.com/news/ph-buying-guide-contents/tvr-chimaera-buying-giude-at-a-glance/35563 |
| Arbre à cames vers 50 000 miles, environ 1 000 £ ; claquement confondu avec le collecteur | PH Griffith ; PH Chimaera |
| Ventilateur vers 90 °C, radiateurs bouchés, surpression, chemises à collerette environ 1 000 £ | PH Griffith ; CW ; Hagerty |
| Pression d'huile 10-15 / 30 psi, fumée, claquement de pistons du 5.0 | CW ; PH Griffith ; Hagerty |
| Accidents, fissures du polyester, teintes difficiles | PH Chimaera ; CW |
| Masses, compteurs, faisceau Lucas côté passager, démarreur, moquettes humides | CW ; PH Griffith ; Hagerty |
| Triangles, rotules, pont, crémaillère, fuites d'huile, reconnaissance T5 / LT77 | PH Chimaera ; PH Griffith ; Hagerty |
| Médianes 11 225 £ (Chimaera, 153 ventes) et 17 545 £ (Griffith, 60 ventes) | https://www.theclassicvaluer.com/cars/tvr/chimaera |

Non vérifié / doutes :
- Corrosion du châssis près des collecteurs (guide Magneto sur la Griffith) : vu en extrait de recherche seulement, non repris dans la fiche.
- Ancrages de ceinture fixés sur les outriggers et coût de 2 000 £ sans dépose de caisse (Autocar) : extrait de recherche seulement, non repris.
- Boîte LT77 : PH Chimaera et Hagerty la disent moins solide que la T5, CW la dit robuste. J'ai écrit « réputée plus solide » pour la T5.
- Fin de Griffith : 2001 (CW, Auto Express), 2002 (PH, Autocar), dernière SE immatriculée en 2003 (CW). J'ai écrit 1991-2002.
- « Griffith » seul n'est pas un motif (il faut « TVR » ou « 500 »), pour ne pas capter d'autres usages du mot. Les Griffith 200/400 des années 60 avec « TVR » dans le titre seraient captées.

## Collisions testées
- Non-régression : `mazda-mx5-na`, `alfa-916`, `honda-nsx` répondent comme avant sur les titres testés ; les 8 titres de non-régression du validateur passent.
- Pièges qui renvoient bien null : MINI BMW (R53, One D, Countryman, Cooper 1.6 2002), « mini prix », « mini-jupe », Land Rover + mini, Austin Mini 1979, MGB, MG B, MG TF 1500 de 1954, MG ZR 160, Elise S2 et S3, XJ6, XJ Sovereign, XKR 5.0 2010, XK X150, XK150, Cerbera, Tuscan.
- Faiblesses de la base existante rencontrées (hors de mon lot) : `e ?500` (W124) capte « LE500 » ; `e ?30\b` (E30) capte « ...e 30 000 km » ; `\b944\b` capte un kilométrage « 944 km ».
