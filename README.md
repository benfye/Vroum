# Vroum : base d'annonces youngtimers années 90 (France, Royaume-Uni, Espagne)

Trouver les youngtimers (Honda Prelude, Mercedes 190, BMW E30, MX-5, 205 GTI…) au meilleur prix pour les revendre à des collectionneurs, et écarter les annonces douteuses.

Pour chaque annonce, l'outil calcule :
- le **coût rendu en France** : prix, transport, taxes d'import, carte grise (et attestation FFVE), adaptation des phares si volant à droite, provision de remise en état ;
- la **revente estimée** : médiane des annonces comparables (même modèle, même version, conduite à gauche), moins la négociation, ajustée du kilométrage ;
- la **marge estimée**, un **score d'opportunité** (0-100) et un **score de risque** (0-100) ;
- un **verdict** : À creuser, Neutre, Trop cher, Prudence, Écarter ;
- les **signaux d'alerte** (arnaque, épave, papiers, compteur, rouille, modification, prix trop beau…) et les **points rassurants** (factures, première main, CT récent…) ;
- la **fiche fiabilité** du modèle (30 modèles) : problèmes connus, zones de rouille, points à vérifier à la visite.

## Installation (5 minutes)
Il faut seulement Python 3.9 ou plus (python.org). Aucune autre installation.

```
cd vroum
copy config.example.json config.json      (Mac/Linux : cp config.example.json config.json)
python vroum.py serve
```
Puis ouvre http://127.0.0.1:8765 dans ton navigateur.

Essai avec des annonces d'exemple (fictives) : `python vroum.py import exemples/annonces_exemple.csv`

## D'où viennent les annonces (et ce qui est autorisé)

| Source | Comment | Pourquoi |
|---|---|---|
| eBay France, UK, Espagne | **Automatique** : `python vroum.py ebay` | API officielle eBay, gratuite. |
| leboncoin, La Centrale, AutoScout24, Autotrader, Car & Classic, Wallapop, coches.net, Milanuncios… | **En un clic** avec le marque-page « + Vroum » (onglet Ajouter) | Ces sites interdisent la copie automatique de leurs annonces. leboncoin a fait condamner un site qui le faisait (cour d'appel de Paris, 2 février 2021, droit des bases de données). Tu ouvres toi-même l'annonce, le marque-page lit la page que tu regardes et l'envoie à ta base. |
| Espagne : coches.net, Milanuncios, Wallapop, AutoScout24.es, coches.com, motor.es, Autocasión | **En un clic** avec le même marque-page | Vroum lit le prix comptant (« Contado », jamais le prix financé ni le prix neuf), l'année, les kilomètres, la province et le type de vendeur. Sur une page de liste, il refuse et te demande d'ouvrir la fiche. Aucune collecte automatique : les conditions de ces sites l'interdisent (celles de Wallapop sont les plus larges, elles visent aussi l'extraction ponctuelle par un outil). Si tu as installé le marque-page avant le 10/12/2026, réinstalle-le depuis l'onglet Ajouter. |
| N'importe quelle annonce | Onglet **Ajouter** (copier-coller) ou fichier CSV (`python vroum.py import fichier.csv`) | Colonnes : url, titre, prix, devise, pays, annee, km, description |

Astuce : crée des **alertes e-mail** sur leboncoin, La Centrale et Car & Classic avec les liens de l'onglet **Recherches** ; quand une alerte arrive, ouvre l'annonce et clique sur « + Vroum ».

### Brancher eBay (gratuit, 10 minutes)
1. Crée un compte sur https://developer.ebay.com et une application (« Production keyset »).
2. Copie l'App ID (client_id) et le Cert ID (client_secret) dans `config.json`, section `ebay`.
3. `python vroum.py ebay` (ou `python vroum.py ebay --modele honda-prelude mercedes-190`). Tu peux le lancer chaque matin avec le planificateur de tâches de Windows ou cron.

