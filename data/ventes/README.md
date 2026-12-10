# Ventes réelles

`ventes.csv` : 276 ventes conclues relevées le 10 décembre 2026 pour les 30 modèles suivis à cette date (les 3 ventes de Supra A70 sont rattachées à la fiche Supra MK3 créée depuis) (80 en France, 61 ailleurs en Europe, 135 au Royaume-Uni et en Irlande). C'est la seule source des repères de revente : `vroum_lib/ventes.py` les calcule au chargement des fiches, et `site/build.py` les réutilise.

## Ce qu'est une ligne
Une voiture réellement vendue, avec un prix public : résultat d'enchère (Aguttes, Artcurial, Osenat, Collecting Cars, Car & Classic, Anglia Car Auctions, etc.) ou annonce marquée « vendue ». Jamais une annonce en cours, une estimation, une cote ou un lot invendu. Aucune donnée ne vient de leboncoin (extraction interdite).

| Colonne | Sens |
|---|---|
| `modele_id`, `version_cle` | identifiant de la fiche dans `data/modeles.json` et clé de version (`base` sinon) |
| `prix`, `devise` | prix dans la devise d'origine, jamais converti |
| `frais` | `inclus` (frais acheteur compris), `hors` (prix marteau), `inconnu` |
| `date_vente` | `AAAA-MM-JJ`, ou `AAAA-MM` / `AAAA` si la source n'en dit pas plus |
| `type` | `enchere` ou `annonce_vendue` |
| `pays`, `conduite` | lieu de vente, `gauche` / `droite` / `inconnue` |
| `url` | page où le prix a été lu |
| `verifie` | `page` = prix lu sur la page du lot ; `extrait` = lu sur un agrégateur ou un extrait de recherche (moins sûr) |
| `atypique` | `oui` = hors calcul : modifiée, projet, compétition, kilométrage très faible, série limitée |
| `note`, `releve_le` | ce qu'il faut savoir sur la ligne, date du relevé |

## Ajouter une vente
Ajouter une ligne à la main dans `ventes.csv` (une vente vue sur une page publique, ou une vente que tu as conclue toi-même, avec `maison` = « vente directe »). Puis `python -m unittest tests/test_vroum.py` : le test `test_fichier_des_ventes` vérifie le format.

## Comment le repère est calculé
1. Hors calcul : lignes `atypique`, ventes d'avant 2023, devises sans taux dans la configuration (USD, CHF).
2. Chaque prix est converti en euros avec `taux_change`. Une vente à conduite à droite (ou inconnue) est divisée par `1 − decote_conduite_droite` (0,75) pour la ramener à une conduite à gauche : même hypothèse que la décote appliquée à la revente, dans l'autre sens.
3. Médiane au niveau le plus proche de la France qui compte au moins 3 ventes : France à gauche, puis Europe à gauche, puis tout (dont Royaume-Uni).
4. Une version qui a ses 3 ventes a son propre repère. Sinon : repère de base × (1 + écart de version de la fiche).
5. Si la version de base n'a pas 3 ventes, le repère de base vient de toutes les versions ramenées à la base (« versions mélangées »), sauf celles à plus de +100 % (M3, Evolution, 500 E).
6. La décote de négociation (`decote_negociation`, 0,92) reste appliquée à la revente tirée d'un repère, comme avant : marge prudente, à rediscuter puisque ce sont déjà des prix conclus.
7. **Seuil de confiance** : un repère est « fragile » s'il repose sur moins de 5 ventes, sur des ventes britanniques ou sur des versions mélangées. Un repère fragile plafonne le score d'opportunité à 59 : il ne peut pas, à lui seul, donner le verdict « à creuser », et `site/build.py` ne l'utilise pas. Repères non fragiles au 10/12/2026 : Mercedes SL (R129) (base), BMW Série 3 (E30) (325i), Audi 80 Coupé / S2 / RS2 (rs2), Porsche 944 / 968 (turbo-s2).
8. **Ordre des repères** (`score.repere`, revente en France) : repère de ventes non fragile, puis `repere_fr` de la fiche (prix français relevé à la main), puis repère de ventes fragile. Une fiche sans ventes garde son `prix_repere` écrit dans `data/modeles.json` s'il existe.
9. **Kilométrage** : quand au moins 3 ventes du repère ont un kilométrage, la revente d'une annonce est ajustée de son kilométrage contre le kilométrage médian des ventes (−15 % par doublement, borné à ±15 %, même règle que pour les annonces comparables).

