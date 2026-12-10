# Rapatriement vers la France : comparatif des options (décembre 2026)

Relevé du 10/12/2026. Ce sont des **fourchettes publiées** par des transporteurs et des guides, pas des devis nominatifs : aucun devis n'a été demandé (contacter un prestataire reste à valider par fye). Les devis réels iront dans un dossier par voiture, à côté de ce fichier.

Conversion : 1 £ = 1,17 € (valeur de `vroum_lib/config.py`). Voiture roulante, taille berline, livraison en France métropolitaine.

## Royaume-Uni vers France

| Option | Prix | Délai | Source et date |
|---|---|---|---|
| Camion porte-voitures ouvert, groupé | 800 à 1 400 € | 3 à 7 jours ouvrés | InterTransport, guide du 15/02/2026 (sens France vers Royaume-Uni) [1] ; A1 Auto Transport, 24/09/2026 : 700 à 1 200 £, soit 820 à 1 400 € [2] |
| Camion fermé | 1 200 à 2 000 € | 3 à 7 jours ouvrés | InterTransport [1] ; A1 : 1 200 à 2 500 £ [2] |
| Convoyage par chauffeur | sur devis | non publié | InterTransport [1] |
| Par la route soi-même (traversée comprise) | 400 à 600 € (**estimation**) | 1 à 2 jours | Traversée seule vérifiée : DFDS Douvres-Calais « dès 114 £ » l'aller, 1 h 40 [3] ; LeShuttle « dès 124 £ » l'aller, 35 min [4]. Le reste est calculé, voir plus bas |
| Plateau loué en France, aller-retour | 1 150 à 1 350 € (**estimation**) | 3 jours | Location Rent A Car 2 à 3 jours : 310 à 410 €, 0,36 € le km en plus, mise à jour 20/02/2026 [5]. Sortie du territoire non confirmée par le loueur |

