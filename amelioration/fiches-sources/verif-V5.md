# Rapport verif-V5

Fiches vérifiées : vw-golf-gti, vw-corrado, audi-80-sport, alfa-916, volvo-850-t5, porsche-944-968.
Validateur : `OK : 6 fiches` (52 titres de test, dont 23 pièges).
Aucune des 6 fiches n'avait de source : toutes les sources sont nouvelles. `demande`, `provision_eur` et `bonus` n'ont pas été modifiés. `id` inchangés.

Abréviations des sources
- HAG-G2 : https://www.hagerty.co.uk/articles/buyers-guide-vw-golf-gti
- CSC-G2 : https://www.classicandsportscar.com/features/buyers-guide-volkswagen-golf-gti-mk2
- CW-G3 : https://classicsworld.co.uk/guides/golf-mk3-buyers-guide
- PH-VR6 : https://www.pistonheads.com/news/ph-buying-guides/shed-buying-guide-vw-golf-vr6/40034
- MECA : https://www.mecatechnic.com/fr-FR/b-volkswagen/m-golf-2/motorisations (tableau des codes moteur, lu, non mis dans `sources`)
- HAG-C : https://www.hagerty.co.uk/articles/buying-guides/buying-guide-volkswagen-corrado
- CSC-C : https://www.classicandsportscar.com/features/buyers-guide-volkswagen-corrado
- CW-C : https://classicsworld.co.uk/guides/buying-guide-vw-corrado
- AZ-B3 : https://www.autozeitung.de/audi-coupe-b3-kaufberatung-classic-cars-301128.html
- AZ-S2 : https://www.autozeitung.de/kaufberatung-audi-coupe-s2-56473.html
- CSC-RS2 : https://www.classicandsportscar.com/features/buyers-guide-audi-rs2-avant
- OCT-RS2 : https://www.octane-magazine.com/articles/buying-guides/audi-rs2-avant-buying-guide-history-and-model-review
- CW-916 : https://classicsworld.co.uk/guides/alfa-romeo-gtv-should-you-buy-one
- CSC-916 : https://www.classicandsportscar.com/features/buyers-guide-alfa-romeo-spider-916
- AC-916 : https://www.autocar.co.uk/car-news/used-cars-used-car-buying-guides/used-car-buying-guide-alfa-romeo-gtv
- PH-850 : https://www.pistonheads.com/news/ph-buying-guides/volvo-850-t5-and-r-ph-used-buyers-guide/37251
- AZ-850 : https://www.autozeitung.de/volvo-850-r-sportkombi-kaufberatung-bilder-technische-daten-89900.html
- CCR-850 : https://www.classiccarreviews.co.uk/review/volvo/850/t5r-1994-1996
- VOLVO : https://www.volvocars.com/intl/media/models/850/1991
- PCGB-944 : https://www.porscheclubgb.com/regions-registers/registers/classic/944/porsche-944-buyers-guide
- PCGB-968 : https://www.porscheclubgb.com/regions-registers/registers/classic/968/porsche-968-buyers-guide
- CSC-944 : https://www.classicandsportscar.com/features/buyers-guide-porsche-944
- CT-968 : https://www.classic-trader.com/en/magazine/porsche-968-buying-guide
- TCV : pages https://www.theclassicvaluer.com/cars/... (médianes d'enchères, lues le 10/12/2026)

---

## 1. vw-golf-gti

