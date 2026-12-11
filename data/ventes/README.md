# Ventes réelles

`ventes.csv` : 276 ventes conclues, relevées le 10 décembre 2026, pour 31 fiches modèles (80 en France, 61 ailleurs en Europe, 135 au Royaume-Uni et en Irlande). `vroum_lib/ventes.py` en tire le `prix_repere` de chaque fiche au chargement ; `score.repere` reste la seule porte d'entrée, pour l'outil comme pour le site, et choisit entre ce repère et le `repere_fr` écrit à la main dans la fiche (ordre plus bas).

## Ce qu'est une ligne
Une voiture réellement vendue, avec un prix public : résultat d'enchère (Aguttes, Artcurial, Osenat, Collecting Cars, Car & Classic, Anglia Car Auctions, etc.) ou annonce marquée « vendue ». Jamais une annonce en cours, une estimation, une cote ou un lot invendu. Aucune donnée ne vient de leboncoin (extraction interdite).

| Colonne | Sens | Valeurs acceptées |
|---|---|---|
| `modele_id`, `version_cle` | fiche de `data/modeles.json` et clé de version | un id de fiche ; une clé de version ou `base` |
| `prix`, `devise` | prix dans la devise d'origine, jamais converti | nombre sans espace ni unité ; `EUR`, `GBP`… |
| `frais` | frais acheteur | `inclus`, `hors` (prix marteau), `inconnu` |
| `date_vente` | date de la vente | `AAAA-MM-JJ`, `AAAA-MM` ou `AAAA`, pas dans le futur |
| `type` | nature | `enchere`, `annonce_vendue` |
| `pays`, `conduite` | lieu de vente, volant | code à 2 lettres ; `gauche`, `droite`, `inconnue` |
| `km` | kilométrage en km | entier sans espace, ou vide |
| `maison`, `url` | vendeur et page où le prix a été lu | `url` en http(s), vide seulement si `maison` = `vente directe` |
| `verifie` | où le prix a été lu | `page` (page du lot), `extrait` (agrégateur ou extrait de recherche, moins sûr) |
| `atypique` | hors calcul : modifiée, projet, compétition, kilométrage très faible, série limitée | `oui`, `non` |
| `note`, `releve_le` | ce qu'il faut savoir sur la ligne, date du relevé | texte, `AAAA-MM-JJ` |

## Ajouter une vente
Ajouter une ligne à la main dans `ventes.csv` : une vente vue sur une page publique, ou une vente que tu as conclue toi-même (`maison` = `vente directe`, `url` vide). Une ligne mal saisie arrête le chargement avec son numéro de ligne et la valeur attendue. Ensuite :

```
python3 -m unittest discover -s tests      # format du fichier, doublons, garde-fous
python3 -m vroum_lib.ventes                # écart estimé / réel
python3 -m vroum_lib.ventes --tableau      # tableau ci-dessous, à recoller ici
python3 -m vroum_lib.ventes --photo        # photo datée des repères dans data/ventes/reperes/
python3 -m vroum_lib.ventes --evolution    # repères qui ont bougé entre les deux dernières photos
python3 -m vroum_lib.ventes --tendance     # médiane des ventes réelles par année (version de base)
```

Où chercher (état au 10/12/2026) : prix lisibles sans compte chez Aguttes, Osenat, Artcurial, Anglia Car Auctions, Iconic Auctioneers, parfois Car & Classic ; agrégateurs classic.com, The Classic Valuer, bidstory.net (montants parfois différents de ceux de la maison). Prix masqués sans compte : Benzin.fr, Interenchères, Collecting Cars, CarJager. C'est là que se trouvent les ventes françaises manquantes.

## Suivre l'évolution (pendant les 2 mois sans achat)
À chaque relevé de ventes : ajouter les lignes, puis `--photo`. `--evolution` compare les deux dernières photos ; `--tendance` ne sort un modèle qu'avec au moins 3 ventes de la version de base sur deux années (au 11/12/2026, seule la SL R129). Première photo : `reperes/2026-12-11.csv`.

