# Rapport du lot `nouv-vag-porsche`

5 fiches nouvelles. Validateur : `OK : 5 fiches (audi-tt-8n, porsche-911-964-993, porsche-928, porsche-boxster-986, vw-polo-g40)`, 40 titres testés dont 15 pièges.

Toutes les URL de `sources` ont été ouvertes pendant la tâche (outil web_fetch) et leur contenu lu. Les valeurs `bonus`, `demande` et `provision_eur` sont des hypothèses de travail, pas des faits sourcés (les bonus s'inspirent des écarts de cote lus chez Hagerty, Octane et Classics World). Les distances des sources britanniques sont en miles ; les conversions en km sont de moi.

Abréviations : CW = Classics World, REV = Revolution Porsche, HAG = Hagerty UK, ELF = Elferspot, CT = Classic Trader, PH = PistonHeads, PCGB = Porsche Club GB, GW = Goodwood, OCT = Octane, AZ = Auto Zeitung Classic Cars.

## 1. porsche-911-964-993

| Affirmation | URL qui l'appuie |
|---|---|
| 964 : Carrera 4 d'abord, Carrera 2 en 1990, Turbo 3.3 (1991) puis 3.6, RS 1992 ; fin de production 1994 | CW https://www.classicsworld.co.uk/guides/porsche-911-964-buyers-guide ; REV https://revolution-porsche.co.uk/buyers-guides/porsche-964-buyers-guide |
| 993 : arrivée 1994, Carrera 4 en 1995, Targa à toit vitré, 4S (1996), S (1997), fin mi-1998 | HAG https://www.hagerty.co.uk/articles/buying-guides/buying-guide-1995-98-porsche-911-993 ; ELF https://www.elferspot.com/en/magazine/buyers-guide-porsche-993-carrera |
| 964 : pas de joint de cylindre avant 1991, suintement d'huile ; tuyaux du réservoir d'huile corrodés | CW, REV |
| 964 : volant bimasse Freudenberg remplacé par LuK en 1992, vibrations à bas régime | CW, REV |
| Courroie entre les deux allumeurs, ozone, kit de ventilation | CW, REV (964) ; double allumage sur 993 : ELF |
| Consommation d'huile et perte de puissance vers 90 000 à 100 000 miles, réfection coûteuse | REV (90 000), CW (100 000) |
| 993 : fumée bleue à froid, segments ou guides, 1 litre aux 600 miles normal | ELF |
| 964 : ABS, pompe à plus de 3 000 £, accéléromètre, test du voyant | CW ; REV |
| 993 : fuites couvre-culasses, joints de vilebrequin, canalisations d'huile ; température d'huile élevée | HAG ; ELF |
| 993 : arrêts de porte, climatisation à quatre chiffres, supports moteur | HAG ; ELF |
| Silentblocs avant ; étriers alu corrodés (964) | CW, REV, HAG |
| Rouille : caisse galvanisée, tours de vitres, passages de roue, sous les phares, bas de portes | CW, REV |
| Rouille 993 : logements de phares, supports de pare-chocs, longerons arrière, raccords d'échappement | HAG ; ELF |
| Bonus : RS 275 000 à 370 000 £, Turbo environ 165 000 £, 4S environ 80 000 £ contre 45 000 £ pour une Carrera | HAG |

Non vérifié ou écarté :
- Colmatage de l'injection d'air secondaire (SAI) par des guides usés : Elferspot le limite aux voitures américaines, la page Autocar qui le généralise n'a pas pu être ouverte (erreur 402). Non écrit dans la fiche.
- Faisceau moteur des 993 d'avant 1996, pompe de frein hydraulique des Carrera 4, relais DME : vus seulement dans un extrait de recherche (thestable.cc), page non ouverte. Non écrits.
- Cote du Speedster : aucune source lue, bonus 1.5 arbitraire.
- `prix_repere` : null (la page The Classic Valuer « Porsche 911 » n'a rendu aucun contenu).

Doute sur les motifs : une annonce « Porsche 911 Carrera 3.6 1992 » sans code 964/993 ne correspond à aucune fiche. Choix volontaire pour ne pas voler les 911 classiques et les 996. « 993 » ou « 964 » seuls exigent « porsche », « 911 » ou « carrera » (piège testé : Daihatsu Charade 993 cm3 turbo).

## 2. porsche-boxster-986

| Affirmation | URL qui l'appuie |
|---|---|
| 1996-2004, 2.5 204 ch, 2.7 220 ch et S 3.2 252 ch au millésime 2000, restylage et lunette en verre millésime 2003 (228 / 260 ch), 550 Spyder 266 ch à 1 953 ex. | PCGB https://www.porscheclubgb.com/regions-registers/registers/modern/boxster/boxster-buyers-guides/986-buyers-guide ; CT https://www.classic-trader.com/en/magazine/porsche-boxster-986-buying-guide ; HAG https://www.hagerty.co.uk/articles/buying-guides/buying-guide-porsche-boxster-986-1996-2004/ |
| IMS : double rangée sur les premières, simple rangée à partir de 2000, 1 400 £ pour un roulement renforcé | HAG ; PH https://www.pistonheads.com/features/ph-buying-guides/porsche-boxster-986--ph-used-buying-guide/37360 |
| IMS moins fréquent que sa réputation | HAG, PH, PCGB, CT |
| Chemises fissurées : premières années, avant 50 000 miles, mayonnaise, surchauffe, endoscopie | PCGB, CT, HAG, PH |
| Joint RMS : fréquent, à traiter à l'embrayage, fuite franche = refus | PCGB, PH, CT |
| Patins de tendeur VarioCam, surtout avant 2002 et vidanges manquées | CT, HAG, PH |
| Radiateurs et condenseurs avant, 6 à 8 ans, environ 1 200 £ | PH, PCGB, HAG |
| Vase d'expansion fendu, moquette de coffre humide, 225 à 250 £ | PH (225 £), HAG (250 £) |
| Bobines, débitmètre environ 150 £ | PH, HAG |
| Lunette plastique environ 250 £, capote chère, évacuations bouchées et calculateur | PH, CT |
| Rouille rare, signe de choc mal réparé ; passages de roue arrière | PH, CT |
| Entretien annuel ou 12 000 miles | PCGB, CT |

Non vérifié ou écarté :
- « Bore scoring » (rayures de cylindres) présenté comme distinct des chemises fissurées : seulement dans des extraits non ouverts (classicdriver, pcarwise). Non écrit.
- Corrosion aux fixations d'échappement : extrait 9werks non ouvert. Retiré.
- Les sources divergent sur les puissances (201/204 ch, 250/252/256 ch) : j'ai repris les chiffres du Porsche Club GB.
- `prix_repere` : null (page The Classic Valuer « Boxster » vide).

Doute sur les motifs : « Porsche Boxster 2.7 » ou « Boxster S 2004 » sans « 986 » ne correspondent pas, car 2.7, 3.2 et l'année 2004 existent aussi sur la 987. La fiche capte « 986 », « 2.5 », « 550 » ou une année 1996-2003.

## 3. porsche-928

| Affirmation | URL qui l'appuie |
|---|---|
| S4 5.0 32 soupapes 320 ch au millésime 1987, GT 330 ch manuelle 1989, GTS 5.4 350 ch, fin 1995 | PCGB https://www.porscheclubgb.com/regions-registers/registers/classic/928/porsche-928-buyers-guide ; CW https://www.classicsworld.co.uk/guides/porsche-928-buyers-guide ; ELF https://www.elferspot.com/en/magazine/porsche-928-s4-buyers-guide |
| Courroie : moteur à interférence, 4 ans / 60 000 miles, 1 000 à 1 500 £ | CW, PCGB ; PH https://www.pistonheads.com/news/ph-buying-guides/porsche-928-ph-used-buying-guide/47364 |
| Courroie : 80 000 km ou 6 ans, environ 1 500 € | ELF |
| Automatique : flexplate, butée de vilebrequin, contrôle annuel, plus de 80 % d'automatiques | CW, PCGB, PH, ELF |
| Platine fusibles/relais/calculateurs côté passager, humidité ; calculateur LH ; 1 500 £ | CW, ELF, PCGB |
| Liquide tous les 4 ans, radiateur 900 à 1 000 £ et plus | PCGB (900 £), CW et PH (plus de 1 000 £) |
| Fumée d'huile : guides ou cylindres, 3 000 à 6 000 £, haut moteur dès 120 000 miles | PCGB |
| Climatisation chère, lève-vitres, combiné 1989+, pièces difficiles à trouver | CW, ELF |
| GTS : insert d'étrier ; défauts de cylindres des premiers GTS | CW |
| Direction assistée à l'ATF, incendies ; tringlerie, embrayage 1 000 £ | PH, PCGB, CW |
| Rouille : alu + galvanisé, jonction berceaux/caisse, soubassement, canalisations | PH, PCGB, CW, ELF |
| Prix repère 15 996 £ (médiane depuis 2020, 251 ventes) | https://www.theclassicvaluer.com/cars/Porsche/928 |

Doutes :
- Le prix repère couvre toutes les 928 depuis 1978 ; il sous-évalue S4, GT et GTS (Classics World : S4 20 000 à 25 000 £, GTS le double). La note le dit. La copie lue de la page datait de décembre 2025.
- « Défauts de cylindres des premiers GTS » : une seule source (Classics World), PistonHeads rappelle que le bloc est sans chemises. Formulé avec attribution.
- Intervalles de courroie contradictoires selon les sources (4 ans/60 000 miles, 5 ans/45 000 miles, 6 ans/80 000 km) : la fiche donne la fourchette.
- Choix de périmètre : les 928, S et S2 d'avant 1987 ne correspondent pas (piège « Porsche 928 S 4.7 1984 » = null), comme le demande le nom de la fiche. Si on veut les couvrir, ajouter un motif `porsche.{0,15}\b928\b`.

## 4. audi-tt-8n

| Affirmation | URL qui l'appuie |
|---|---|
| Type 8N 1998-2006, coupé puis roadster 1999, 150/180/225 ch, 163/190 ch en 2005, 3.2 V6 250 ch DSG en 2003, quattro Sport 240 ch en 2005, Haldex | GW https://insurance.goodwood.com/buyers-guide/audi-tt-mk1-8n ; PH https://www.pistonheads.com/features/ph-buying-guides/audi-tt-mk1-ph-used-buying-guide/38110 ; OCT https://www.octane-magazine.com/articles/buying-guides/audi-tt-mk1-buying-guide |
| Courroie 80 000 miles / 5 ans (Audi), 60 000 miles conseillé, pompe à turbine plastique, 2 500 £ si casse | PH ; Evo https://www.evo.co.uk/audi/tt-coupe/6219/audi-tt-mk1-review-history-and-buying-guide ; OCT |
| Boues et crépine, fuites, durites, tube de jauge | OCT |
| Dashpod : pixels, jauges fausses, environ 300 £ | PH, Evo, GW |
| Haldex tous les 20 000 miles | PH, GW, OCT |
| V6 : chaîne dès 40 000 miles, 1 000 £ moteur déposé | Evo, PH, OCT |
| DSG : 40 000 miles, mécatronique 900 à 2 000 £, échangeur | Evo, PH, OCT |
| Bobines, débitmètre, reprogrammations | PH, OCT, GW |
| Silentblocs, bagues antiroulis vers 60 000 miles, ressorts ; micro-contacts de vitres | PH, GW |
| Rappel de 2000 : becquet, ESP, suspension | OCT, GW |
| Rouille : rails de toit, ailes intérieures, bas de caisse, passages avant, bas d'ailes arrière, hayon, berceaux | PH, GW, OCT |
| Bonus : quattro Sport 12 000 £, 3.2 8 500 £, roadster 7 000 £ contre 6 000 £ (état « bon ») | OCT |

Non vérifié ou écarté :
- `prix_repere` : null. The Classic Valuer donne 7 340 £ de médiane pour « Audi TT », mais toutes générations confondues ; je ne l'ai pas retenu.
- Evo écrit que la rouille est rare, Goodwood et Octane (2023-2026) qu'elle devient courante : j'ai suivi les plus récents.

**Collision à traiter par le chef de projet (hors de mon lot)** : la fiche existante `audi-80-sport` passe avant la mienne et capte des TT :
- « Audi TT Coupé 1.8T quattro 225 » donne `audi-80-sport` (motif `audi.{0,15}coup[ée].{0,15}(quattro|…)`).
- « Audi TT RS 2.5 TFSI » donne `audi-80-sport` version `rs2` (motif `rs ?2\b` qui accepte « rs 2.5 »).
Correctif suggéré dans `audi-80-sport` : `audi (?!tt\b).{0,15}…` et `rs ?2\b(?![.,]\d)`. Mes titres de test évitent l'ordre « coupé … quattro ».

Doute sur les motifs : 3.2/V6, 180 et 150 ch existent aussi sur des TT plus récents, donc la fiche exige « 8N », « mk1 », « 1.8 T », « 225 », « quattro sport » ou une année 1998-2005. Un « Audi TT 3.2 V6 2006 » ne correspond pas.

## 5. vw-polo-g40

| Affirmation | URL qui l'appuie |
|---|---|
| GT G40 115 ch en série limitée 1987 ; 86C 2F à l'automne 1990, G40 113 ch 1991-94, 1 272 cm3 | AZ https://www.autozeitung.de/vw-polo-86c-classic-cars-kaufberatung-301170.html |
| GTI 6N 1.6 16V 120 ch en série limitée (1998), 125 ch sur 6N2 en 1999, galvanisation complète en 1999 | https://www.volkswagen-newsroom.com/en/polo-3-19942001-19147 ; ADAC https://www.adac.de/rund-ums-fahrzeug/auto-kaufen-verkaufen/gebrauchtwagenkauf/gebrauchtwageninfos/vw-polo-32 |
| G-Lader : demande du suivi, durites, by-pass, courroies, fiable si entretenu | AZ ; https://www.polog40.com/guideha/defauts-chroniques/ |
| Certaines pièces G40 chères ; usure courante facile, intérieur et tôlerie rares | AZ |
| 2F : caisse souple, longerons fissurés, support de boîte arraché | polog40.com |
| Boîte : niveau d'huile, joint de tringlerie, 5e | polog40.com |
| Joint de culasse, pompe à eau, radiateur ; compressions | AZ ; polog40.com |
| 6N : boîtes fragiles, échappements rouillés, bobine, thermostat | ADAC |
| Pattes d'échappement, supports d'antibrouillards | polog40.com |
| Rouille 86C : jupe arrière / puits de roue de secours, supports de cric, trappe à essence et tube de mise à l'air, baie de pare-brise, passages de roue, bas de portes, hayon, batterie, feux arrière | AZ ; polog40.com |

Non vérifié ou écarté :
- Nombre d'exemplaires de la G40 de 1987 : 2 000 selon Auto Zeitung, 500 selon veedubs.com. Non écrit.
- Intervalle de révision du G-Lader et prix d'une révision : aucun guide d'achat lu ne le donne (seulement des pages marchandes vues en extrait). Non écrits.
- Poulie réduite et injection Digifant : extrait benzin.fr non ouvert. Non écrits.
- Rouille de la 6N (passages de roue, bas de caisse) : extraits careco.fr et motor-talk non ouverts, l'ADAC ne cite que l'échappement. Non écrite.
- polog40.com est un site de passionné signé « admin » et non un titre de presse ; il est recoupé par Auto Zeitung pour la rouille et le compresseur, mais il est seul pour la caisse et la boîte de la G40.
- La partie GTI 6N est mince : l'ADAC parle de toute la gamme Polo III, aucun guide d'achat propre à la GTI n'a été trouvé.
- `prix_repere` : null.

Doute sur les motifs : « Polo GTI » seul ne correspond pas (GTI 9N3, 6R, 6C, AW existent) ; il faut « 6N », « 1.6 », « 16V », « 120 », « 125 » ou une année 1998-2001.

## Fragilités de motifs existants constatées (hors lot)

- `mercedes-w124` (`c ?124`, `s ?124`, `a ?124` sans `\b`) capte « Porsche 993 Tiptronic 124 000 km ».
- `bmw-e30` (`e ?30\b`) capte « Porsche 928 S4 de 30 ans ».
Ces deux fiches passent avant les miennes dans l'ordre du fichier.