## Repères au 10 décembre 2026
Entre parenthèses : nombre de ventes dans la médiane. Écart = nouveau repère contre l'ancien repère codé en dur (converti à 1 £ = 1,17 €).

| Modèle | Ventes | dont France | Ancien repère | Nouveau repère (base) | Écart | Niveau | Versions avec leur propre repère |
|---|---|---|---|---|---|---|---|
| Honda Prelude | 7 | 0 | 10 569 € | 7 273 € (5) | −31% | dont Royaume-Uni · versions mélangées | – |
| Honda CRX / CRX del Sol | 13 | 0 | – | 8 334 € (4) | – | dont Royaume-Uni | vtec 14 487 € (6) |
| Honda Civic VTi / Type R (EG/EK) | 6 | 0 | – | 8 592 € (3) | – | dont Royaume-Uni | – |
| Honda Integra Type R (DC2) | 7 | 0 | – | 14 371 € (5) | – | dont Royaume-Uni · versions mélangées | type-r 22 994 € (5) |
| Honda NSX (NA1) | 7 | 4 | – | 86 800 € (3) | – | Europe, conduite à gauche | – |
| Mercedes 190 (W201) | 15 | 3 | 7 500 € | 4 365 € (4) | −42% | dont Royaume-Uni | – |
| Mercedes Classe E / 200-300 (W124, C124, A124, S124) | 9 | 4 | 10 234 € | 11 700 € (3) | +14% | dont Royaume-Uni | coupe-cabrio 17 400 € (3) |
| Mercedes SL (R129) | 11 | 7 | – | 31 202 € (6) | – | France | – |
| BMW Série 3 (E30) | 14 | 9 | 14 648 € | 13 507 € (6) | −8% | France · versions mélangées | 325i 19 668 € (5) |
| BMW Série 3 (E36) / M3 | 10 | 5 | – | 9 417 € (4) | – | Europe, conduite à gauche · versions mélangées | m3 24 260 € (3), 328i 7 000 € (3) |
| BMW Série 5 (E34) / M5 | 9 | 1 | – | 7 076 € (3) | – | dont Royaume-Uni | m5 28 154 € (3) |
| Mazda MX-5 NA / Eunos Roadster | 8 | 1 | 10 677 € | 7 921 € (3) | −26% | Europe, conduite à gauche | – |
| Mazda RX-7 (FD) | 7 | 1 | – | – | – | pas assez de ventes | – |
| Toyota MR2 (SW20) | 7 | 0 | – | 16 380 € (3) | – | dont Royaume-Uni | – |
| Toyota Supra MK3 (A70) | 3 | 0 | – | 17 472 € (3) | – | dont Royaume-Uni | – |
| Toyota Supra (A80) | 6 | 1 | – | 15 795 € (5) | – | dont Royaume-Uni · ramené depuis a80-tt | a80-tt 47 385 € (5) |
| Toyota Celica GT-Four | 6 | 0 | – | 29 484 € (3) | – | dont Royaume-Uni · versions mélangées | – |
| Nissan 200SX (S13/S14) | 4 | 0 | – | – | – | pas assez de ventes | – |
| Peugeot 205 GTI / Rallye / CTI | 9 | 3 | 25 000 € | 16 344 € (4) | −35% | Europe, conduite à gauche · versions mélangées | – |
| Peugeot 306 S16 / GTI-6 / Rallye / Cabriolet | 7 | 5 | – | 20 640 € (3) | – | France | – |
| Peugeot 106 Rallye / XSi / GTI | 8 | 3 | – | 5 500 € (3) | – | Europe, conduite à gauche | rallye 8 700 € (3) |
| Renault Clio Williams / 16S | 7 | 7 | 25 000 € | – | – | pas assez de ventes | – |
| Renault 5 GT Turbo / Super 5 | 10 | 5 | 20 000 € | 20 640 € (4) | +3% | France | – |
| Volkswagen Golf GTI Mk2 / Mk3 VR6 | 13 | 2 | – | 12 931 € (3) | – | dont Royaume-Uni | 16v 15 254 € (4), vr6 17 640 € (3) |
| Volkswagen Corrado | 9 | 0 | – | 11 553 € (9) | – | dont Royaume-Uni · versions mélangées | vr6-g60 14 250 € (7) |
| Audi 80 Coupé / S2 / RS2 | 9 | 1 | – | 22 375 € (4) | – | dont Royaume-Uni | rs2 55 000 € (5) |
| Lancia Delta HF Integrale | 8 | 6 | – | 27 288 € (3) | – | Europe, conduite à gauche | – |
| Alfa Romeo GTV / Spider (916) | 7 | 3 | – | 7 335 € (3) | – | Europe, conduite à gauche · versions mélangées | v6 9 536 € (3) |
| Volvo 850 T5 / T-5R / R | 11 | 0 | – | 9 092 € (10) | – | dont Royaume-Uni · versions mélangées | t5r 14 976 € (9) |
| Porsche 944 / 968 | 20 | 9 | – | 8 400 € (3) | – | Europe, conduite à gauche | 968 39 257 € (4), turbo-s2 19 000 € (5) |
| Subaru Impreza GT / WRX / STI (GC8) | 9 | 0 | 19 000 € | 10 951 € (5) | −42% | dont Royaume-Uni | sti 27 294 € (3) |