Repère plus ancien, non retenu : Clicktrans, Londres-Paris 470 à 710 £ (données d'avril 2025) [6].

**À ajouter au transport depuis le Royaume-Uni** : les prix publiés n'incluent ni les taxes d'import ni l'immatriculation [2]. Le coût des formalités douanières faites par le transporteur (déclaration d'export et d'import) n'est publié nulle part : **non vérifié**, à demander sur chaque devis. Ces frais relèvent de #5.

## Espagne vers France

| Option | Prix | Délai | Source et date |
|---|---|---|---|
| Camion porte-voitures ouvert, groupé | 600 à 1 000 € | 2 à 4 jours | transporte-coches.es, page du 05/04/2026, péages compris : Madrid-Paris 750 à 950 €, Bilbao-Bordeaux 600 à 800 €, Barcelone-Lyon 650 à 850 €, classique Séville-Toulouse 750 à 1 000 € [7] ; InterTransport : 500 à 900 € [1] |
| Camion fermé | 800 à 1 400 € | 2 à 4 jours | InterTransport [1] |
| Convoyage par chauffeur | 600 à 1 100 € | 1 à 2 jours | InterTransport [1] ; ordre de grandeur France : 550 à 800 € pour 1 000 km, 09/06/2026 [8] |
| Par la route soi-même | 300 à 500 € (**estimation**) | 1 à 2 jours | Caralyze, 13/08/2026 : 150 à 350 € de péages et carburant [9], plus le billet aller, non vérifié |
| Plateau loué en France, aller-retour | 700 € (Toulouse-Barcelone) à 2 000 € (Paris-Madrid) (**estimation**) | 2 à 4 jours | Barème Rent A Car [5] |

Repère dans l'autre sens : Caralyze, France vers Espagne 400 à 750 €, Paris-Madrid 650 € [9].

## Hypothèses des estimations

- Carburant : SP95-E10 à 1,919 €/L et gazole à 2,042 €/L, moyenne France du 08/12/2026 [10]. Voiture à 8 L/100 km, plateau à 11 L/100 km. Prix du carburant au Royaume-Uni et en Espagne **non vérifié** (pris égal au prix français).
- Royaume-Uni par la route : Birmingham-Paris, environ 750 km, soit 115 € de carburant, 135 à 145 € de traversée, péages et billet aller **non vérifiés** (comptés 25 € et 100 €). Assurance temporaire non chiffrée.
- Espagne par la route : Madrid-Paris, environ 1 270 km, soit 195 € de carburant ; péages et billet aller **non vérifiés**.
- Plateau loué : 250 km inclus par jour, kilomètres en plus à 0,36 €. La traversée d'un plateau chargé coûte plus qu'une voiture : tarif **non vérifié**.
- Une voiture de 30 ans qui fait 1 000 km d'une traite peut tomber en panne : le trajet par la route n'est pas compté comme option par défaut.

## Ce que ça change pour le calcul

Option de référence proposée : **camion porte-voitures ouvert, groupé** (la seule chiffrée par deux sources concordantes dans chaque pays, sans risque de panne sur la route).

| Pays | Valeur actuelle (`transport_eur`) | Fourchette relevée | Valeur proposée (milieu) |
|---|---|---|---|
| GB | 1 200 € | 800 à 1 400 € | 1 100 € |
| ES | 900 € | 600 à 1 000 € | 800 € |
| FR | 250 € | non relevé | inchangé, **non vérifié** |
| autre | 1 500 € | non relevé | inchangé, **non vérifié** |

Les valeurs de `vroum_lib/config.py` ne sont pas modifiées ici : la proposition est transmise à #5 (barèmes) et #4 (unification).

Défaut repéré au passage : `site/build.py` écrit `{'FR':250,'GB':1200}.get(pays,1500)`. Une annonce espagnole y est donc comptée 1 500 € de transport, contre 900 € dans `vroum_lib`. À corriger dans #4.

## Sources

1. InterTransport, « Faire transporter sa voiture en Europe : le guide complet 2026 », 15/02/2026 : https://intertransport.pro/blog/guide-transport-vehicule-europe
2. A1 Auto Transport, « How much does it cost to transport a car from UK to France? », mis à jour le 24/09/2026 : https://www.a1autotransport.com/how-much-does-it-cost-to-transport-a-car-from-uk-to-france
3. DFDS, Douvres-Calais, consulté le 10/12/2026 (la même page affiche aussi « dès 99 £ » dans sa FAQ) : https://www.dfds.com/en-gb/passenger-ferries/ferry-crossings/ferries-to-france/dover-calais
4. LeShuttle, billets Standard, consulté le 10/12/2026 : https://www.leshuttle.com/uk-en/tickets-fares-add-ons/standard-fares-and-prices
5. locationutilitaires.fr, camion plateau porte-voiture, mis à jour le 20/02/2026 : https://www.locationutilitaires.fr/types-camions/camion-plateau-porte-voiture
6. Clicktrans, coûts de transport de voiture, données d'avril 2025 : https://clicktrans.com/info/how-much-does-car-transport-cost-in-the-uk-cost-per-mile
7. transporte-coches.es, transport de véhicules vers la France, modifié le 05/04/2026 : https://transporte-coches.es/transporte-vehiculos-a-francia/
8. Jacques Convoyage, prix au km du convoyage, 09/06/2026 (la FAQ de la page contredit son tableau) : https://www.jacques-convoyage.fr/prix-km-convoyage-voiture/
9. Caralyze, « Transporte de coches desde Europa, precios por país 2026 », 13/08/2026 : https://caralyze.es/blog/transporte-coches-europa-precios-pais-2026/
10. Roole Média, prix des carburants du 08/12/2026 (données officielles des stations) : https://media.roole.fr/quotidien/au-volant/prix-des-carburants-voici-les-tarifs-en-france-ce-mardi-8-decembre-2026

## Limites

- Aucune source ne publie de prix daté de décembre 2026 pour un trajet précis : les fourchettes datent de février à septembre 2026. Seuls les prix de traversée et de carburant sont de décembre.
- Les sources sont des sites de prestataires ou de courtiers, qui ont intérêt à afficher des prix d'appel. Un devis réel sur une annonce précise vaut mieux que ces fourchettes.