### Affirmation → source
| Affirmation | Source |
|---|---|
| Golf 2 GTI en vente dès 1984, fin de production février 1992 | HAG-G2, CSC-G2 |
| 16 soupapes en 1986 ; Rallye G60 1989 ; GTI G60 1990 | CSC-G2 (chronologie), HAG-G2 |
| Golf 3 présentée en 1991, GTI 16 soupapes en 1993, fin en 1997 | CW-G3 |
| Golf 2 : rouille bas de caisse, bas de portes, jupes, baie de pare-brise, tablier, trappe à carburant, passages de roues sous garnitures, points de levage, bac à batterie, berceau avant, toit ouvrant | HAG-G2, CSC-G2 |
| Golf 3 : hayon, cadre de pare-brise, bas d'ailes avant, élargisseurs plastique, bac à batterie, tourelles, planchers | CW-G3, PH-VR6 |
| VR6 : tendeurs et patins de chaîne vers 100 000 miles, bruit côté boîte | PH-VR6, CW-G3 |
| VR6 : bobine, fuites d'huile, pompe à eau, température | CW-G3, PH-VR6 |
| Autos modifiées, moteurs 1.8T et VR6 greffés ; comparer papiers, châssis, moteur | HAG-G2, CSC-G2 |
| Synchro de 2e, 5e qui saute, tringlerie | HAG-G2, CSC-G2 |
| K-Jetronic (doseur, volet), Digifant (sondes, durites) ; vanne de ralenti Golf 3 16v | CSC-G2, CW-G3 |
| ABS Golf 3, étriers arrière, fermeture centralisée, ciel de toit | PH-VR6, CW-G3, CSC-G2, HAG-G2 |
| Codes moteur 16 soupapes KR (139 ch) et PL (129 ch) | MECA ; puissances 139/129 confirmées par HAG-G2 |
| Courroie de distribution à suivre | CSC-G2 |
| Prix repère 8 200 £ | TCV volkswagen/golf-mk-2-gti |

### Avant → après
- `nom` : « Volkswagen Golf GTI Mk2 / Mk3 VR6 » → « Volkswagen Golf GTI / G60 / VR6 (Mk2, Mk3) ». Les motifs attrapent aussi G60, Rallye et GTI Mk3.
- `annees` : [1984, 1998] → [1984, 1997] (CW-G3 : fin de la Golf 3 en 1997).
- `generations` : « Golf 2 (1984-91), Golf 3 (1991-97) » → détail par version ; fin Golf 2 GTI corrigée à 1992 (HAG-G2, CSC-G2).
- `motifs` : ajout de deux exclusions (bug de détection). Avant, « Golf 7 GTI DSG », « Golf IV GTI TDI », « Golf GTI Mk5 TFSI » et « Golf 1 GTI » recevaient la fiche Mk2/Mk3 ; comme l'année n'est lue que jusqu'à 2006, une Golf 7 n'avait même pas l'alerte hors période. Exclus maintenant : génération explicite 1, 4, 5, 6, 7, 8 (chiffres ou romains, après golf/mk/mark/serie) et les mots tdi, tsi, tfsi, fsi, dsg. « Golf 1.8 GTI » et « Golf 16v » restent reconnus.
- `versions` : inchangées.
- Problème « rouille Mk2 » : complété (HAG-G2, CSC-G2). Ajout d'un problème rouille Golf 3 (CW-G3).
- Problème « VR6 : guides et chaînes, refroidissement » → deux problèmes précisés (PH-VR6, CW-G3).
- Problème « Beaucoup de répliques GTI et de moteurs remplacés » → « autos modifiées, moteurs remplacés ». Les « répliques GTI » ne sont confirmées par aucun guide lu : retiré.
- Problème « Injection K-Jetronic / Digifant capricieuse » → précisé (CSC-G2).
- Ajouts : boîte (synchro de 2e), ABS/étriers/électricité.
- `a_verifier` : « Code moteur (PL, KR, 9A pour la 16v) » → KR ou PL seulement. Le code 9A (2.0 16v) ne figure pas dans la liste Golf 2 européenne (MECA) : retiré.
- `prix_repere` : null → 8 200 £ (TCV). `sources` : [] → 4 URL.

### Non vérifié, doutes
- Code moteur de la Golf 3 GTI 16 soupapes et de la VR6 : non cherchés, non écrits.
- Années exactes de fin des G60 et Rallye : écrites « dès 1989 / dès 1990 » seulement.
- La Golf 1 GTI explicite (« Golf 1 GTI », « Mk1 ») n'est plus reconnue par aucune fiche. Une fiche Golf 1 GTI serait utile. Sans mention de génération, une Golf 1 ou 4 GTI reste attrapée, avec l'alerte hors période si l'année est dans le titre.
- TCV donne aussi une médiane Golf Mk2 GTI 16v de 13 650 £ (18 ventes), vue dans un résultat de recherche seulement : le bonus 16v de 0,3 paraît bas (ratio 1,66). Non modifié.