## Comment le repère est calculé
1. **Hors calcul** : lignes `atypique`, ventes de plus de 3 ans (fenêtre glissante : année en cours et les 3 précédentes), devises sans taux dans la configuration (USD, CHF aujourd'hui).
2. **Conversion** : chaque prix est converti en euros avec `taux_change`. Une vente à conduite à droite (ou inconnue) est divisée par `1 − decote_conduite_droite` (0,75) pour la ramener à une conduite à gauche.
3. **Médiane** au niveau le plus proche de la France qui compte au moins 3 ventes : France à gauche, puis Europe à gauche, puis tout (dont Royaume-Uni).
4. **Versions** : une version qui a 3 ventes a son propre repère. Avec 1 ou 2 ventes, elles servent quand même (repère fragile), plutôt qu'un écart de version estimé. Sans aucune vente : repère de base × (1 + écart de version de la fiche).
5. **Base sans 3 ventes** : le repère de base vient de toutes les versions ramenées à la base (« versions mélangées »), sauf celles à plus de +100 % (M3, Evolution, 500 E).
6. **Pas de décote de négociation** sur un repère de ventes : ce sont des prix conclus. Mesuré sur France et Europe à gauche : biais médian de −10 % avec la décote de 0,92, −2 % sans.
7. **Seuil de confiance** : un repère est « fragile » s'il repose sur moins de 5 ventes, sur des ventes britanniques ou sur des versions mélangées. Un repère fragile plafonne le score d'opportunité à 59 (jamais « à creuser » à lui seul) et ajoute un avertissement à l'annonce sur le site.
8. **Ordre dans `score.repere`** (revente en France) : repère de ventes solide ; puis `repere_fr` de la version ; puis ventes réelles de cette version en France ou en Europe à gauche, même peu nombreuses ; puis `repere_fr` de la fiche × écart de version ; puis repère de ventes fragile.
9. **Kilométrage** : quand au moins 3 ventes du repère ont un kilométrage, la revente d'une annonce est ajustée de son kilométrage contre le kilométrage médian des ventes (−15 % par doublement, borné à ±15 %, même règle que pour les annonces comparables).

## Revente utilisée par l'outil au 10 décembre 2026
Sortie de `python3 -m vroum_lib.ventes --tableau` (1 £ = 1,17 €). La fourchette entre parenthèses va de la vente la plus basse à la plus haute.

| Modèle | Version | Revente utilisée | D'où vient le chiffre | Ventes au fichier (dont France) |
|---|---|---|---|---|
| Honda Prelude | base | 8 500 € | prix français relevé à la main (`repere_fr`) | 3 (0) |
|  | vtec | 10 625 € | prix français relevé à la main (`repere_fr`) | 2 (0) |
|  | 4ws | 8 925 € | prix français relevé à la main (`repere_fr`) | 2 (0) |
|  | type-s | 11 050 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
| Honda CRX / CRX del Sol | base | 8 334 € | médiane de 4 ventes réelles de la version de base (dont Royaume-Uni, de 6 739 à 11 182 €) · **fragile** | 4 (0) |
|  | vtec | 14 487 € | médiane de 6 ventes réelles de cette version (dont Royaume-Uni, de 4 399 à 21 450 €) · **fragile** | 9 (0) |
| Honda Civic VTi / Type R (EG/EK) | base | 8 592 € | médiane de 3 ventes réelles de la version de base (dont Royaume-Uni, de 6 739 à 9 653 €) · **fragile** | 3 (0) |
|  | type-r | 28 662 € | médiane de 1 seule vente réelle de cette version (dont Royaume-Uni) · **fragile** | 3 (0) |
| Honda Integra Type R (DC2) | base | 14 371 € | médiane de 5 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 0 (0) |
|  | type-r | 22 994 € | médiane de 5 ventes réelles de cette version (dont Royaume-Uni, de 13 166 à 39 468 €) · **fragile** | 7 (0) |
| Honda NSX (NA1) | base | 86 800 € | médiane de 3 ventes réelles de la version de base (Europe, conduite à gauche, de 85 000 à 143 040 €) · **fragile** | 7 (4) |
| Mercedes 190 (W201) | base | 8 000 € | prix français relevé à la main (`repere_fr`) | 5 (1) |
|  | evo | 280 625 € | médiane de 2 ventes réelles de cette version (Europe, conduite à gauche, de 252 500 à 308 750 €) · **fragile** | 4 (0) |
|  | 16v | 24 000 € | prix français relevé à la main (`repere_fr`) | 3 (1) |
|  | 2.6 | 9 600 € | prix français relevé à la main (`repere_fr`) | 2 (0) |
|  | diesel-2.5 | 8 500 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
|  | diesel | 7 000 € | prix français relevé à la main (`repere_fr`) | 1 (1) |
| Mercedes Classe E / 200-300 (W124, C124, A124, S124) | base | 11 700 € | médiane de 3 ventes réelles de la version de base (dont Royaume-Uni, de 6 708 à 13 478 €) · **fragile** | 4 (0) |
|  | 500e | 40 950 € | médiane de 3 ventes réelles de la version de base (dont Royaume-Uni, de 6 708 à 13 478 €) · **fragile** | 1 (1) |
|  | coupe-cabrio | 17 400 € | médiane de 3 ventes réelles de cette version (France, de 15 600 à 29 800 €) · **fragile** | 4 (3) |
| Mercedes SL (R129) | base | 31 202 € | médiane de 6 ventes réelles de la version de base (France, de 14 400 à 46 488 €) · solide | 11 (7) |
| BMW Série 3 (E30) | base | 9 000 € | prix français relevé à la main (`repere_fr`) | 2 (1) |
|  | m3 | 67 764 € | médiane de 2 ventes réelles de cette version (Europe, conduite à gauche, de 67 127 à 68 400 €) · **fragile** | 2 (1) |
|  | 325i | 19 668 € | médiane de 5 ventes réelles de cette version (France, de 16 150 à 21 642 €) · solide | 9 (7) |
|  | 318is | 10 800 € | prix français relevé à la main (`repere_fr`) | 1 (0) |
| BMW Série 3 (E36) / M3 | base | 9 417 € | médiane de 4 ventes réelles toutes versions, ramenées à la version de base (Europe, conduite à gauche) · **fragile** | 1 (1) |
|  | m3 | 24 260 € | médiane de 3 ventes réelles de cette version (Europe, conduite à gauche, de 20 500 à 62 067 €) · **fragile** | 4 (2) |
|  | 328i | 7 000 € | médiane de 3 ventes réelles de cette version (Europe, conduite à gauche, de 5 800 à 20 136 €) · **fragile** | 5 (2) |
| BMW Série 5 (E34) / M5 | base | 7 076 € | médiane de 3 ventes réelles de la version de base (dont Royaume-Uni, de 5 148 à 14 040 €) · **fragile** | 5 (0) |
|  | m5 | 28 154 € | médiane de 3 ventes réelles de cette version (Europe, conduite à gauche, de 21 673 à 45 703 €) · **fragile** | 4 (1) |
| Mazda MX-5 NB | base | 5 000 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
| Mazda MX-5 NA / Eunos Roadster | base | 7 500 € | prix français relevé à la main (`repere_fr`) | 8 (1) |
| Mazda RX-7 (FD) | base | 14 698 € | médiane de 2 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 1 (0) |
|  | fd | 29 396 € | médiane de 2 ventes réelles de cette version (dont Royaume-Uni, de 21 937 à 36 855 €) · **fragile** | 6 (1) |
| Toyota MR2 (SW20) | base | 9 500 € | prix français relevé à la main (`repere_fr`) | 6 (0) |
|  | turbo | 13 300 € | prix français relevé à la main (`repere_fr`) | 1 (0) |
| Toyota Supra MK3 (A70) | base | 12 000 € | prix français relevé à la main (`repere_fr`) | 3 (0) |
| Toyota Supra (A80) | base | 15 795 € | médiane de 5 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 0 (0) |
|  | a80-tt | 47 385 € | médiane de 5 ventes réelles de cette version (dont Royaume-Uni, de 41 840 à 68 000 €) · **fragile** | 6 (1) |
| Toyota Celica GT-Four | base | 29 484 € | médiane de 3 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 3 (0) |
|  | st205 | 26 325 € | médiane de 1 seule vente réelle de cette version (dont Royaume-Uni) · **fragile** | 3 (0) |
| Nissan 200SX (S13/S14) | base | – | aucun repère : pas assez de ventes | 4 (0) |
| Peugeot 205 GTI / Rallye / CTI | base | 16 344 € | médiane de 4 ventes réelles toutes versions, ramenées à la version de base (Europe, conduite à gauche) · **fragile** | 3 (0) |
|  | 1.9 | 21 514 € | médiane de 2 ventes réelles de cette version (Europe, conduite à gauche, de 14 000 à 29 028 €) · **fragile** | 4 (2) |
|  | rallye | 17 978 € | médiane de 2 ventes réelles de cette version (Europe, conduite à gauche, de 14 500 à 21 456 €) · **fragile** | 2 (1) |
| Peugeot 306 S16 / GTI-6 / Rallye / Cabriolet | base | 20 640 € | médiane de 3 ventes réelles de la version de base (France, de 17 108 à 27 836 €) · **fragile** | 5 (5) |
|  | gti6 | 8 424 € | médiane de 2 ventes réelles de cette version (dont Royaume-Uni, de 8 424 à 8 424 €) · **fragile** | 2 (0) |
| Peugeot 106 Rallye / XSi / GTI | base | 5 500 € | médiane de 3 ventes réelles de la version de base (Europe, conduite à gauche, de 5 500 à 11 799 €) · **fragile** | 3 (1) |
|  | rallye | 8 700 € | médiane de 3 ventes réelles de cette version (Europe, conduite à gauche, de 6 300 à 14 448 €) · **fragile** | 5 (2) |
| Renault Clio Williams / 16S | base | 11 000 € | médiane de 2 ventes réelles toutes versions, ramenées à la version de base (France) · **fragile** | 2 (2) |
|  | williams | 24 200 € | médiane de 2 ventes réelles de cette version (France, de 20 900 à 27 500 €) · **fragile** | 5 (5) |
| Renault 5 GT Turbo / Super 5 | base | 20 640 € | médiane de 4 ventes réelles de la version de base (France, de 17 880 à 24 000 €) · **fragile** | 10 (5) |
| Volkswagen Golf GTI Mk2 / Mk3 VR6 | base | 12 931 € | médiane de 3 ventes réelles de la version de base (dont Royaume-Uni, de 9 301 à 15 132 €) · **fragile** | 5 (0) |
|  | 16v | 15 254 € | médiane de 4 ventes réelles de cette version (dont Royaume-Uni, de 10 608 à 24 960 €) · **fragile** | 5 (0) |
|  | vr6 | 17 640 € | médiane de 3 ventes réelles de cette version (dont Royaume-Uni, de 5 054 à 18 476 €) · **fragile** | 3 (2) |
| Volkswagen Corrado | base | 11 553 € | médiane de 9 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 2 (0) |
|  | vr6-g60 | 14 250 € | médiane de 7 ventes réelles de cette version (dont Royaume-Uni, de 7 919 à 28 080 €) · **fragile** | 7 (0) |
| Audi 80 Coupé / S2 / RS2 | base | 22 375 € | médiane de 4 ventes réelles de la version de base (dont Royaume-Uni, de 19 219 à 27 202 €) · **fragile** | 4 (0) |
|  | rs2 | 55 000 € | médiane de 5 ventes réelles de cette version (Europe, conduite à gauche, de 48 000 à 62 500 €) · solide | 5 (1) |
| Lancia Delta HF Integrale | base | 27 288 € | médiane de 3 ventes réelles de la version de base (Europe, conduite à gauche, de 25 000 à 27 750 €) · **fragile** | 3 (1) |
|  | evo | 119 600 € | médiane de 1 seule vente réelle de cette version (France) · **fragile** | 5 (5) |
| Alfa Romeo GTV / Spider (916) | base | 7 335 € | médiane de 3 ventes réelles toutes versions, ramenées à la version de base (Europe, conduite à gauche) · **fragile** | 2 (1) |
|  | v6 | 9 536 € | médiane de 3 ventes réelles de cette version (Europe, conduite à gauche, de 8 500 à 12 800 €) · **fragile** | 5 (2) |
| Volvo 850 T5 / T-5R / R | base | 9 092 € | médiane de 10 ventes réelles toutes versions, ramenées à la version de base (dont Royaume-Uni) · **fragile** | 2 (0) |
|  | t5r | 14 976 € | médiane de 9 ventes réelles de cette version (dont Royaume-Uni, de 9 048 à 35 880 €) · **fragile** | 9 (0) |
| Porsche 944 / 968 | base | 8 400 € | médiane de 3 ventes réelles de la version de base (Europe, conduite à gauche, de 7 440 à 16 250 €) · **fragile** | 5 (3) |
|  | 968 | 39 257 € | médiane de 4 ventes réelles de cette version (France, de 27 416 à 59 600 €) · **fragile** | 8 (4) |
|  | turbo-s2 | 19 000 € | médiane de 5 ventes réelles de cette version (Europe, conduite à gauche, de 13 600 à 36 800 €) · solide | 7 (2) |
| Subaru Impreza GT / WRX / STI (GC8) | base | 10 951 € | médiane de 5 ventes réelles de la version de base (dont Royaume-Uni, de 9 697 à 24 430 €) · **fragile** | 6 (0) |
|  | sti | 27 294 € | médiane de 3 ventes réelles de cette version (dont Royaume-Uni, de 15 795 à 28 938 €) · **fragile** | 3 (0) |
| Toyota Celica T160 (AT160 / ST162) | base | 9 000 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
| Toyota Corolla KE70 | base | 6 000 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
| Honda Civic 1re et 2e génération | base | 6 000 € | prix français relevé à la main (`repere_fr`) | 0 (0) |
| Nissan 350Z | base | 15 500 € | prix français relevé à la main (`repere_fr`) | 0 (0) |

## Écart estimé / réel (mesuré le 10 décembre 2026)
`python3 -m vroum_lib.ventes` met chaque vente de côté, l'estime avec `score.repere` à partir des autres ventes du modèle (ce que voit l'utilisateur, kilométrage compris) et compare au prix réel.