Sur les 8 modèles qui avaient un ancien repère et en ont un nouveau, l'écart médian est de 28% (de 3% à 42%).

## Écart estimé / réel (mesuré le 10 décembre 2026)
`python3 -m vroum_lib.ventes` met chaque vente de côté, l'estime à partir des autres ventes du modèle (kilométrage compris, comme dans `score.py`) et compare au prix réel.

| Mesure | Résultat | Cible du credo |
|---|---|---|
| Ventes estimées | 196 | – |
| Écart médian estimé / réel | 26 % | ±10 % |
| Ventes estimées à ±15 % | 30 % | – |
| Ventes estimées à ±30 % | 55 % | – |

Leviers essayés sur cette mesure : ajustement du kilométrage (28 % → 26 %, gardé), majoration de 15 % des prix hors frais (25 %, non gardé : taux de frais non sourcé par maison), lignes `page` seules (31 %, 46 ventes), sans `frais = inconnu` (28 %). L'écart vient surtout de l'état de chaque voiture et du petit nombre de ventes par version, pas du calcul : d'où la fourchette (plus basse et plus haute vente) écrite dans la note de chaque repère.

## Limites connues
- **Peu de ventes françaises** : 4 modèles seulement ont un repère de niveau « France ». Benzin.fr, Interenchères, Collecting Cars et CarJager masquent leurs prix sans compte : c'est là que se trouvent les ventes françaises manquantes, à saisir à la main.
- **Repères « dont Royaume-Uni »** : ils reposent sur l'hypothèse des 25 % de décote de conduite à droite, non validée. Recoupement sur les 5 cas où une même version a au moins 2 ventes de chaque côté (ventes à droite ramenées à gauche, contre ventes à gauche) : MX-5 NA 7 800 € contre 7 921 € (−2 %), Golf GTI 16v 17 784 € contre 15 254 € (+17 %), 944 Turbo / S2 22 913 € contre 19 000 € (+21 %), E30 325i 15 350 € contre 19 668 € (−22 %), R5 GT Turbo 31 701 € contre 20 640 € (+54 %). Donc à ±20 % dans 4 cas sur 5, sur 2 à 4 ventes chacun : confiance faible.
- **Médianes sur 3 à 6 ventes** : une seule vente de plus peut déplacer le repère. Le score d'opportunité reste plafonné à 70 quand la revente vient d'un repère.
- **Frais** : prix marteau, prix frais inclus et prix d'agrégateur sont mélangés (colonne `frais`) : les frais acheteur ne sont pas harmonisés.
- **168 lignes sur 276 en `extrait`** : à repasser en `page` quand la page du lot est consultée. Contrôle fait le 10/12/2026 sur 4 lignes `page` (Osenat ×2, Artcurial, Aguttes) : voiture et prix conformes.
- Sans repère faute de ventes : Mazda RX-7 (FD), Nissan 200SX (S13/S14), Renault Clio Williams / 16S.
