# Vroum : base d'annonces youngtimers années 90 (France, Royaume-Uni, Espagne)

Trouver les youngtimers (Honda Prelude, Mercedes 190, BMW E30, MX-5, 205 GTI…) au meilleur prix pour les revendre à des collectionneurs, et écarter les annonces douteuses.

Pour chaque annonce, l'outil calcule :
- le **coût rendu en France** : prix, transport, taxes d'import, carte grise (et attestation FFVE), adaptation des phares si volant à droite, provision de remise en état ;
- la **revente estimée** : médiane des annonces comparables (même modèle, même version, conduite à gauche), moins la négociation, ajustée du kilométrage ;
- la **marge estimée**, un **score d'opportunité** (0-100) et un **score de risque** (0-100) ;
- un **verdict** : À creuser, Neutre, Trop cher, Prudence, Écarter, ou À estimer quand la revente ne peut pas être calculée ;
- les **signaux d'alerte** (arnaque, épave, papiers, compteur, rouille, modification, prix trop beau…) et les **points rassurants** (factures, première main, CT récent…) ;
- la **fiche fiabilité** du modèle (84 modèles) : problèmes connus, zones de rouille, points à vérifier à la visite.

## Installation (5 minutes)
Il faut seulement Python 3.9 ou plus (python.org). Aucune autre installation.

```
cd vroum
copy config.example.json config.json      (Mac/Linux : cp config.example.json config.json)
python vroum.py serve
```
Puis ouvre http://127.0.0.1:8765 dans ton navigateur. Le serveur occupe ce terminal : ouvre-en un second pour les autres commandes. Si `python` n'est pas reconnu (Mac, Linux), écris `python3`.

Essai avec des annonces d'exemple (fictives), dans le second terminal :
```
python vroum.py import exemples/annonces_exemple.csv
python vroum.py top 5
```
L'import note les annonces tout seul ; `python vroum.py score` sert à tout recalculer après un changement de `config.json` ou des fiches. `--config AUTRE.json` (avant la commande) choisit un autre fichier de réglages.

## D'où viennent les annonces (et ce qui est autorisé)