| Mesure | Toutes les ventes utiles | France et Europe à gauche | Cible du credo |
|---|---|---|---|
| Ventes estimées | 206 | 102 | – |
| Écart médian estimé / réel | 27 % | 25 % | ±10 % |
| Biais médian | 0 % | −2 % | 0 |
| Ventes estimées à ±15 % | 29 % | 30 % | – |
| Ventes estimées à ±30 % | 55 % | 57 % | – |

Leviers essayés sur cette mesure :
- gardés : ajustement du kilométrage (écart 28 % → 26 % avant le passage par `score.repere`) ; retrait de la décote de négociation (biais −6 % → 0 % sur toutes les ventes, −10 % → −2 % sur France et Europe) ; ventes propres à une version même à 1 ou 2 (Delta Evoluzione 37 657 € → 119 600 €, 190 Evolution 72 000 € → 280 625 €, Celica ST205 40 688 € → 26 325 €) ;
- rejetés : majoration de 15 % des prix hors frais (25 %, taux de frais non sourcé par maison) ; lignes `page` seules (31 %, 46 ventes) ; lignes sans `frais = inconnu` (28 %).

L'écart restant vient surtout de l'état de chaque voiture, du mélange de carrosseries dans une même clé de version et du petit nombre de ventes, pas du calcul.