---

## 2. vw-corrado

### Affirmation → source
| Affirmation | Source |
|---|---|
| Lancement 1988 (1.8 16v et G60), restylage et 2.0 16v en 1992, VR6 2.9 en 1992, 2.0 8v en 1994, fin 1995 | CSC-C (chronologie), CW-C, HAG-C |
| G-Lader : joints, huile dans la durite d'intercooler, pression faible, fumée ; facture de révision | HAG-C, CSC-C, CW-C |
| VR6 : chaîne, patins, tendeur vers 80 000 à 100 000 miles | CW-C, CSC-C, HAG-C |
| VR6 : fuites d'huile, refroidissement, joint de culasse | CW-C |
| Radiateur de chauffage, dépose de la planche de bord | CSC-C, CW-C |
| 16 soupapes : guides de soupapes, ralenti, courroie | HAG-C, CW-C, CSC-C |
| Pièces de carrosserie et optiques difficiles à trouver | CW-C |
| Aileron (sort vers 62 mph), toit ouvrant | HAG-C, CSC-C, CW-C |
| ABS, étriers arrière, poignées | CW-C, HAG-C |
| Caisse galvanisée ; zones de rouille listées | HAG-C, CW-C |
| Code moteur ABV du VR6 2.9 (moteurs 2.8 de Golf parfois greffés) | CSC-C |
| Prix repère 4 252 £, VR6 8 400 £ | TCV volkswagen/corrado et volkswagen/corrado-vr6 |

### Avant → après
- `generations` : « 1988-95 » → détail des moteurs par période (CSC-C).
- Problème G60 : « à refaire régulièrement (environ 80 000 à 100 000 km) » → symptômes et facture, sans intervalle. Aucun guide reconnu ne donne ce kilométrage (seul un site sans auteur parle de 80 000 km) : retiré.
- Problème VR6 chaîne : kilométrage ajouté (CW-C).
- « Becquet arrière motorisé, électricité » → aileron et toit ouvrant ; « électricité » précisée en ABS.
- Ajouts : refroidissement VR6, radiateur de chauffage, 16 soupapes, pièces rares.
- `rouille` : « ailes avant, bas de caisse, passages de roues » → liste complète (HAG-C, CW-C).
- `a_verifier` : 2 → 5 points.
- `prix_repere` : null → 4 252 £. `sources` : [] → 3 URL.
- `motifs`, `versions`, `annees`, `nom` : inchangés. `corrado` ne vole rien.

### Non vérifié, doutes
- Code châssis 53i : vu seulement dans le titre d'une page sans auteur, non écrit.
- Prix repère fondé sur 9 ventes seulement. Avec le bonus 0,2, une VR6 ressort à environ 5 100 £ alors que sa médiane est 8 400 £ : le bonus vr6-g60 paraît nettement trop bas. Non modifié.

---

## 3. audi-80-sport

### Affirmation → source
| Affirmation | Source |
|---|---|
| Coupé B3 produit de 1988 à 1996 ; S2 1990-95 | AZ-B3 (tableau technique) |
| S2 220 ch, puis 230 ch et boîte 6 à l'été 1992 | AZ-S2 |
| RS2 : mars 1994 à juillet 1995, 2 891 exemplaires, montée chez Porsche sur caisse d'Audi 80 | CSC-RS2 |
| Courroie de distribution négligée = gros frais | AZ-S2, AZ-B3 |
| Pièces S2 et RS2 rares et chères, intérieur S2 plus fourni | AZ-B3, AZ-S2, CSC-RS2, OCT-RS2 |
| Berceau arrière quattro qui rouille ; berceau et triangles avant non galvanisés | AZ-S2, AZ-B3 |
| Synchros, 2e au rétrogradage, tringlerie | CSC-RS2, OCT-RS2 |
| RS2 : soupape de décharge, débitmètre, pompe à essence ; S2 : pompes à essence | CSC-RS2, AZ-S2 |
| S2 : triangles, biellettes, coupelles | AZ-S2 |
| Radiateur de chauffage, lève-vitres, afficheur de climatisation | AZ-B3, AZ-S2 |
| Ciel de toit, joints de portes, vérins de hayon ; étriers RS2 | AZ-S2, CSC-RS2 |
| Caisse entièrement galvanisée, rouille après choc | AZ-B3, CSC-RS2 |
| RS2 : plaque ARGE, S2 maquillées | OCT-RS2 |