### Vérifier l'historique officiel d'une voiture
- **Royaume-Uni** : l'historique MOT (contrôle technique anglais) donne le kilométrage à chaque contrôle, les défauts et la rouille relevés. Gratuit en ligne sur https://www.gov.uk/check-mot-history, ou automatique dans Vroum après inscription gratuite à l'API DVSA (https://documentation.history.mot.api.gov.uk/mot-history-api/register) : mets les identifiants reçus par e-mail dans `config.json`, section `dvsa`, puis bouton « Vérifier le MOT » sur l'annonce ou `python vroum.py mot AB12CDE --annonce 12`. Vroum signale un compteur qui recule, un kilométrage annoncé inférieur au dernier contrôle, la rouille récurrente et les défauts dangereux.
- **France** : HistoVec (https://histovec.interieur.gouv.fr), avec le code que le vendeur te transmet : propriétaires, sinistres, gages, kilométrage relevé au CT.
- **Espagne** : « Informe de vehículo » de la DGT par immatriculation. Le rapport réduit est gratuit (blocages), le rapport complet coûte 8,67 € (historique des ITV, kilométrage relevé, charges, reserva de dominio). Il se demande avec un identifiant espagnol (Cl@ve) : demande-le au vendeur avant tout acompte.

## Les règles de calcul (à ajuster dans config.json)
| Réglage | Défaut | Commentaire |
|---|---|---|
| transport_eur | FR 250, ES 900, GB 1 200, autre 1 500 | Remplace par tes devis réels. |
| espagne.transport_zone_eur | nord-est 775, nord 775, centre 875, sud 1 075, nord-ouest 1 075, Baléares 1 375, Canaries 2 475 | Milieux de fourchettes publiées par des transporteurs (2025-2026), non officiel. Sud, nord et nord-ouest : sans devis publié, non vérifié. Province inconnue : forfait `transport_eur.ES`. |
| espagne.controle_technique_fr_eur | 80 | Compté sauf si l'annonce prouve une ITV de moins de 6 mois (un contrôle fait dans l'UE de moins de 6 mois est accepté : service-public.gouv.fr F16539). Prix : médiane prix-ct.com, non officiel. |
| espagne.informe_dgt_eur | 8,67 | Rapport complet DGT, taxe 4.1 de 2026 (sede.dgt.gob.es). La radiation pour export (baja) est gratuite après 15 ans d'immatriculation espagnole. |
| espagne.canaries_tva_import | 20 % | Canaries hors territoire TVA de l'UE (douane.gouv.fr). Le taux collection de 5,5 % n'est pas vérifié pour cette provenance, donc pas appliqué. |
| garder_captures | false | À `true`, chaque clic sur « + Vroum » est aussi enregistré dans `captures/` (hors dépôt) pour en faire une page de test. |
| Taxes UK → France | 5,5 % si 30 ans ou plus et d'origine ; sinon 10 % de droits + 20 % de TVA | Statut collection : certificat 846A en douane + attestation FFVE (75 €). |
| decote_conduite_droite | 25 % | Hypothèse : un volant à droite se revend moins bien en France. |
| decote_negociation | 8 % | Prix affiché → prix réellement payé. |
| Voiture modifiée | −25 % à la revente | Les collectionneurs veulent l'origine. |
| provision_eur | par modèle (1 500 à 6 000 €) | Augmentée si l'annonce parle de rouille (+1 000), d'accident (+1 000), de joint de culasse (+1 500), de voiture non roulante (+3 000). |
| comparables_min | 4 | En dessous, la revente vient du repère de la fiche modèle et la confiance est faible (score d'opportunité plafonné à 70). |

Le taux livre/euro est mis à jour chaque jour depuis la BCE quand c'est possible.

## Fichiers
- `vroum.py` : les commandes (`ebay`, `import`, `score`, `top`, `mot`, `serve`, `modeles`).
- `data/modeles.json` : les 30 fiches fiabilité (modifiables). Les lignes « sources » sont vérifiées ; le reste est une synthèse à confirmer auprès du club du modèle avant un gros achat.
- `vroum_lib/` : extraction, signaux, score, eBay, MOT, serveur local.
- `web/` : tableau de bord, marque-page.
- `vroum.db` : ta base (SQLite, créée au premier lancement). Export CSV depuis le tableau de bord.
- `tests/` : `python -m unittest tests/test_vroum.py`.

## Limites honnêtes
- La marge est une estimation : elle s'améliore avec le nombre d'annonces en base (plus de comparables).
- Les signaux d'alerte viennent du texte : une annonce propre peut cacher une voiture pourrie. Toujours : historique officiel, inspection sur pont, test de compression pour les moteurs à risque (rotatif, V8 Nikasil…).
- Ce n'est pas un conseil fiscal : vérifie les taxes avec la douane avant un import.

## Site privé « Meilleures offres » (`site/`)

Page autonome (un seul `index.html`, photos intégrées) qui classe les annonces à moins de 9 000 € par bénéfice possible face au marché français, avec les étapes d'import et un verdict « l'import couvre / ne couvre pas ».

- `site/listings.jsonl` : annonces relevées à la main (Car & Classic, 10/12/2026), une par ligne.
- `site/data_v2.json` : relevé précédent, repris pour les annonces sous 9 000 €.
- `site/photos/` : vignettes 320×180 recadrées depuis les pages de recherche.
- `site/build.py` : calcule prix rendu, bénéfice, étapes d'import et réserve de travaux, puis régénère `site/data.json` et `site/index.html` depuis `site/page.html`.

```
python3 site/build.py
```

Repères de prix en France (exemplaire sain, volant à gauche) et sources : en tête de `site/build.py` (`MARCHE`). Les valeurs sans source sont marquées comme estimations.

Relevé brut du 10/12/2026 : `data/releves/carandclassic_2026-12-10.csv`.