## Limites connues
- **Écart de 27 % pour une cible de ±10 %** : le repère donne un ordre de grandeur, pas un prix.
- **Carrosseries mélangées** dans une même clé de version : 306 « base » = 3 cabriolets (la S16 berline en hérite) ; E36 `328i` = cabriolets 320i et 325i ; W124 `coupe-cabrio` = coupés et cabriolet ; SL R129 « base » = de la 300 à la 600. Il faudrait une colonne `carrosserie` et des clés de version plus fines dans `data/modeles.json`.
- **Peu de ventes françaises** : 4 repères solides seulement (SL R129, E30 325i, RS2, 944 Turbo / S2).
- **Conduite à droite ÷ 0,75** : hypothèse non validée. Sur les 5 versions qui ont au moins 2 ventes de chaque côté : MX-5 NA −2 %, Golf GTI 16v +17 %, 944 Turbo / S2 +21 %, E30 325i −22 %, R5 GT Turbo +54 %.
- **Frais non harmonisés** : prix marteau (76 lignes), frais inclus (106) et inconnus (94) sont mélangés.
- **168 lignes sur 276 en `extrait`** : à repasser en `page`. Contrôle fait le 10/12/2026 sur 4 lignes `page` (Osenat ×2, Artcurial, Aguttes) : voiture et prix conformes. 28 lignes partagent une URL (page de résultats, agrégateur, étude).
- **Taux de change du jour**, pas celui de la date de vente ; ventes en USD et CHF ignorées (3 lignes).
- **Interface locale** (`web/index.html`) : la fiche modèle affiche le `prix_repere` brut de la version de base, pas le chiffre de `score.repere` (qui peut venir de `repere_fr`).
- **Annonces comparables** : dans l'outil, 4 annonces comparables (prix affichés) passent toujours avant un repère de ventes, même solide.