### Avant → après
- `nom` : « Audi 80 Coupé / S2 / RS2 » → « Audi Coupé (B3) / S2 / RS2 ». Les motifs n'attrapent pas les berlines 80 ordinaires.
- `generations` : « B3/B4 (1988-96) » → détail Coupé, S2, RS2.
- `motifs` (bugs de détection) :
  - `coup[ée]` → `coupe` : le titre est déjà sans accents et le validateur refuse un motif accentué.
  - 1er motif : ajout de `(?![.,]\d)`. Avant, « Audi TT RS 2.5 TFSI » était reconnue comme RS2 (bonus 3,0).
  - 2e motif : exclusion de tt, tts, a1-a8, s3-s8, rs3-rs7, r8, q2-q8 et de « audi quattro ». Avant, « Audi TT Coupé 1.8 T quattro » (fiche TT 8N d'un autre lot), « Audi A5 Coupé quattro » et l'Ur-quattro (« Audi Quattro Coupe 20v ») étaient volés.
- `versions` rs2 : `rs ?2` → `\brs ?2\b(?![.,]\d)`. Avant, « Audi 80 S2 Avant 5 doors 2.2 » passait en RS2 (« doors 2 »).
- Problème « pièces moteur et turbo spécifiques très chères » → pièces propres S2/RS2 (habillage, freins, carrosserie), selon les sources.
- Problème « Carrosserie galvanisée : rouille rare » → déplacé dans `rouille`, complété par les berceaux.
- Ajouts : courroie, berceau arrière, boîte, périphériques RS2/S2, trains S2, chauffage, finitions.
- `a_verifier` : « certificat d'origine » → plaque ARGE (OCT-RS2). Le certificat n'est cité par aucune source lue.
- `recherche` : « audi (s2,rs2,80 coupe) » → « audi (s2,rs2,coupe) » : les annonces disent « Audi Coupé », pas « 80 coupé ». Les TT et A5 remontés par eBay sont rejetés par les motifs.
- `sources` : [] → 4 URL. `prix_repere` : laissé null (voir doutes).

### Non vérifié, doutes
- Codes Typ 89/8B et codes moteur 3B/ABY : vus seulement sur des pages sans auteur, non écrits. « Base 80 B4 » de la RS2 : non confirmé par une page ouverte, écrit « base 80 Avant ».
- Années des S2 Avant et berline : non confirmées, non écrites.
- Prix lus sur TCV : S2 médiane 20 904 £ (18 ventes), RS2 médiane 47 436 £ (54 ventes). Non utilisés : la fiche n'a pas de version S2, donc une valeur S2 surévaluerait tous les Coupés 2.3/2.8, et le bonus RS2 de 3,0 donnerait 83 000 £. Proposition : créer une version `s2` et prendre un Coupé comme base ; le ratio RS2/S2 lu est 2,3.
- Le 2e motif attrape encore le Coupé quattro B2 (1984-88) si le titre ne dit pas « Audi quattro » : alerte hors période seulement.

---

## 4. alfa-916

### Affirmation → source
| Affirmation | Source |
|---|---|
| Présentation 1994, ventes mars 1995, phase 2 mai 1998, phase 3 2003, fin 2004 (ventes en 2005) | CSC-916 (chronologie), CW-916 |
| Moteurs : 2.0 TS, V6 turbo, 3.0 12v/24v, 2.0 JTS, 3.2 | CSC-916, CW-916 |
| Courroie TS 36 000 miles ou 3 ans, intervalle d'origine 72 000 miles ; V6 60 000 miles ou 6 ans | CW-916, CSC-916, AC-916 |
| TS : consomme de l'huile, niveau bas fatal ; variateur bruyant | CSC-916, AC-916, CW-916 |
| V6 : durites de radiateur d'huile | AC-916, CSC-916, CW-916 |
| Silentblocs avant (usure intérieure des pneus), train arrière, berceau | CW-916, CSC-916 |
| Caisse galvanisée ; rouille arches arrière et bas de caisse sous jupes | CW-916, AC-916, CSC-916 |
| Débitmètre, ralenti, potentiomètre, radiateur, échappement | AC-916, CSC-916, CW-916 |
| Spider : capote, pièces rares, planchers humides | CSC-916 |
| Étriers arrière, câbles, lève-vitres, airbag phase 1, console collante | CW-916, CSC-916, AC-916 |
| Toit ouvrant qui rouille (GTV) ; clé rouge | AC-916 |
| Prix repère 4 600 £ ; production 1995-2005 | TCV alfa-romeo/(916)-gtv |

### Avant → après
- `generations` : « Phase 1 (1995-98), phase 2 (1998-2003), phase 3 » → dates de la phase 3 et moteurs ajoutés.
- `motifs` (bugs de détection, demandés dans la consigne) :
  - `alfa.{0,15}(gtv|spider)` : ajout d'une exclusion pour gtv6, alfetta, duetto, coda tronca, osso di seppia, fastback, kamm, aerodinamica, bertone, giulia, giulietta, junior, veloce, brera, 105/115/116/939, série 1 à 4, S1 à S4, jtd/jtdm, 2.2, 2.4, 1300/1600/1750. Avant, Spider Duetto séries 1 à 4, GTV6, Alfetta GTV et Brera Spider recevaient la fiche 916.
  - `\b916\b` seul → `alfa.{0,30}\b916\b` et `916` à moins de 30 caractères de gtv/spider. Avant, « Ducati 916 » était reconnue.
- Problème courroie V6 : intervalles ajoutés, étendu au 2.0 (CW-916, CSC-916).
- Problème Twin Spark : consommation d'huile ajoutée.
- Problème silentblocs : train arrière et berceau ajoutés.
- « Électricité et capote du Spider » → deux problèmes précisés.
- Ajouts : durites d'huile V6, rouille, débitmètre.
- `rouille` : « faible (galvanisée) » → arches arrière, bas de caisse sous jupes, point de levage arrière, plancher Spider, toit ouvrant. Les guides disent que la rouille existe malgré la galvanisation.
- `a_verifier` : 2 → 5 points.
- `recherche` : « alfa (gtv,spider) 916 » → « alfa romeo (gtv,spider) ». Le mot 916 est rarement dans les titres et vidait la recherche.
- `prix_repere` : null → 4 600 £. `sources` : [] → 3 URL.
- `annees`, `nom`, `versions` : inchangés.

### Non vérifié, doutes
- « Point de levage arrière » vient du guide du spécialiste Alfa Workshop (https://www.alfaworkshop.co.uk/alfa_romeo_spider.shtml), lu dans un résultat de recherche, non mis dans `sources`.
- Intervalle de courroie V6 : 5 ans selon Auto Express, 6 ans selon CSC-916, 3 ans selon AC-916. Écrit « 5 à 6 ans ».
- Une Alfa Spider ou GTV ancienne sans mot distinctif dans le titre (« Alfa Romeo Spider 2.0 1988 ») reste attrapée, avec l'alerte hors période. « Alfa GTV 2000 » (Bertone) n'est pas exclu car « GTV 2000 » désigne aussi une 916.
- Le prix repère mélange 4 cylindres et V6 ; il ne couvre que le GTV.

---

## 5. volvo-850-t5

### Affirmation → source
| Affirmation | Source |
|---|---|
| 850 lancée en 1991, 716 903 exemplaires, remplacée par S70/V70 au millésime 1997 | VOLVO |
| T5 225 ch ; T-5R 240 ch ; R 250 ch, 30 mm plus basse | PH-850 |
| T5 pour le millésime 1994 ; T-5R présentée à Genève 1994 ; R en 1995-96 | CCR-850, VOLVO, AZ-850 |
| PCV bouché, joint spi arrière, test du gant | PH-850, CCR-850 |
| Bielles tordues par surpression | PH-850, CCR-850 |
| Courroie 70 000 miles ou 6 ans ; vidange 10 000 miles | PH-850 |
| Boîte automatique durable si huile changée | PH-850, CCR-850 |
| Voyant ABS/TRACS, calculateur | PH-850 |
| Pompe de direction, support moteur, rotules, durites | PH-850, AZ-850 |
| Évaporateur de climatisation, arrêts de portes | CCR-850, PH-850 |
| Supports de pare-chocs arrière, attaches d'échappement | PH-850 |
| Caisse galvanisée, bord de capot, bas de caisse | AZ-850 |
| Sellerie T-5R, sièges à mémoire | PH-850 |
| Prix repère 6 560 £ ; 850 R 8 349 £ | TCV volvo/850 et volvo/850-r |

### Avant → après
- `annees` : [1991, 1997] → [1993, 1996]. La fiche ne couvre que les T5/T-5R/R ; la T5 arrive pour le millésime 1994 et la production s'arrête en 1996 (VOLVO). Une première immatriculation en 1997 reste dans la tolérance d'un an.
- `generations` : « 1991-97 » → détail T5, T-5R, R.
- `motifs` (bugs de détection) :
  - `850.{0,12}(t5|t-5|r\b|turbo)` : le `r\b` acceptait tout mot finissant par r. « Fiat 850 Spider » et « Volvo 850 2.5 20v GLT estate car » étaient reconnues. Remplacé par : volvo + 850 + t5/turbo (hors tdi/diesel), ou 850 suivi de t5 ou de r (hors bmw, fiat, abarth, seat et hors « R reg »), ou t5r seul.
  - `(t-?5r|850 ?r)\b` ne reconnaissait pas « T5-R », écriture la plus courante. Ajouté, avec exclusion de « T5 R-Design » (V70/S60 récentes).
- `versions` t5r : même correction (« T5-R », « 850 2.3 R »).
- Problème « Boîte automatique fragile (850 R auto notamment) » → « solide si l'huile a été changée ». Les deux guides lus disent l'inverse de la fiche d'origine.
- Problème « Turbo, PCV bouché » → PCV détaillé ; « turbo » remplacé par le risque bielles/surpression.
- Problème « Module ABS, faisceaux » → ABS confirmé ; « faisceaux » non confirmé, retiré.
- Ajouts : courroie, direction/supports, climatisation, corrosion des supports de pare-chocs.
- `rouille` : « faible » → faible, plus quatre zones (PH-850, AZ-850).
- `a_verifier` : 2 → 5 points.
- `recherche` : ajout de « t5-r ».
- `prix_repere` : null → 6 560 £. `sources` : [] → 4 URL.

### Non vérifié, doutes
- Le guide Autocar de la 850 n'a pas pu être ouvert (erreur 402) : non cité.
- Intervalle de courroie : 70 000 miles ou 6 ans (PH-850) contre 120 000 km au plus tard (AZ-850). Écrit 110 000 km ou 6 ans.
- Le prix repère est la médiane de toutes les 850 vendues aux enchères, pas des seules T5. Médiane T-5R lue : 12 465 £ ou 12 556 £ selon la version de la page.
- « Volvo 850 2.5 T » (turbo basse pression) reste attrapée par le mot turbo.

---

## 6. porsche-944-968

### Affirmation → source
| Affirmation | Source |
|---|---|
| 944 : millésimes 1982 à 1991, Turbo 1985, S 1987, 2.7 et S2 1989, fin juillet 1991 | PCGB-944 |
| 968 : millésimes 1992 à 1995, coupé, cabriolet, Tiptronic, Club Sport, fin juillet 1995 | PCGB-968, CT-968 |
| Courroies de distribution et d'équilibrage tous les 4 ans ou 48 000 miles, pompe à eau ; sinon moteur cassé | CSC-944, PCGB-944, PCGB-968 |
| Galvanisation complète dès l'origine ; bas de caisse percés de l'intérieur, ailes, mastic | CSC-944 |
| Rouille bas de caisse et ancrages de bras arrière, bas des ailes arrière | PCGB-944 |
| 16 soupapes : chaîne et tendeur hydraulique | CSC-944 |
| 968 : tendeur et pignons de VarioCam, culasse bruyante | PCGB-968, CT-968 |
| Embrayage durable ; volant bimasse du 968 remplacé avec l'embrayage | PCGB-944, PCGB-968, CT-968 |
| Direction assistée qui fuit ; supports moteur ; silentblocs | PCGB-944 |
| Infiltrations hayon et toit ouvrant ; 968 : puits arrière | PCGB-944, PCGB-968 |
| 968 : roulement de pignon, conduites de frein | CT-968, PCGB-968 |
| Compteur à 5 chiffres, faux kilométrages | CSC-944 |
| Prix repère 9 837 £ | TCV porsche/944 |

### Avant → après
- `generations` : « 944 (1982-91), 968 (1991-95) » → 968 (1992-95) et détail des versions.
- `motifs` : `\b944\b` et `\b968\b` conservés, avec refus quand le nombre est suivi de km, miles, cc, kg, ch, cv, hp, eur. « Opel Corsa 1.2 944 km » n'est plus reconnue. Aucun conflit avec les fiches 911 (964/993), 928 et Boxster des autres lots.
- `versions` 968 : `968` → `\b968\b`. Avant, « Porsche 944 S2 119688 km » passait en 968 (bonus 0,8).
- Problème courroies : intervalle ajouté.
- Problème « Carrosserie galvanisée à partir de 1986 ; les plus anciennes rouillent » → faux. La caisse est galvanisée dès l'origine et rouille quand même (CSC-944, PCGB-944). Gravité relevée à « important ».
- Problème embrayage : précisé.
- Ajouts : chaîne/VarioCam, direction, supports, infiltrations, pignon de boîte 968.
- `rouille` : « faible à partir de 1986 ; bas de caisse et bac de batterie avant 1986 » → cinq zones. Le bac de batterie n'est confirmé par aucun guide lu : retiré.
- `a_verifier` : « Fausses 944 Turbo » → retiré, confirmé nulle part. Remplacé par le contrôle du kilométrage (CSC-944).
- `prix_repere` : null → 9 837 £. `sources` : [] → 4 URL.
- `annees`, `nom` : inchangés.

### Non vérifié, doutes
- « Remplacement d'embrayage long, surtout sur Turbo » : vient du guide du Porsche Club of America (16 heures sur Turbo), lu dans un résultat de recherche, non mis dans `sources`.
- Réservoir acier qui rouille sur les premières 944 et points de levage avant : cités par Autocar et Hagerty, non repris faute de place dans les 4 sources.
- Intervalle de courroie : 3 ans (Autocar) à 6 ans (Elferspot pour la 968). Retenu : 4 ans, valeur des deux clubs.
- `\b944\b` sans la marque reste large (une référence de pièce, par exemple).
- Le prix repère est celui de la 944 ; avec le bonus 0,8, une 968 ressort à environ 17 700 £, non vérifié.

---

## Points communs à signaler au chef de projet
1. Le motif `coup[ée]` de la version `coupe-cabrio` de mercedes-w124 (hors de ce lot) contient aussi un accent que le validateur refuserait.
2. `parse_annee` ne lit pas d'année après 2006 : une voiture récente attrapée par un motif large n'a pas d'alerte hors période.
3. Bonus à revoir d'après les médianes lues : Corrado vr6-g60 (0,2, ratio lu 2,0), Golf 16v (0,3, ratio lu 1,7), Audi RS2 (3,0 par rapport à une S2 : ratio lu 2,3).
