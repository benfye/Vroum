# Rapport verif-V1 (10 décembre 2026)

Fiches vérifiées : honda-prelude, honda-crx, honda-civic-sport, honda-integra-dc2, honda-nsx, mazda-mx5-na.
Validateur : `OK : 6 fiches`. `id`, `demande`, `provision_eur` et les `bonus` n'ont pas été modifiés.

Méthode : chaque page citée a été ouverte pendant la tâche (outil de lecture web). Pour les pages longues, j'ai lu les extraits ciblés renvoyés par l'outil, pas toujours la page entière ; c'est signalé quand cela compte. Les pages benzin.fr, au7o.io et carchecker.pro vues dans les résultats de recherche n'ont pas été retenues comme sources (pages sans auteur identifié).

## Bugs de détection trouvés (communs)

| Titre testé | Avant | Après | Cause |
|---|---|---|---|
| Lancia Delta HF Integrale Evo 2 | honda-integra-dc2 | lancia-delta-integrale | `integra` attrapait « integrale » (la fiche Honda passe avant la Lancia) |
| BMW 325i E30 ... Costa del Sol | honda-crx | bmw-e30 | `del ?sol` seul attrapait les annonces espagnoles |
| Honda Civic 1.4 à saisir | honda-civic-sport | aucune | `sir` attrapait « saisir » |
| Honda Civic Type R EP3 / FK8 | honda-civic-sport, version « Type R EK9 » (+80 %) | aucune | motif sans limite de génération |
| Honda Civic Type-R EK9 | aucune | honda-civic-sport / type-r | `type ?r` ne lisait pas le tiret |
| Honda Integra Type-R | version non reconnue | type-r | même cause |
| Honda Integra Type R DC5 | honda-integra-dc2 / type-r | aucune | DC5 (2001-06) est une autre voiture |
| Mazda MX 5 1.6 (avec espace) | aucune | mazda-mx5-na | `mx-?5` ne lisait pas l'espace |
| Mazda MX-5 NB / ND / Mk3 | mazda-mx5-na | aucune | la fiche et son prix repère ne valent que pour la NA |
| Honda NSX 3.5 Hybrid 2017 | honda-nsx | aucune | NSX de 2016 (NC1) |
| Honda Prelude e:HEV Hybrid 2026 | honda-prelude | aucune | 6e génération hybride |
| Honda CRX 1.6 16v (ED9, sans VTEC) | version vtec (+30 %) | pas de version | `1\.6 ?16` désignait à tort la 1.6i-16 comme VTEC |
| CRX del Sol ESi VTEC (simple arbre) | version vtec (B16) | pas de version | l'ESi n'a pas le B16 |
| Prelude Type S 2.2 VTEC | version vtec | type-s | la version la plus rare n'était pas en premier |

Limite connue : sans code de génération ni mot « hybrid » dans le titre, une Civic Type R récente écrite « Civic Type R 2008 » sans « 2.0 » ou une MX-5 NB sans « NB » reste attrapée. L'alerte « hors période » du code (année hors `annees`) couvre ce cas.

---

## honda-prelude

