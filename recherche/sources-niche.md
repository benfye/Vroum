# Sources peu connues (issue #179, 11/12/2026)

But : trouver des youngtimers et JDM sous 9 000 € là où peu d'acheteurs regardent. Sources légales seulement.
Règle de collecte inchangée : pas d'extraction automatique sans API ou accord écrit du site. Ces sources passent
par le marque-page « + Vroum » (une annonce à la fois, ouverte à la main) ou un relevé CSV dans `data/releves/`.

## Classement

| # | Source | Pays | Ce qu'on y trouve | Frais acheteur (dans le coût rendu ?) | Collecte |
|---|---|---|---|---|---|
| 1 | Mathewsons (mathewsons.co.uk), ventes mensuelles, Yorkshire | GB | Ventes régionales : MR2 1990, Corrado 16V, 190, Impreza, MGF, Elise S1 vus le 23/09/2026 | 10 % ≤ 2 000 £, 7,5 % ≤ 20 000 £, + TVA sur la commission : **oui** | marque-page |
| 2 | Anglia Car Auctions, SWVA | GB | Déjà en place (#172) | **oui** | marque-page |
| 3 | Catawiki (catawiki.com), enchères en ligne hebdo | UE | 190 E, 205, MX-5 « no reserve », vendeurs NL/BE/DE/FR | 9 % + 3 € : **oui** (livraison en plus) | marque-page à la main seulement : le site refuse les robots (403 vu le 11/12) |
| 4 | Brightwells (brightwells.com), ventes en ligne « Modern Classics » | GB | Saab 900T, Jaguar, Mini adjugés 3 000 à 5 000 £ (févr. 2026) | prime non trouvée sur le site : **non**, à lire au catalogue | marque-page |
| 5 | Ventes judiciaires et de successions via interencheres.com | FR | Voitures de liquidations, successions, fourrières | 14,28 % TTC fixés par la loi (ventes judiciaires) ; 25 à 30 % en ventes volontaires (aide interencheres) : **non**, varie par vente | marque-page |
| 6 | Enchères du Domaine (ventes de l'État : saisies, véhicules de l'administration) | FR | Voitures saisies, souvent sans clé ni historique | 11 % (dépliant DGFiP 2022) ; ventes passées sur drouot.com et moniteurlive : **non** (hôte partagé) | marque-page |
| 7 | Petites annonces de clubs et revues : LVA (lva-auto.fr), forums de marque (Club 190, MX-5, Prelude) | FR / GB | Voitures entretenues, souvent sous la cote | sans frais | à la main ; CGU LVA : pas d'exploitation commerciale du contenu |

Écartées : subastas BOE (Espagne) qui demandent un DNIe ou Cl@ve espagnol ; leboncoin, Milanuncios (règles déjà notées) ; tout ce qui demande de contourner un blocage.

## Règles pour ces sources
- Prix d'un lot = enchère estimée, pas un prix fixe : prendre l'estimation haute tant que le lot n'est pas adjugé.
- Ventes judiciaires et du Domaine : vendues en l'état, sans garantie ; compter la réserve de précaution pleine.
- Résultats d'enchères britanniques = marché GB, pas une vente conclue en France : ils ne vont pas dans `data/ventes/`.

## Sources lues
- mathewsons.co.uk/how-to-buy (11/12/2026)
- auction.catawiki.com/en/help/fees/what-is-the-buyer-protection-fee (11/12/2026)
- help.interencheres.com, « What are the sales costs » (11/12/2026)
- collectivites-locales.gouv.fr, dépliant Enchères du Domaine 2022
- diariomotor.com, subastas BOE (2020)