| Source | Comment | Pourquoi |
|---|---|---|
| eBay France, UK, Espagne | **Automatique** : `python vroum.py ebay` | API officielle eBay, gratuite. |
| Classic Driver (marchands et particuliers d'Europe) | **Désactivée** depuis le 11/12/2026 (`classicdriver.actif`) : Cloudflare refuse tout client automatique, depuis le cloud comme depuis le PC (#130, #132). Code gardé (`vroum_lib/classicdriver.py`) | API de recherche publique que le site ouvre lui-même aux outils (classicdriver.com/llms.txt) : une recherche par pays des préférences, moins d'une requête par seconde, lien vers l'annonce, aucune photo reprise. Prix fixes seulement (pas d'estimation d'enchère ni de « prix sur demande »). |
| leboncoin, La Centrale, AutoScout24, Autotrader, Car & Classic, Wallapop, coches.net, Milanuncios… | **En un clic** avec le marque-page « + Vroum » (onglet Ajouter) | Ces sites interdisent la copie automatique de leurs annonces. leboncoin a fait condamner un site qui le faisait (cour d'appel de Paris, 2 février 2021, droit des bases de données). Tu ouvres toi-même l'annonce, le marque-page lit la page que tu regardes et l'envoie à ta base. |
| Espagne : coches.net, Milanuncios, Wallapop, AutoScout24.es, coches.com, motor.es, Autocasión | **En un clic** avec le même marque-page | Vroum lit le prix comptant (« Contado », jamais le prix financé ni le prix neuf), l'année, les kilomètres, la province et le type de vendeur. Sur une page de liste, il refuse et te demande d'ouvrir la fiche. Aucune collecte automatique : les conditions de ces sites l'interdisent (celles de Wallapop sont les plus larges, elles visent aussi l'extraction ponctuelle par un outil). Si tu as installé le marque-page avant le 10/12/2026, réinstalle-le depuis l'onglet Ajouter. |
| N'importe quelle annonce | Onglet **Ajouter** (copier-coller) ou fichier CSV (`python vroum.py import fichier.csv`) | Colonnes : url, titre, prix, devise, pays, annee, km, description |

Astuce : crée des **alertes e-mail** sur leboncoin, La Centrale et Car & Classic avec les liens de l'onglet **Recherches** ; quand une alerte arrive, ouvre l'annonce et clique sur « + Vroum ».

### Brancher eBay (gratuit, 10 minutes)
1. Crée un compte sur https://developer.ebay.com et une application (« Production keyset »).
2. Copie l'App ID (client_id) et le Cert ID (client_secret) dans `config.json`, section `ebay`.
3. `python vroum.py ebay` (ou `python vroum.py ebay --modele honda-prelude mercedes-190`). Tu peux le lancer chaque matin avec le planificateur de tâches de Windows ou cron.

### La passe du jour
`python vroum.py quotidien` fait tout d'un coup : importe les CSV déposés dans `data/releves/` (chacun une seule fois), interroge eBay si les clés sont là, note tout, puis écrit `rapports/AAAA-MM-JJ.md` (`--rapport DOSSIER` pour écrire ailleurs).
- **Le rapport** tient sur un écran de téléphone : une phrase de tête (« 2 à creuser sur 35 nouvelles annonces »), les annonces qui valent un regard en 3 lignes chacune, les marges à risque élevé à part, les doublons probables, les baisses de prix. Les « Trop cher » sont seulement comptées.
- **Rien ne se perd** : les nouveautés se comptent depuis la dernière passe terminée. Une passe coupée, un CSV illisible ou eBay en panne n'empêchent pas le rapport ; la ligne commence alors par « ! ». Code de sortie : 0 complète, 1 incomplète, 2 eBay injoignable.
- **CSV** : séparateur virgule, colonne `url` obligatoire. Un fichier corrigé est repris tout seul à la passe suivante.
- **Pour le tableau de bord** : table `passes` de la base (une ligne par passe : état, compteurs, `nouvelles_ids`, `actives_par_pays`, taux de bonnes affaires) et `quotidien.derniere_passe(con)`.
- Les clés peuvent venir de l'environnement au lieu de `config.json` : `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`, et `VROUM_BASE` pour le chemin de la base.
- Une annonce eBay non revue depuis 3 jours (`ebay.jours_avant_inactive`) passe inactive ; après 7 jours (`ebay.jours_avant_purge`) elle est supprimée de la base avec son historique de prix, parce que la licence de l'API eBay (§ 8.1(b)(1), lue le 10/12/2026) demande d'effacer un contenu qui n'est plus public. Le délai de 7 jours est un choix du projet. Rien ne disparaît si la recherche du modèle était tronquée ou en échec. Pour tout garder : `ebay.purger_disparues: false`. Une annonce hors eBay n'est jamais supprimée : non revue depuis 45 jours (`releves_jours_avant_inactive`), elle passe seulement inactive.
- `rapports/` n'est pas versionné (contenu d'annonces, à ne pas republier).