Sources : jdmbuysell (gardée, s'ouvre encore), + autoscout24.es (guide signé Dani Cuadrado, 24/06/2026), carsguide.com.au, jdmbuysell page BB4. Page BB6 lue aussi pour les codes de 5e gén. (https://www.jdmbuysell.com/learn/honda/prelude/bb6).

| Affirmation | URL |
|---|---|
| 1re gén. 1978-82, 2e 1982-87, 3e 1987-91, 4e 1991-96, 5e 1996-2001 | https://www.autoscout24.es/informacion/asesor/guia-de-compra-del-honda-prelude |
| Codes BA4/BA5 (3e), BA8/BA9/BB1 à BB4 (4e), BB5 à BB9 (5e) | https://www.jdmbuysell.com/learn/honda/prelude/ et .../prelude/bb4 |
| BB1 et BB8 = H22A 4WS, BB4 et BB6 = H22A 2 roues directrices (Japon) | https://www.jdmbuysell.com/learn/honda/prelude/bb4 et .../bb6 |
| 4WS mécanique de 3e gén. fiable ; 4WS électronique de 4e gén. source de pannes, voyant qui reste allumé = calculateur ou moteur arrière | autoscout24.es (ci-dessus) |
| H22 : chemises FRM, consommation d'huile | autoscout24.es |
| Courroie tous les 100 000 km (3e gén.), casse = dégâts moteur | https://www.carsguide.com.au/honda/prelude/problems |
| Tendeur automatique de courroie fragile sur H22A 5e gén. | autoscout24.es |
| Boîte auto 4e/5e gén. en panne, SportShift à éviter | jdmbuysell (tableau « Auto trans failure 4th/5th gen ») ; autoscout24.es |
| 3e gén. : igniter qui lâche (ne démarre plus) | carsguide.com.au |
| 3e gén. : joints de queue de soupape B20A, fuites crémaillère DA | autoscout24.es |
| Synchro de 2e, ATTS (voyant, blocage en braquage) | https://www.jdmbuysell.com/learn/honda/prelude/ |
| 1re/2e gén. : corrosion ; 1re : pièces de carrosserie rares ; 2e : moteurs de phares | autoscout24.es |
| Rouille : ailes arrière, bas de caisse, plancher de coffre/roue de secours, toit ouvrant | jdmbuysell |
| Prix repère 9 033 £ (médiane depuis 2020, ventes 1979-2001) | https://www.theclassicvaluer.com/cars/Honda/Prelude (relu le 8/12/2026, valeur inchangée) |

Avant → après :
- `nom` « Honda Prelude » → « Honda Prelude (1978-2001) » ; `annees` [1987, 2001] → [1978, 2001] ; `generations` : ajout des 1re et 2e gén., codes corrigés (4e gén. = BA8/BA9/BB1 à BB4, pas seulement BB1/BB4 ; 5e = BB5 à BB9). Raison : le motif `prelude` attrape toutes les générations et le prix repère couvre 1979-2001. Source : autoscout24.es, jdmbuysell.
- `motifs` `prelude` → `^(?!.*(e:? ?hev|h[iy]brid)).*prelude` : exclut la Prelude hybride de 2026.
- `versions` : type-s placée avant vtec, motif `type ?s\b` → `type[ -]?s\b` (bonus inchangés).
- Problème 4WS « crémaillère arrière grippée ou qui fuit ; pièces rares et chères ; regarder les soufflets », gravité critique → texte sur le 4WS électronique et son voyant, gravité important. Rien trouvé sur une crémaillère arrière qui fuit ni sur le prix des pièces. Source : autoscout24.es.
- H22 : retiré « fuites au joint du solénoïde VTEC et à l'allumeur » (vu seulement sur au7o.io, non retenu).
- « Allumeur qui lâche à chaud : calage ou ratés » → igniter de 3e gén., la voiture ne démarre plus (carsguide). Ajout joints de queue de soupape et crémaillère DA (autoscout24.es).
- Courroie : retiré « courroie d'arbres d'équilibrage » et « 6 ans » (non confirmés par une source retenue) ; gardé 100 000 km (carsguide) ; ajout tendeur automatique H22A.
- Boîte auto : « 5e gén. » → « 4e et 5e gén., surtout SportShift », gravité mineur → important (autoscout24.es parle de taux de panne très élevé).
- « 3e gén. : moteurs de phares escamotables » → attribué à la 2e gén. (autoscout24.es ne le cite que pour elle).
- Ajouts : synchro de 2e, ATTS, corrosion des 1re/2e gén.
- `rouille` : retiré « berceau arrière » (non confirmé) ; ajouté plancher de coffre et puits de roue de secours.
- `a_verifier` : codes châssis précisés (BB6 n'est pas que la SiR), ajout voyant 4WS et facture de courroie.
- `prix_repere` : valeur inchangée, note précisée.

Non vérifié / doutes : codes châssis européens (BB1/BB2/BB3) lus seulement sur un blog (hondacodes) ; fuite du solénoïde VTEC ; intervalle de courroie des H22 (jdmbuysell dit qu'aucun intervalle n'est établi). Le motif de version `2\.2` attrape aussi les 2.2 sans VTEC des marchés Japon/États-Unis (non corrigé, rare en Europe).

## honda-crx

Sources (aucune avant) : Auto Express, Octane, Classics World (projet del Sol), Hagerty (1re et 2e gén.). Lus aussi : automobile-sportive.com (chronologie), carfans.fr (TransTop).

| Affirmation | URL |
|---|---|
| CRX né en 1983 ; 2e gén. 1987 (1988 au Royaume-Uni) à 1991/92 ; del Sol 1992-98 | https://www.automobile-sportive.com/guide/honda/crxmk2.php ; https://www.autoexpress.co.uk/honda/104940/honda-cr-x-buying-guide-and-review-1988-1991 ; https://classicsworld.co.uk/projects/honda-crx-del-sol-project |
| 1.6i-16 (130 ch, sans VTEC) et VTEC 150 ch ; code EE8 pour la VTEC | automobile-sportive.com/guide/honda/crxmk2.php ; https://www.automobile-sportive.com/guide/honda/civicvtieg6.php |
| Rouille : arches arrière, bas de caisse, planchers avant, bas de portes, écoulements bouchés ; panneaux rares | https://www.octane-magazine.com/articles/buying-guides/honda-cr-x-mk2-1988-1992-buying-guide-history-and-model-review ; Auto Express |
| Rouille aux arches et aux écoulements de toit ouvrant (1re/2e gén.) | https://www.hagerty.com/media/buying-and-selling/your-handy-1984-91-honda-crx-buyers-guide |
| Voitures très modifiées, swaps à aborder avec prudence | Auto Express ; Octane |
| Del Sol : joints de toit qui périssent, rares ; coffre humide (écoulements) ; arches arrière réparées ; ESi 125 ch simple arbre VTEC, VTi B16 | classicsworld.co.uk (ci-dessus) |
| TransTop connu pour tomber en panne | https://carfans.fr/pourquoi-il-faut-redecouvrir-la-honda-cr-x-del-sol |
| Courroie : casse = gros dégâts | Auto Express |
| VTEC : consomme un peu d'huile, fumée bleue = moteur fatigué ; synchros | Octane |
| Prix repère 12 203 £ | https://www.theclassicvaluer.com/cars/Honda/CRX |

Avant → après :
- `annees` [1987, 1998] → [1983, 1998] ; `generations` : ajout de la 1re gén. (le motif `crx` l'attrape), 2e gén. « 1987-91 » → « 1987-92 », retrait du code ED9 (je ne l'ai lu sur aucune page retenue ; EE8 confirmé).
- `motifs` : `cr-x` → `\bcr[- ]x\b` (lit « CR X ») ; `del ?sol` → exige honda/crx/civic avant ou vti/esi/vtec/transtop après (bug « Costa del Sol »).
- `versions` vtec : `vtec|vti|1\.6 ?16|b16` → `^(?!.*\besi\b).*(vtec|vti|b16|ee8|\bsir\b)`, nom « 1.6 VTi / B16 » → « 1.6 VTEC / VTi (B16) ». Bonus inchangé.
- Problème rouille : « plancher » précisé en planchers avant, ajout bas de portes et écoulements (Octane, Auto Express).
- Del Sol : « mécanisme électrique en panne » confirmé (carfans.fr) ; ajout joints rares et coffre humide (Classics World).
- « Distribution à faire si pas de facture » (mineur) → important, avec la conséquence d'une casse (Auto Express).
- Ajouts : consommation d'huile VTEC, synchros (Octane).
- `rouille` : retiré « trappe d'essence » (non confirmé) ; ajouté bas de portes, toit ouvrant.
- `prix_repere` null → 12 203 £.

Non vérifié / doutes : code ED9 ; intervalle chiffré de courroie pour l'Europe (Hagerty donne 60 000 miles pour les voitures américaines, non repris). Le prix repère vient d'une copie de la page datée du 15/11/2026 (une copie plus ancienne affichait 12 405 £) et repose surtout sur des CRX Si américaines de 1984-91 : à prendre comme ordre de grandeur, peu représentatif du del Sol.

## honda-civic-sport

Sources (aucune avant) : L'Automobile Sportive (EG6), Fast Car (EK9), Hagerty (EK), jdmbuysell (EK9).

| Affirmation | URL |
|---|---|
| EG : Japon sept. 1991, fin sept. 1995, remplacée par l'EK4 VTi | https://www.automobile-sportive.com/guide/honda/civicvtieg6.php |
| EK9 : vendue au Japon dès août 1997, 1997-2000, au catalogue Honda jusqu'en sept. 2001 | https://www.jdmbuysell.com/learn/honda/civic/ek9/ ; https://www.fastcar.co.uk/tuning-tech-guides/honda-civic-type-r-ek9-buyers-guide |
| Prisée des voleurs, vérifier papiers et historique ; milliers de Civic swappées en B16 | https://www.hagerty.com/media/buying-and-selling/1996-2000-honda-civic-buyers-guide |
| Corrosion : bas de caisse, passages de roues AR, supports de suspension, pieds d'amortisseurs AV | automobile-sportive.com |
| Arches arrière à regarder de l'intérieur, bas de caisse, dessous, tour de pare-brise | fastcar.co.uk |
| Plancher de coffre sous la moquette | jdmbuysell EK9 |
| 3e = premier synchro usé (EK9) ; huile Honda MTF | fastcar.co.uk ; automobile-sportive.com |
| Consommation d'huile B16 (joints de queue de soupape, segmentation) | automobile-sportive.com ; fastcar.co.uk |
| Courroie 5 ans / 100 000 km (5 ans / 60 000 miles pour l'EK9), supports moteur fragiles | automobile-sportive.com ; fastcar.co.uk |
| Silentblocs, bras tirés arrière, joints de feux arrière | fastcar.co.uk |
| Recaro rouges, Momo, pommeau titane ; vérifier EK9 + B16B ensemble | jdmbuysell EK9 ; fastcar.co.uk |

Avant → après :
- `nom` « Honda Civic VTi / Type R (EG/EK) » → « Honda Civic VTi / Type R EK9 (EG/EK) » ; `generations` « EK (1996-2000) » → « EK (1995-2000) », Type R datée 1997-2000. `annees` inchangé.
- `motifs` : préfixe d'exclusion des Type R suivantes (EP3, FN2, FD2, FK2, FK8, FL5, i-VTEC, K20, 2.0), `sir` → `\bsir\b`, `type ?r` → `type[ -]?r`. Même correction du tiret dans la version type-r (bonus inchangé).
- « Vols et voitures reconstruites à partir de plusieurs épaves » → vol et swaps (Hagerty). « Reconstruites à partir de plusieurs épaves » : non confirmé, retiré.
- Rouille : zones complétées ; `rouille` « hayon » → « plancher de coffre » (jdmbuysell), ajout supports de suspension et tour de pare-brise.
- « Synchros de 2e/3e » → 3e en premier sur EK9 (Fast Car).
- « Consommation d'huile B16/B18 », mineur → B16, important (présentée comme fréquente par L'Automobile Sportive).
- Ajouts : courroie et supports moteur, silentblocs et joints de feux.
- `a_verifier` : 2 → 4 points.
- `prix_repere` : laissé null. La page Civic de The Classic Valuer (médiane 6 426 £) mélange toutes les Civic de 1974 à 2015.

Non vérifié / doutes : pas de guide reconnu lu sur l'EK4 européenne ; le risque de vol vient d'une source américaine. Le motif attrape aussi la Civic 5 portes 1.8 VTi (MB6), que la fiche ne décrit pas. L'Automobile Sportive donne une cote 2025 de 16 000 € pour l'EG6 : non reprise en prix repère (cote éditoriale d'une seule version).

## honda-integra-dc2

Sources (aucune avant) : PistonHeads, Octane, Parkers, Hagerty (Acura Integra Type R).

| Affirmation | URL |
|---|---|
| Type R au Japon dès 1995 ; import officiel UK 1998-2001 (PistonHeads), « 1997 » selon Octane et Parkers | https://www.pistonheads.com/news/general/honda-integra-type-r-dc2-ph-buying-guide/37992 ; https://www.octane-magazine.com/articles/buying-guides/honda-integra-type-r-dc2-buying-guide-history-and-review ; https://www.parkers.co.uk/honda/integra-type-r/review |
| DC2 3 portes en vente au Japon dès mai 1993, « 98 spec » | extrait de recherche jdmbuysell (page DC2 non ouverte en entier) ; Octane pour le 98 spec |
| Rouille arches arrière, bas de caisse, plancher de coffre ; UK plus touchées que JDM | Octane ; Parkers |
| Très volée, souvent rafistolée après choc | https://www.hagerty.com/media/buying-and-selling/your-handy-1997-01-acura-integra-type-r-buyers-guide |
| Synchros 2e/3e, récepteur d'embrayage qui suinte | PistonHeads ; Parkers |
| Consommation d'huile normale, fumée = segmentation, réfection chère | Octane ; Parkers |
| Courroie et bougies à 60 000 miles ou 5 ans | PistonHeads |
| Joints de feux, pare-brise aminci, antenne, clé rouge, phares UK/JDM | PistonHeads |

Avant → après :
- `nom` « Honda Integra Type R (DC2) » → « Honda Integra DC2 (Type R) » : le motif attrape toutes les Integra DC2, la Type R est une version.
- `annees` [1994, 2001] → [1993, 2001] ; `generations` « DC2 (1995-2001), Type R UK à partir de 1998 » → DC2 dès 1993, Type R Japon 1995-2001, UK fin 1997/1998-2001.
- `motifs` `integra` → `^(?!.*\b(dc5|rsx)\b).*integra\b` (bug « Integrale », exclusion DC5). Version : `type ?r` → `type[ -]?r`.
- « Rouille des arches arrière, rapide sur les imports japonais exposés au sel » → faux sens : les sources disent que les voitures britanniques sont plus touchées que les imports. Gravité important → critique (Parkers : premier problème du modèle).
- Vol : gardé, source américaine précisée ; gravité critique → important.
- « Synchros, rotules et silentblocs fatigués » → synchros 2e/3e et récepteur d'embrayage ; rotules et silentblocs retirés (non confirmés tels quels).
- Ajouts : consommation d'huile, courroie, joints de feux / pare-brise / antenne.
- `rouille` : ajout plancher de coffre. `a_verifier` : 2 → 4 points.
- `prix_repere` : laissé null (page Integra de The Classic Valuer : 18 ventes, toutes Integra 1982-2024, médiane 8 654 £, non représentative d'une Type R).

Non vérifié / doutes : date du début de l'import officiel UK (1997 ou 1998 selon les sources) ; dates françaises non trouvées ; année 1993 appuyée seulement par un extrait de recherche. Le motif attrape aussi les Integra d'avant 1993 et les Acura Integra, rares en Europe.

## honda-nsx

Sources (aucune avant) : Autocar, PistonHeads, Classic Trader, Magneto.

| Affirmation | URL |
|---|---|
| 3.0 V6 en 1990, automatique, NSX-T 1995, 3.2 et boîte 6 en 1997, phares fixes 2002, fin 2005 | https://www.autocar.co.uk/car-news/used-cars-used-car-buying-guides/used-car-buying-guide-honda-nsx ; https://www.classic-trader.com/en/magazine/honda-nsx-buying-guide |
| Désignations NA1 / NA2 | https://www.magnetomagazine.com/articles/acquire-honda-nsx-market-guide ; PistonHeads |
| Snap ring, boîtes J4A4-1003542 à J4A4-1005978, 1990-92, symptômes | Autocar ; https://www.pistonheads.com/news/ph-buying-guide-contents/honda-nsx-buying-guide-powertrain/25298 |
| Courroie : 7 ans/70 000 miles (Autocar), 90 000/105 000 miles (PistonHeads), 5 ans (Classic Trader) | les trois |
| Vase d'expansion, 23 durites, liquide 4 ans, corrosion des culasses | PistonHeads |
| Carte de clim, Bose, ABS ; pièces spécifiques très chères | Magneto ; Autocar (amplis) |
| Lève-vitres, moteur et mécanisme vendus ensemble | Autocar ; Classic Trader |
| Aluminium difficile à réparer et repeindre, ailes et boucliers chers | Autocar |
| Fuites d'huile, supports moteur | Autocar ; PistonHeads |
| Embrayage environ 50 000 miles, cher | Autocar |
| Structure alu qui tient bien, quelques points de corrosion repris en restauration | Magneto |
| Prix repère 59 296 £ | https://www.theclassicvaluer.com/cars/Honda/NSX (lu le 9/12/2026) |

Avant → après :
- `nom` « Honda NSX (NA1) » → « Honda NSX (NA1/NA2) » : années et générations couvraient déjà la NA2.
- `generations` « NA1 (1990-97), NA2 (1997-2005) » → détail 3.0 / 3.2, NSX-T, restylage 2002.
- `motifs` `nsx` → `^(?!.*(\bnc1\b|h[iy]brid|\b3\.5)).*nsx` (exclut la NSX de 2016).
- « Écran de climatisation et pièces électroniques difficiles à trouver » → carte de clim, Bose, ABS, pièces chères (Magneto). « Difficiles à trouver » non confirmé : Magneto dit que Honda fournit encore 95 % des pièces.
- Distribution : retiré « coûteuse » (pas de source), ajout de la fourchette d'intervalle.
- Aluminium : mineur → important, texte précisé (Autocar).
- Ajouts : snap ring (critique), refroidissement, lève-vitres, fuites et supports moteur, embrayage.
- `rouille` : retiré « corrosion galvanique autour des fixations » (non confirmé).
- `a_verifier` : « Historique complet chez Honda » → Honda ou spécialiste NSX (Classic Trader) ; ajout numéro de boîte, équipements, jeux d'ouvrants.
- `prix_repere` null → 59 296 £.

Non vérifié / doutes : aucune source française ; intervalle de courroie contradictoire entre sources. Le prix repère mélange 3.0, 3.2, automatiques et NSX-R, avec beaucoup d'Acura vendues aux États-Unis (plus haute vente 871 250 £).

## mazda-mx5-na

Sources : Hagerty UK et Classics World gardées (s'ouvrent, appuient la fiche), + Classic & Sports Car, PistonHeads.

| Affirmation | URL |
|---|---|
| Lancement 1989, 1.8 en 1993 (UK 1994), 1.6 dégonflé dès 1994, fin 1997 (1998 selon PistonHeads et le titre Hagerty) | https://www.classicandsportscar.com/features/buyers-guide-mazda-mx-5-na ; https://www.pistonheads.com/features/ph-buying-guides/mazda-mx-5-na-1989-1998--ph-pocket-buying-guide/34490 |
| Rouille bas d'ailes arrière / arrière des bas de caisse, écoulements de capote, tôle rapportée = provisoire | https://www.hagerty.co.uk/articles/buyers-guide-mazda-mx-5-mk1-1989-1998/ ; https://classicsworld.co.uk/guides/mazda-mx-5-mk1-buyers-guide/ |
| Autres zones : arches, plancher, bas d'ailes avant, base des montants de pare-brise ; bord du coffre | Hagerty UK ; PistonHeads |
| Short nose : poulie à 4 fentes, vis mal serrée, vilebrequin abîmé | Hagerty UK ; Classic & Sports Car |
| Joint de culasse après surchauffe, radiateur colmaté | Classic & Sports Car |
| Capote, lunette plastique, moquettes humides | Classics World ; PistonHeads ; Classic & Sports Car |
| Poussoirs hydrauliques | Hagerty UK ; Classic & Sports Car |
| Récepteur d'embrayage, fuites cache-culbuteurs et capteur d'angle | PistonHeads |
| Capteurs ABS | Classics World |
| Eunos presque identique, protection anticorrosion minimale | Hagerty UK |
| Courroie 60 000 miles ou 6 ans, moteur sans interférence | Classic & Sports Car |
| Prix repère 8 671 £ | https://www.theclassicvaluer.com/cars/Mazda/MX-5-NA (lu le 8/12/2026) |

Avant → après :
- `prix_repere.valeur` 9 126 → 8 671 £ : la page affiche maintenant 8 671 £ (1 035 ventes). Note datée.
- `motifs` : `mx-?5` → `mx[- ]?5`, et exclusion des NB/NC/ND/RF/Mk2 à Mk4 sur les trois motifs.
- `generations` « NA 1.6 (1989-), 1.8 (1993-98) » → versions et dates détaillées. `nom` et `annees` inchangés.
- Rouille : retiré « souvent cachée sous des cache-bas de caisse » (non confirmé).
- Short nose : retiré « jusqu'à mi-1991 » (les sources retenues disent seulement « premières voitures ») ; ajout du repère des 4 fentes.
- `rouille` : retiré « longerons avant » : Hagerty UK écrit que la Mk1 ne souffre pas de la corrosion des longerons avant qui touche la Mk2. Ajout bas d'ailes avant, montants de pare-brise, coffre.
- Ajouts : joint de culasse, récepteur d'embrayage et fuites, capteurs ABS. Capote et poussoirs séparés en deux lignes.
- `a_verifier` : « Retirer les cache-bas de caisse » → inspection des bas de caisse et arches ; ajout courroie et refroidissement.

Non vérifié / doutes : date de fin exacte du vilebrequin short nose ; Classic & Sports Car écrit que la protection anticorrosion des Eunos était inférieure, Hagerty et evo qu'elle était identique (la fiche suit Hagerty). L'exclusion `\bnc\b`, `\bnd\b`, `\brf\b` peut écarter une NA dont le titre contient ces lettres isolées (cas rare).
