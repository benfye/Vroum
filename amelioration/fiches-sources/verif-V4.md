# Rapport verif-V4

Fiches vérifiées : peugeot-205-gti, peugeot-306-sport, peugeot-106-sport, renault-clio-sport, renault-5-gt-turbo, lancia-delta-integrale.
Validateur : `OK : 6 fiches`. `demande`, `provision_eur` et `bonus` n'ont été modifiés sur aucune fiche. Aucun `id` changé.

## À lire en premier

1. **Bug hors de mon lot, bloquant pour la fiche Lancia** : le motif `integra` de `honda-integra-dc2` (placée avant dans la liste) attrape tout titre contenant « integrale » ou « intégrale ». Aujourd'hui « Lancia Delta HF Integrale 16v », « Porsche 944 S2 restauration intégrale » et « Subaru Impreza GT transmission intégrale » sont tous détectés comme Honda Integra. C'était déjà le cas avant mes changements. Correctif proposé (non appliqué, la fiche n'est pas à moi) : `integra(?!le)`. Simulation avec ce correctif : les quatre titres Lancia Integrale ci-dessous sont bien détectés, les titres Porsche et Subaru retournent à leur fiche.
   Titres retirés de `verif-V4.titres.json` parce qu'ils échouent tant que le motif Honda n'est pas corrigé (à y remettre ensuite) :
   - `["Lancia Delta HF Integrale 16v 1990", "lancia-delta-integrale", null]`
   - `["Lancia Delta Integrale Evoluzione 2", "lancia-delta-integrale", "evo"]`
   - `["Lancia Delta HF Integrale Evo 1 Martini", "lancia-delta-integrale", "evo"]`
   - `["Lancia Integrale 8v 1988 LHD", "lancia-delta-integrale", null]`
   - `["Lancia Dedra Integrale 2.0 turbo", null, null]`
   - `["Subaru Impreza GT Turbo transmission intégrale", "subaru-impreza-gt", null]`
2. **`prix_repere` changé sur 205 et Clio** : le code calcule `valeur × (1 + bonus de la version)`. Or la valeur stockée était celle de la version à bonus (205 1.9, Clio Williams). Résultat avant : 1.9 = 32 500 €, Williams = 55 000 €. J'ai mis la valeur de la version de base, lue sur une page. À revenir en arrière si ce n'est pas l'intention.
3. **Motifs modifiés** sur 205, 306, Clio, R5 et Lancia (bugs de détection décrits plus bas). 106 inchangé.
4. Pages non exploitables : `theclassicvaluer.com/cars/Lancia/Delta` ne rend aucun chiffre (page vide à la lecture) ; `theclassicvaluer.com/cars/Peugeot/106` affiche « No Sales » dans le tableau. Je n'ai donc pas utilisé ces deux pages.
5. Lectures servies depuis une copie en cache par l'outil : Autocar 106 GTi, Honest John 306 et Clio Williams, Classic Trader Lancia, retro.fr. Contenu lu, mais date de copie inconnue pour Autocar et Honest John.

## Risques de vol d'annonces vis-à-vis des fiches ajoutées en parallèle

Les nouvelles fiches sont ajoutées en fin de liste, donc mes fiches gagnent en cas de double correspondance. Cas testés qui partent chez moi :
- « Peugeot 309 GTI 16 jantes 205 GTI » → peugeot-205-gti (motif `gti.{0,12}205`).
- « Citroën AX GTI comme 205 Rallye » → peugeot-205-gti.
- « Citroën Saxo VTS base 106 S16 » → peugeot-106-sport.
- « Peugeot 405 Mi16 moteur 306 S16 » → peugeot-306-sport.
- « Renault 19 16S moteur Clio Williams » → renault-clio-sport.
Ce sont des titres qui citent deux modèles. Un titre simple (« Peugeot 309 GTI 16 », « Renault 19 16S », « Saxo VTS », « AX GTI », « 405 Mi16 ») ne correspond à aucun motif de mon lot. Si on veut l'éviter, placer les fiches 309, AX, Saxo, 405 et R19 avant les fiches 205, 106, 306 et Clio, ou ajouter aux miennes une exclusion du type `(?!.*\b(309|405|saxo|ax)\b)`. Non fait : je n'ai pas vu leurs motifs.
- Le motif Lancia d'origine `integrale` aurait volé « 405 Mi16 restauration intégrale » : corrigé.
- Le motif Clio d'origine `clio.{0,12}16s` n'attrapait pas la R19 16S (il exige « clio »).

---

## peugeot-205-gti

### Affirmation → source
| Affirmation | URL |
|---|---|
| GTI 1.6 105 ch en 1984, 115 ch en 1986, 1.9 130 ch fin 1986, restylages 1988 et 1990, arrêt du 1.6 en 1992, 1.9 à 122 ch catalysé, fin en janvier 1994 | https://www.largus.fr/actualite-automobile/peugeot-205-gti-licone-avec-un-grand-i-10466400.html ; https://hagerty.co.uk/articles/buying-guide-peugeot-205-gti-1984-1994 |
| Rallye commercialisée de 1988 à 1992, 1.3 à deux carburateurs | https://www.automobile-sportive.com/guide/peugeot/205rallye.php |
| CTI de 1986 à 1994 ; types mines 741C/741B avant 1988, 20C/20D ensuite | http://www.dethomaso.fr/article-identifier-sa-205gti-114027761.html (blog, lu ; non mis en source car http et blog personnel) |
| 1.6 transformée en fausse 1.9, numéros à comparer | https://www.capcar.fr/blog/peugeot-205-gti-youngtimer |
| Cale entre bloc et carter propre au 1.9 ; jantes de 1.9 montées sur 1.6 | Hagerty |
| Roulements à aiguilles du train arrière, carrossage négatif, essieux reconditionnés | Hagerty ; L'argus |
| Zones de rouille (derrière les phares, longerons, doublures d'ailes, tablier, arrière des bas de caisse, pied milieu, sous la banquette, coffre, supports de pare-chocs) | Hagerty ; https://classicsworld.co.uk/guides/peugeot-205-gti-buyers-guide/ ; L'argus (liaison aile arrière / bas de caisse) |
| Bourrelet de siège, plastiques, pommeau, demi-cuir craquelé des 1.9 | Hagerty ; Classics World ; L'argus |
| Ralenti instable, injection encrassée, débitmètre usé | L'argus ; Hagerty |
| Bague de tringlerie, biellettes, coupelles, rotules | Hagerty |
| Joints de queues de soupapes, connexions oxydées | Hagerty |
| Voitures rabaissées, admission, swap Mi16 ; CTI moins rigide | Hagerty ; L'argus |
| Prix : 1.6 de 8 000 à 20 000 €, 1.9 de 12 000 à 30 000 € | https://www.capcar.fr/blog/peugeot-205-gti-youngtimer |

### Avant → après
- `nom` : « Peugeot 205 GTI / Rallye / CTI » → « Peugeot 205 GTI / CTI / Rallye » (ordre seulement).
- `generations` : « Phase 1 (1984-87), phase 2 (1987-94) » → détail par version. Motif : les dates de phases étaient fausses (restylages en 1988 et à l'été 1990 selon L'argus) et ne décrivaient ni la CTI ni la Rallye que les motifs attrapent.
- `motifs` (bug réel) : `cti` sans limite de mot correspondait dans « collection » et « direction ». « Peugeot 205 XS voiture de collection » et « Peugeot 205 GR direction assistée » étaient détectées comme GTI. Corrigé avec `(?<![a-z])cti(?![a-z])`. Ajouts : `1,9` et `1,6` acceptés avec virgule ; `205/50` (taille de pneu) ne compte plus comme « 205 » ; « 205 1.9 diesel / D / TD » exclu (ajout défensif, je n'ai pas vérifié sur une page l'existence d'une 205 1.9 diesel).
- `versions` 1.9 (bug réel) : motif `130` correspondait à « 130000 km ». Corrigé en `\b130 ?(ch|cv|bhp|hp|ps)\b`.
- `prix_repere` : 25 000 € (retro.fr, « 1.9 en bel état 25 000 à 30 000 € ») → 14 000 € (CapCar, fourchette de la 1.6 : 8 000 à 20 000 €, milieu retenu). La page retro.fr s'ouvre encore et donne bien « 25 000 € - 30 000 € » pour la 1.9 130 ch en 2025 ; la valeur n'était donc pas fausse, mais elle était appliquée comme base puis majorée de 30 % pour la 1.9. Avec 14 000 €, la 1.9 ressort à 18 200 €, dans la fourchette CapCar de la 1.9.
- Problème 1 : « type mines (20C...) et code moteur XU9JA / XU5J » → types mines complétés (741C avant 1988, sinon 20C), plus la cale du 1.9. Les codes XU9JA et XU5J sont confirmés par le blog dethomaso mais retirés du texte pour rester sur ce qui se lit sur la carte grise et le moteur.
- Problème « Joint de culasse du 1.9, faisceau électrique » → retiré pour le joint de culasse (vu seulement sur grandauto.fr, extrait de recherche, site non retenu) ; l'électricité est reformulée en « connexions oxydées » (Hagerty).
- Ajoutés : rouille, injection et ralenti, tringlerie et train avant, soupapes, modifications.
- `rouille` : retirés « plancher sous la batterie », « pieds de caisse avant », « hayon » (non confirmés par une source retenue) ; liste remplacée par les zones Hagerty, Classics World et L'argus.
- `sources` : retro.fr retirée (s'ouvre, mais n'appuie plus que l'ancien prix) ; capcar.fr/blog/youngtimers-gti-sportives remplacée par la page CapCar dédiée à la 205 ; ajout Hagerty, L'argus, Classics World.

### Non vérifié, doutes
- Les types mines viennent d'un blog de passionné (tableau cohérent avec un PDF gtipowers vu en extrait). À confirmer par un club si possible.
- Hagerty situe le premier restylage « fin 1987 », L'argus en 1988 : j'ai gardé 1988.
- Rallye : le titre de la page automobile-sportive dit 1987-1992, son texte et guide-des-gti disent mars 1988 ; retenu 1988.

---

## peugeot-306-sport

### Affirmation → source
| Affirmation | URL |
|---|---|
| S16 lancée en octobre 1993 (ACAV 155 puis 150 ch), 167 ch et boîte 6 en octobre 1996, restylages avril 1997 et mai 1999, fin en juin 2001 | https://www.largus.fr/actualite-automobile/peugeot-306-s16-de-la-deception-a-la-redemption-10477390.html |
| GTI-6 et Rallye : XU10J4RS 167 ch, 1996-2001, environ 500 Rallye au Royaume-Uni | https://www.pistonheads.com/news/ph-buying-guides/peugeot-306-gti-6--ph-used-buying-guide/34887 |
| XSi 123 ch | L'argus S16 |
| Cabriolet 1994 à octobre 2002, trois phases | https://www.largus.fr/actualite-automobile/guide-d-achat-collection-quelle-peugeot-306-cabriolet-choisir-30037989.html |
| Courroie : 70 000 puis 40 000 miles ou 5 ans, conseillé 30 000 miles ou 3 ans avec pompe à eau | PistonHeads |
| Roulements de bras arrière, essieu complet dans les cas graves | L'argus cabriolet ; L'argus S16 |
| Poumons ACAV percés | L'argus S16 |
| Radiateur corrodé, ventilateurs, support moteur fissuré | PistonHeads |
| Vérins de capote, joints qui pourrissent (phases 2 et 3), lunette jaunie, joint de culasse des 8 soupapes | L'argus cabriolet |
| Faisceau de portière, témoin d'airbag | L'argus S16 ; PistonHeads ; https://classics.honestjohn.co.uk/reviews/peugeot/306/ |
| Velours décollé, Alcantara fragile, bourrelet de siège | L'argus S16 ; PistonHeads |
| Zones de rouille | L'argus S16 (passage de roue arrière gauche, longerons) ; PistonHeads (bas de caisse, passage avant, ceintures, goulotte) ; L'argus cabriolet |
| Médiane 3 522 £, 48 ventes | https://www.theclassicvaluer.com/cars/Peugeot/306 |

### Avant → après
- `nom` : ajout de « XSi » (le motif l'attrape déjà).
- `generations` : « Phase 1 (1993-97), phase 2 (1997-2001) » → trois phases jusqu'en 2002, avec les versions. `annees` 1993-2002 conservé (le cabriolet va jusqu'en 2002).
- `motifs` et version `gti6` (bug réel) : `gti-?6` ne reconnaissait pas « GTI 6 » écrit avec une espace → `gti[- ]?6`. Version `gti6` : ajout de `bv ?6`, `boite ?6` et `167 ch/cv/bhp/hp`, car en France la GTI-6 s'appelle « S16 » (L'argus) et n'était jamais reconnue comme version haute. Nom de version → « GTI-6 / S16 BV6 167 ch / Rallye ».
- `prix_repere` : null → 3 522 £ (The Classic Valuer). Attention : médiane de toutes les 306 vendues aux enchères, surtout des cabriolets. L'argus (2020) donne 3 000 à 7 000 € pour une S16 ACAV et 9 000 à 14 000 € pour une 167 ch très bien conservée : le bonus de 0,3 de la version `gti6` paraît faible (signalé, non modifié).
- Problèmes : « Train arrière, comme la 205 » → précisé ; « Souvent modifiée » conservé ; « mécanisme de capote électrique » → précisé (vérins, joints). Ajoutés : distribution (critique), ACAV, refroidissement, faisceau, intérieur.
- `rouille` : « faible ; arches arrière à surveiller » → liste sourcée.
- `sources` : vide → 4 URL.

### Non vérifié, doutes
- Années exactes de la Rallye (1998-2000 vues seulement en extrait de recherche) : non écrites.
- Les intervalles de courroie sont convertis de miles en km par moi.

---

## peugeot-106-sport

### Affirmation → source
| Affirmation | URL |
|---|---|
| XSi fin 1991 (1.4 100 puis 95 ch), 1.6 105 ch en 1994, Rallye en novembre 1993 (100 ch), restylage 1996 avec S16 120 ch, Rallye phase 2 arrêtée fin 1998, fin en juillet 2003 | https://www.largus.fr/actualite-automobile/peugeot-106-s16-petite-mais-costaude-10486394.html ; https://www.automobile-sportive.com/guide/peugeot/106xsi.php |
| Rallye phase 2 : 1.6 8 soupapes 103 ch | https://www.evo.co.uk/peugeot/207/14066/peugeot-106-rallye-buying-checkpoints |
| S16 appelée GTI hors de France | L'argus |
| Roulements du train arrière, usure intérieure des pneus | https://www.autocar.co.uk/node/112156 ; automobile-sportive |
| Rouille et liste des zones | Autocar |
| Synchros de boîte (XSi), passage 1-2 (S16), couronne et axes (Rallye), rapports durs à froid | automobile-sportive ; L'argus ; Autocar ; evo |
| Joint de culasse, surtout 1.4 ; fuites d'huile à la culasse | automobile-sportive ; evo |
| Clavette de poulie de vilebrequin, injecteurs | Autocar |
| Usage piste, moteurs 16 soupapes greffés | Autocar ; evo ; L'argus (modifications « maison ») |
| Ralenti instable, silentblocs, supports moteur, sièges, commodos | automobile-sportive ; evo ; Autocar ; L'argus |
| Prix S16 : 5 000 à 6 000 € en moyenne | L'argus (décembre 2020) |

### Avant → après
- `nom` : « Rallye / XSi / GTI » → « Rallye / XSi / S16 (GTI) » : S16 est le nom français et le motif l'attrape déjà.
- `generations` : « Phase 1 (1991-96), phase 2 (1996-2003) » → mêmes dates, versions et moteurs ajoutés.
- `motifs`, `versions` : inchangés.
- `prix_repere` : null → 5 500 € (milieu de « 5 000 à 6 000 € », L'argus 2020 ; chiffre de 2020, à rafraîchir).
- Problème « Beaucoup de répliques Rallye et de voitures de course de côte » → reformulé : aucune source lue ne parle de fausses Rallye ; les sources parlent d'usage piste, de modifications et de moteurs 16 soupapes greffés.
- Problème « Rouille des arches arrière » → remplacé par la liste Autocar. `rouille` : « arches arrière », « bas de caisse » → liste précise.
- Ajoutés : boîte, joint de culasse, clavette de poulie.
- `a_verifier` : « Type mines Rallye » retiré (aucune source lue ne donne ce type mines).
- `sources` : vide → 4 URL. `recherche` : ajout de `s16`.

### Non vérifié, doutes
- Fin de la Rallye phase 2 : fin 1998 (L'argus) ou 1999 (guide-des-gti) ; retenu 1998.
- Le défaut de clavette de poulie ne vient que d'Autocar.
- L'argus écrit « Avril 2016 » pour le restylage : coquille évidente pour 1996.

---

## renault-clio-sport

### Affirmation → source
| Affirmation | URL |
|---|---|
| 16S en 1991, 137 ch catalysée fin 1992, renommée 16V au restylage 1994, arrêt 1996, moteur F7P | https://www.caradisiac.com/renault-clio-16s-1991-1996-une-malaimee-qui-monte-des-9-500-eur-204377.htm ; https://www.automobile-sportive.com/guide/renault/clio16s.php |
| Williams : F7R 150 ch, phase 1 numérotée 1993-94, phase 2 1994-95, Williams 3 export 1995, fin début 1996 | http://www.automobile-sportive.com/guide/renault/cliowilliams.php (lu, http, non mis en source) |
| Baccara dès 1991, 92 ch, devient Initiale en 1997 | https://www.renaultgroup.com/magazine/nos-actualites-groupe/renault-clio-notre-histoire-vos-histoires (lu, non mis en source) |
| Fausses Williams : plaque, équipement par série | https://fr.motor1.com/features/270004/guide-achat-renault-clio-williams-1993-1995 |
| Rivets de plaque, seuils Williams, collecteur tubulaire | https://classics.honestjohn.co.uk/reviews/renault/clio-williams/ |
| 16S modifiées, converties en voitures de course ; accidents | automobile-sportive ; Classic Trader |
| Surconsommation d'huile 1993-95, casses ; poussoirs ; fumée, mayonnaise | automobile-sportive ; motor1 |
| Seconde qui saute ; boîte Williams qui souffre ; supports moteur | automobile-sportive ; Honest John ; motor1 |
| Rouille à l'arrière, ailes, passages de roue, planchers | Caradisiac ; Honest John |
| Connecteurs, lève-vitres, ventilateur, ralenti, contacteur de recul | Caradisiac ; automobile-sportive |
| Ressorts avant, roulements de roue, colonne de direction | motor1 ; Honest John |
| Sellerie, garnitures rares, radiateur de chauffage | motor1 ; Honest John ; https://www.classic-trader.com/en/magazine/renault-clio-williams-buying-guide |
| Prix 16S : 9 000 €, 10 000 €, 13 000 € selon kilométrage | Caradisiac (septembre 2023) |

### Avant → après
- `nom` : « Renault Clio Williams / 16S » → « Renault Clio 16S (16V) / Williams / Baccara » : le motif attrape aussi la Baccara, finition luxe de 92 ch, pas une sportive. Le motif `baccara` est laissé (choix d'origine) ; à vous de dire si elle doit rester dans cette fiche.
- `annees` : [1990, 1998] → [1991, 1997]. Les versions attrapées commencent en 1991 (16S, Baccara) et finissent en 1996 (16S, Williams) ou 1997 (Baccara).
- `generations` : « Clio 1 (1990-98) » → détail par version.
- `motifs` (bug réel) : `clio.{0,12}16v` attrapait « Clio II 1.2 16V », « Clio 2 RS 2.0 16v », « Clio III 1.6 16V ». Nouveau motif : « 16S » ou « 16V » seulement juste après « clio », « clio 1 », « clio i » ou « clio 1.8 ». Limite connue : un titre « Renault Clio 16v » sans génération reste attrapé ; l'alerte d'année du code le signalera.
- `prix_repere` : 25 000 € « Williams : fréquemment plus de 25 000 € » (CapCar) → 10 000 € (Caradisiac, 16S en bon état vers 150 000 km). La page CapCar s'ouvre encore et dit bien « dépasse fréquemment 25 000 € » pour la Williams. Mais avec le bonus Williams de 1,2, le code affichait 55 000 € pour une Williams et 25 000 € pour une 16S. Avec 10 000 €, la Williams ressort à 22 000 €, cohérent avec motor1 (12 000 à 18 000 € en bon état, 20 000 à 25 000 € en état concours, chiffres de 2018) et CapCar.
- Problème 1 : « vérifier type mines et numéro de série » → critères lus dans les sources (plaque, équipement, rivets, seuils, collecteur). Aucune source lue ne donne le type mines.
- Problème « Moteur F7R : consommation d'huile, poussoirs, joint de culasse » → la surconsommation d'huile est documentée sur les 16S (F7P) de 1993 à 1995, pas sur le F7R ; reformulé.
- « Jantes Speedline dorées d'origine à vérifier » → déplacé dans `a_verifier`.
- Ajoutés : boîte, rouille, électricité, train avant, intérieur.
- `rouille` : « faible ; plancher et arches arrière à surveiller » → liste ; « faible » retiré, Caradisiac dit qu'elle peut « copieusement rouiller » à l'arrière.
- `a_verifier` : « Type mines de la carte grise » → numéro de série et plaque ; « Plaque numérotée (Williams 1) » conservé.
- `sources` : capcar.fr/blog/youngtimers-gti-sportives retirée (elle s'ouvre, mais ne contient qu'une phrase de prix sur la Williams) ; 4 guides ajoutés.

### Non vérifié, doutes
- Puissance de la Williams : 150 ch en France, 145 à 148 ch selon les sources britanniques.
- Production Williams : chiffres divergents selon les sources (5 400 à 5 417 phase 1 ; 6 700 phases 2 et 3). Non écrits dans la fiche.
- motor1 dit que la Williams 3 a le toit ouvrant et l'ABS de série ; automobile-sportive précise qu'elle n'a été vendue qu'à l'export.

---

## renault-5-gt-turbo

### Affirmation → source
| Affirmation | URL |
|---|---|
| Phase 1 115 ch 1985-87, phase 2 120 ch à turbo refroidi par eau 1987-91 | https://www.caradisiac.com/renault-5-gt-turbo-1985-1990-la-reference-des-petites-bombes-suralimentees-des-13-000-eur-186372.htm ; https://www.classicsworld.co.uk/guides/renault-5-buyers-guide/ |
| Numéros moteur C1J 782 (phase 1) et C1J 788 (phase 2) | https://www.gtturborhone-alpes.fr/achat.php (club) |
| Souvent modifiée, accidentée, rare d'origine | Caradisiac ; https://www.capcar.fr/blog/renault-5-gt-turbo-youngtimer (lu, non mis en source) |
| Turbo : fin de vie vers 80 000 km, bloc robuste | Caradisiac |
| Jeu d'axe du turbo, temps de chauffe, cliquetis | club |
| Surchauffe, joint de culasse, culasse alliage | Classics World ; CapCar R5 ; https://www.octane-magazine.com/articles/renault-5-gt-turbo-buying-guide-history-and-review/ (lu, non mis en source) |
| Zones de rouille | Caradisiac (pare-brise, bas de caisse, passages arrière, fond de coffre) ; club (bas de baie, points de cric, train arrière, derrière le kit) ; Octane (hayon, sous les élargisseurs) |
| Redémarrage à chaud en phase 1, ventilateur de carburateur en phase 2 | Octane ; Classics World |
| Intérieur, bourrelets, velours des panneaux arrière | Caradisiac ; club ; Classics World |
| Électricité, synchros 1re et 2e, attaches de pare-chocs | Classics World ; club |
| Prix 15 000 à 30 000 € | https://www.capcar.fr/blog/youngtimers-gti-sportives |

### Avant → après
- `nom` : « Renault 5 GT Turbo / Super 5 » → « Renault 5 GT Turbo (Supercinq) » : les motifs n'attrapent que la GT Turbo, pas les autres Super 5.
- `generations` : dates inchangées, puissances et numéros moteur ajoutés.
- `motifs` : ajout de « supercinq » / « super cinq » et de « r 5 » avec espace. Avant, « Renault Supercinq GT Turbo » n'était pas détectée.
- `prix_repere` : inchangé. Vérifié : la page CapCar dit toujours « entre 15 000 et 30 000 € selon l'état ». La valeur 20 000 est un point choisi dans la fourchette, pas un chiffre de la page. Caradisiac (2020) : bon exemplaire à partir de 13 000 €, impeccable à 20 000 €.
- Problème « Fausses GT Turbo (réplique facile) » → reformulé : aucune source lue ne parle de fausses GT Turbo ; elles parlent de modifications, d'accidents et de pièces de phases mélangées.
- Problème « Turbo Garrett T2 et moteur Cléon fragiles s'ils ont été poussés » → Caradisiac dit le bloc robuste et le turbo usé vers 80 000 km ; reformulé.
- Ajoutés : surchauffe et joint de culasse, redémarrage à chaud, intérieur, électricité.
- `rouille` : zones conservées et complétées (hayon, points de cric, fixations du train arrière, sous les élargisseurs).
- `a_verifier` : « Type mines » → numéro moteur et numéro de série ; « pression de turbo » → jeu d'axe (ce que le club décrit).
- `sources` : capcar.fr/blog/youngtimers-gti-sportives conservée (source du prix) ; ajout Caradisiac, Classics World, club.

### Non vérifié, doutes
- La durée de vie de 80 000 km du turbo ne vient que de Caradisiac.
- Le club conseille de se méfier des kilométrages autour de 130 000 km : non repris, avis isolé.

---

## lancia-delta-integrale

### Affirmation → source
| Affirmation | URL |
|---|---|
| HF 4WD 1986, 8v 1987, 16v 1989, Evoluzione 1991, Evoluzione II 1993, fin 1994 | https://hagerty.co.uk/articles/buying-guide-lancia-delta-integrale ; https://www.classic-trader.com/en/magazine/lancia-delta-integrale-buying-guide |
| Rouille : bord arrière du toit, coins de pare-brise, bas de portes, passages de roues, longerons, tourelles, support de radiateur, jupes, planchers, bas de caisse | Hagerty ; https://classicsworld.co.uk/guides/lancia-delta-integrale-buyers-guide ; https://www.evo.co.uk/lancia/integrale/6227/lancia-delta-integrale-buying-guide |
| Caisse peu rigide, fissures aux montants, voitures rabaissées | Hagerty ; Classics World ; Classic Trader |
| 8v ou 16v déguisées en Evo ; accidents mal réparés | evo ; Hagerty |
| Conversions en conduite à droite, crémaillère standard, décote | Hagerty ; Classics World ; Classic Trader |
| Courroie : 36 000 miles (8v), 24 000 miles (16v), 3 ans, pompe à eau, courroie d'équilibrage | Hagerty ; Classics World ; evo |
| Moteurs poussés, fumée, arbres à cames, pression d'huile de 1 bar | Hagerty ; Classics World ; Classic Trader |
| Synchros, dépose de boîte, coût, fuites aux différentiels | Classic Trader ; evo ; Classics World |
| Silentblocs, rotules, ancrages corrodés | Hagerty ; Classics World |
| Intérieur, plage arrière, masses | evo ; Classics World ; Classic Trader |
| Prix : 8v « good » 22 400 £, Evoluzione I « good » 44 100 £ | Hagerty (article de 2021) |

### Avant → après
- `nom` : « Lancia Delta HF Integrale » → « Lancia Delta HF 4WD / HF Integrale » : le motif `delta.{0,10}hf` attrape la HF 4WD de 1986-87.
- `annees` : [1987, 1994] → [1986, 1994] (HF 4WD présentée en 1986).
- `generations` : « 8v, 16v, Evoluzione 1 et 2 » → avec années et HF 4WD.
- `motifs` (bugs réels) : `integrale` seul attrapait tout titre français avec « intégrale » (« restauration intégrale », « transmission intégrale ») et la Lancia Dedra Integrale. Remplacé par des motifs exigeant « delta », « lancia integrale » ou « hf integrale ». `delta.{0,10}hf` attrapait la Delta HF Turbo (traction, 1.6) : exclue avec `(?! ?turbo)`. Voir aussi le bug Honda en tête de rapport, qui reste à corriger pour que cette fiche serve.
- `versions` : inchangé. Remarque : `evo` correspond aussi dans « evolution ».
- `prix_repere` : null → 22 400 £ (Hagerty UK, 8v en bon état, article de 2021). Classics World (2023-24) donne 18 000 à 25 000 £ pour une 8v ou 16v correcte et 60 000 £ et plus pour une belle Evo : le bonus Evo de 0,5 paraît faible (signalé, non modifié).
- Problème « Répliques à partir de Delta normales » → reformulé : les sources parlent de 8v ou 16v maquillées en Evo, pas de répliques sur base de Delta ordinaire.
- Problème « Pièces très chères, joint de culasse, turbo » → joint de culasse retiré (aucune des quatre sources n'en parle) ; « pièces très chères » remplacé par ce que disent les sources (dépose de boîte, réparations coûteuses, panneaux anciens rares).
- Ajoutés : distribution, moteurs modifiés, boîte, suspension, intérieur.
- `rouille` : « coupelles » → « tourelles de suspension » ; zones ajoutées.
- `sources` : vide → 4 URL.

### Non vérifié, doutes
- Puissances : les sources divergent (8v 165, 182 ou 185 ch ; Evo I 200 à 210 ch) : non écrites.
- Années de fin de chaque version déduites du lancement de la suivante.
- Intervalles de courroie convertis de miles en km par moi.