### Vérifier l'historique officiel d'une voiture
- **Royaume-Uni** : l'historique MOT (contrôle technique anglais) donne le kilométrage à chaque contrôle, les défauts et la rouille relevés. Gratuit en ligne sur https://www.gov.uk/check-mot-history, ou automatique dans Vroum après inscription gratuite à l'API DVSA (https://documentation.history.mot.api.gov.uk/mot-history-api/register) : mets les identifiants reçus par e-mail dans `config.json`, section `dvsa`, puis bouton « Vérifier le MOT » sur l'annonce ou `python vroum.py mot AB12CDE --annonce 12`. Vroum signale un compteur qui recule, un kilométrage annoncé inférieur au dernier contrôle, la rouille récurrente et les défauts dangereux.
- **France** : HistoVec (https://histovec.interieur.gouv.fr), avec le code que le vendeur te transmet : propriétaires, sinistres, gages, kilométrage relevé au CT.
- **Espagne** : « Informe de vehículo » de la DGT par immatriculation. Le rapport réduit est gratuit (blocages), le rapport complet coûte 8,67 € (historique des ITV, kilométrage relevé, charges, reserva de dominio). Il se demande avec un identifiant espagnol (Cl@ve) : demande-le au vendeur avant tout acompte.


## Dossiers véhicule (privé)

Onglet `http://127.0.0.1:8765/dossier` du serveur local (`python vroum.py serve`) : on y dépose le dossier papiers envoyé par un vendeur (FR, GB, ES) et Vroum rend un verdict, un score en % et les points à voir, chacun avec sa règle et sa source officielle datée (`vroum_lib/dossier.py`). Les papiers restent sur ton PC, dans `~/.vroum/dossiers` (ou la clé `dossiers` de `config.json`), jamais dans le dépôt ni sur le site ; l'onglet refuse toute requête qui ne vient pas de ce PC. Pour vérifier une fiche sans l'enregistrer : `python vroum.py dossier fiche.json`. Ce contrôle repère les incohérences ; il ne prouve pas qu'un papier est authentique.
## Les règles de calcul (à ajuster dans config.json)
| Réglage | Défaut | Commentaire |
|---|---|---|
| transport_eur | FR 250, ES 900, GB 1 200, DE 900, BE 600, NL 800, IT 1 100, KR 3 700, JP 3 000, autre 1 500 | Remplace par tes devis réels. |
| espagne.transport_zone_eur | nord-est 775, nord 775, centre 875, sud 1 075, nord-ouest 1 075, Baléares 1 375, Canaries 2 475 | Milieux de fourchettes publiées par des transporteurs (2025-2026), non officiel. Sud, nord et nord-ouest : sans devis publié, non vérifié. Province inconnue : forfait `transport_eur.ES`. |
| espagne.controle_technique_fr_eur | 80 | Compté sauf si l'annonce prouve une ITV de 4 mois ou moins (un contrôle fait dans l'UE est accepté s'il a moins de 6 mois au dépôt de la carte grise : service-public.gouv.fr F16539 et F34300). Prix : médiane prix-ct.com, non officiel. |
| espagne.informe_dgt_eur | 8,67 | Rapport complet DGT, taxe 4.1 de 2026 (sede.dgt.gob.es). La radiation pour export (baja) est gratuite après 15 ans d'immatriculation espagnole. |
| espagne.canaries_tva_import | 20 % | Canaries hors territoire TVA de l'UE (douane.gouv.fr). Le taux collection de 5,5 % n'est pas vérifié pour cette provenance, donc pas appliqué. |
| garder_captures | false | À `true`, chaque clic sur « + Vroum » est aussi enregistré dans `captures/` (hors dépôt) pour en faire une page de test. |
| Taxes UK → France | 5,5 % si 30 ans ou plus, d'origine et modèle plus fabriqué ; sinon 10 % de droits + 20 % de TVA | Statut collection : certificat 846 A en douane + attestation FFVE (90 € pour un véhicule importé depuis le 01/10/2026). |
| Carte grise | 55,40 €/CV (moyenne nationale 2026), moitié prix à partir de 10 ans, + 13,76 € ; 9 CV par défaut | Mets le tarif de ta région dans `tarif_cheval_fiscal_eur`. Pas de malus CO2 avant 2015. |
| Contrôle technique | 80 € pour une voiture venant du Royaume-Uni | Le MOT anglais n'est pas accepté ; un contrôle fait dans l'UE l'est. Prix libre, non vérifié. |
| statut_acheteur | particulier | Mets `societe` si tu achètes en société assujettie à la TVA : TVA d'import déduite, TVA de revente retirée de la marge. |
| Sources | en commentaire dans `vroum_lib/config.py` | Chaque frais y a sa source officielle et sa date, ou la mention « non vérifié ». |
| decote_conduite_droite | 25 % | Hypothèse : un volant à droite se revend moins bien en France. |
| decote_negociation | 0,92 (soit −8 %) | Prix affiché → prix réellement payé. Attention : c'est un multiplicateur (écris `0.92`, pas `0.08`), alors que `decote_conduite_droite` s'écrit `0.25`. |
| prix_min_eur | 1 500 € | Une annonce moins chère est ignorée à l'import. |
| frais_homologation_eur | 250 € | Certificat de conformité pour un import de moins de 30 ans (non vérifié, prix fixé par le constructeur). |
| adaptation_conduite_droite_eur | 300 € | Phares et compteur d'un volant à droite (non vérifié). |
| Voiture modifiée | −25 % à la revente | Les collectionneurs veulent l'origine. Valeur écrite dans `vroum_lib/score.py`, pas dans `config.json`. |
| provision_eur | par modèle (1 500 à 6 000 €) | Augmentée si l'annonce parle de rouille (+1 000), d'accident (+1 000), de joint de culasse (+1 500), de voiture non roulante (+3 000), d'un contrôle technique défavorable (+600), ou si le MOT relève de la rouille (+1 000). |
| comparables_min | 4 | En dessous, la revente vient du repère calé sur les ventes réelles (`data/ventes/`, médiane des ventes conclues du modèle) et la confiance est faible : score d'opportunité plafonné à 70, et à 59 si le repère est « fragile » (moins de 5 ventes, ventes britanniques ou versions mélangées), donc jamais « À creuser » sur ce seul repère. |

Toutes les clés sont dans `config.example.json` ; `vroum_lib/config.py` donne pour chacune sa valeur par défaut et sa source. Le taux livre/euro est mis à jour chaque jour depuis la BCE quand c'est possible ; sinon l'outil prend sans le dire le taux de la configuration.

## Fichiers
- `vroum.py` : les commandes (`ebay`, `quotidien`, `classicdriver`, `import`, `score`, `top`, `mot`, `serve`, `modeles`, `dossier`) ; `python vroum.py --help` les décrit. Collecte Classic Driver depuis le PC : `docs/collecte-pc.md`.
- `data/modeles.json` : les 84 fiches fiabilité (modifiables). Chaque fiche cite 2 à 4 guides d'achat lus (détail affirmation par affirmation dans `amelioration/fiches-sources/`) ; à confirmer auprès du club du modèle avant un gros achat. `tests/titres_modeles.json` rejoue 700 titres d'annonces et plus sur la détection.
- `vroum_lib/` : extraction (`extract.py`), import (`importers.py`), signaux (`signaux.py`), score et coût rendu (`score.py`), réglages et barèmes (`config.py`), repères tirés des ventes réelles (`ventes.py`), sites et coûts espagnols (`espagne.py`), règles du site (`offres.py`), façons de ramener une voiture, coût, risque et conseil prix/sécurité (`rapatriement.py`), ordre de traitement des annonces du tableau de bord (`priorite.py`), préférences de recherche réglables : budget, années, pays, modèles, kilométrage, marge (`preferences.py`, fichier `data/preferences.json`), accueil du tableau de bord : meilleure offre selon `profil_cible`, acheteur le plus compatible, prix par modèle (`accueil.py`), assistant papiers et loi : démarches par étape, origine et statut, chacune avec sa source officielle (`papiers.py`, fichier `data/papiers.json`, rubrique 05 et fiche de `site/gestion.html`), vérification du dossier papiers d'un véhicule, privée, sur le PC (`dossier.py`, onglet `/dossier` du serveur local), lots des ventes aux enchères à venir et enchère max (`encheres.py`, onglet `site/encheres.html`), passe du jour (`quotidien.py`), nouvelles voitures intéressantes annoncées après chaque relevé (`nouveautes.py`, `scripts/nouvelles_offres.py`, workflow « Nouvelles voitures »), eBay (`ebay.py`), API publique Classic Driver (`classicdriver.py`), MOT (`mot.py`), base (`db.py`), serveur local (`server.py`).
- `data/ventes/` : 276 ventes conclues qui calent la revente (`README.md` du dossier pour la méthode et les limites).
- `docs/baremes-import.md` : d'où vient chaque frais d'import (source officielle et date, ou « non vérifié »).
- `web/` : tableau de bord, marque-page.
- `vroum.db` : ta base (SQLite, créée au premier lancement). Export CSV depuis le tableau de bord.
- `tests/` : `python -m unittest discover -s tests` (toute la suite, environ 1 seconde, sans réseau).

## Limites honnêtes
- La marge est une estimation : elle s'améliore avec le nombre d'annonces en base (plus de comparables).
- Les signaux d'alerte viennent du texte : une annonce propre peut cacher une voiture pourrie. Toujours : historique officiel, inspection sur pont, test de compression pour les moteurs à risque (rotatif, V8 Nikasil…).
- Ce n'est pas un conseil fiscal : vérifie les taxes avec la douane avant un import.

## Site privé « Meilleures offres » (`site/`)

Page autonome (un seul `index.html`, photos intégrées) qui classe les annonces à moins de 9 000 € par bénéfice possible face au marché français, avec les étapes d'import et un verdict « l'import couvre / ne couvre pas ».

- `site/listings.jsonl` : annonces relevées à la main (Car & Classic, 10/12/2026), une par ligne.
- `site/data_v2.json` : relevé précédent, repris pour les annonces sous 9 000 €.
- `site/photos/` : vignettes 320×180 recadrées depuis les pages de recherche.
- `site/build.py` : régénère `site/data.json` et `site/index.html` depuis `site/page.html`. Il ne contient aucun chiffre : le calcul passe par `vroum_lib` (`offres.py` pour les règles du site, `score.py` pour le coût rendu, la configuration pour les taux et les frais, `data/modeles.json` pour les repères de prix, provisions et textes). Le site et `vroum.py score` donnent donc le même coût rendu, hors provision que le site affiche à part.
- Une annonce dont le modèle n'a pas de fiche, ou sans année, est écartée avec un message au lieu de faire planter la génération.

```
python3 site/build.py              # taux GBP du jour (BCE), comme vroum.py
python3 site/build.py --hors-ligne # taux de la configuration
```

### Tableau de bord (`site/tableau.py`, `site/gestion.py`)
- `python3 site/tableau.py` écrit `site/tableau.html`, « Annonces à appeler » : les annonces dans l'ordre où les traiter (règles dans `vroum_lib/priorite.py`), le risque à côté de chaque bénéfice, le prix d'achat maximum et ce qui a bougé entre deux relevés.
- `python3 site/gestion.py` écrit `site/gestion.html`, « Gestion » : suivi de chaque voiture par étape, dépenses réelles, vente, journal, comptes et solde entre associés. La page publiée ne contient aucune donnée de gestion : tout est saisi dans le navigateur et y reste ; « Exporter » et « Importer » servent à sauvegarder et à partager avec son associé. Calculs dans `site/gestion.js`, testés par `node tests/gestion_test.js` (lancé par `tests/test_gestion.py` quand node est installé).
- `python3 site/encheres.py` écrit `site/encheres.html`, « Enchères » : lots à venir des ventes britanniques (`site/encheres.jsonl`, relevés à la main sur le site de chaque maison, sans API), date de vente, estimation, revente en France et enchère max (le prix maximum de « À appeler », prime acheteur comprise).
- Besoins, sources et plan par lots : `docs/tableau-de-bord/carte-des-besoins.md`, `plans/tableau-de-bord.md`.

Repères de prix en France (exemplaire sain, volant à gauche), dans cet ordre : repère calculé sur les ventes conclues de `data/ventes/` s'il n'est pas fragile, sinon champ `repere_fr` de la fiche (`data/modeles.json`, prix français relevé à la main, avec sa source), sinon repère de ventes fragile. Les valeurs sans source sont marquées comme estimations. La date affichée vient du champ `releve` des annonces de `site/listings.jsonl`.

Relevé brut du 10/12/2026 : `data/releves/carandclassic_2026-12-10.csv`.

### Onglet « Acheteurs »
`python3 site/build.py && python3 site/acheteurs.py` ajoute l'onglet « Acheteurs » à `site/index.html` : des demandes publiques de recherche de l'année (`site/acheteurs.jsonl`, un lien vers le post, jamais de nom ni de coordonnées) rapprochées des voitures de `site/data.json`. Sans ce second script, l'onglet reste caché.

### Publication
`.github/workflows/pages.yml` publie `index.html` sur GitHub Pages à chaque fusion sur `main` qui touche le site, `vroum_lib/` ou `data/`. Une page GitHub Pages est **publique** pour qui a l'adresse, même si le dépôt est privé. Les vignettes des annonces sont publiées (variable de dépôt `PAGES_PHOTOS = 0` pour les retirer). Avant l'envoi, `site/verifier_public.py` contrôle que le dossier publié ne contient que ce qui est prévu. Mise en route (une fois, par fye) : Settings > Pages > Source : « GitHub Actions ». Détail : `docs/publication.md`.

`site/build.py` réécrit `site/index.html` et `site/data.json`, qui sont versionnés : committe-les avec le changement qui les a produits.

## Travailler sur le projet (toi ou ton Claude)
| Tu cherches | Va voir |
|---|---|
| Les règles du projet : ton, autonomie, axes de qualité, règles du métier | `CLAUDE.md` |
| Le plan du dépôt et la mise en route d'une machine | `PROJET.md` |
| Qui fait quoi, comment prendre une tâche, la fusion automatique | `COORDINATION.md` |
| Où en est chaque aspect et sa tâche GitHub | `amelioration/aspects.md` (carte du chef de projet ; l'état à jour est dans les tâches GitHub) |
| Ce qui a été essayé, ce qui a raté, les règles qui en sortent | `amelioration/journal.md`, `coffre/regles/` |
| Les meilleures affaires de la semaine | `outputs/top-hebdo/` |
| Les annonces passées au crible des risques | `coffre/resultats/risques/` |
| Les options et prix de rapatriement (Royaume-Uni, Espagne) | `docs/logistique/` |
| D'où vient chaque frais d'import | `docs/baremes-import.md` |
| Comment la page est publiée et ce qui part en ligne | `docs/publication.md` |

Avant de dire qu'un changement est fini : `python -m unittest discover -s tests`. `tests/test_doc.py` vérifie que ce README cite bien les commandes, les modules et le nombre de fiches qui existent : s'il échoue, corrige le README, pas le test.
