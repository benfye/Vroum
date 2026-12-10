# Vroum : base d'annonces youngtimers années 90 (France, Royaume-Uni, Espagne)

Trouver les youngtimers (Honda Prelude, Mercedes 190, BMW E30, MX-5, 205 GTI…) au meilleur prix pour les revendre à des collectionneurs, et écarter les annonces douteuses.

Pour chaque annonce, l'outil calcule :
- le **coût rendu en France** : prix, transport, taxes d'import, carte grise (et attestation FFVE), adaptation des phares si volant à droite, provision de remise en état ;
- la **revente estimée** : médiane des annonces comparables (même modèle, même version, conduite à gauche), moins la négociation, ajustée du kilométrage ;
- la **marge estimée**, un **score d'opportunité** (0-100) et un **score de risque** (0-100) ;
- un **verdict** : À creuser, Neutre, Trop cher, Prudence, Écarter ;
- les **signaux d'alerte** (arnaque, épave, papiers, compteur, rouille, modification, prix trop beau…) et les **points rassurants** (factures, première main, CT récent…) ;
- la **fiche fiabilité** du modèle (36 modèles) : problèmes connus, zones de rouille, points à vérifier à la visite.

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
| N'importe quelle annonce | Onglet **Ajouter** (copier-coller) ou fichier CSV (`python vroum.py import fichier.csv`) | Colonnes : url, titre, prix, devise, pays, annee, km, description |

Astuce : crée des **alertes e-mail** sur leboncoin, La Centrale et Car & Classic avec les liens de l'onglet **Recherches** ; quand une alerte arrive, ouvre l'annonce et clique sur « + Vroum ».

### Brancher eBay (gratuit, 10 minutes)
1. Crée un compte sur https://developer.ebay.com et une application (« Production keyset »).
2. Copie l'App ID (client_id) et le Cert ID (client_secret) dans `config.json`, section `ebay`.
3. `python vroum.py ebay` (ou `python vroum.py ebay --modele honda-prelude mercedes-190`). Tu peux le lancer chaque matin avec le planificateur de tâches de Windows ou cron.

### La passe du jour
`python vroum.py quotidien` fait tout d'un coup : importe les CSV déposés dans `data/releves/`, interroge eBay si les clés sont là, note tout, puis écrit `rapports/AAAA-MM-JJ.md`.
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
- **Espagne** : « Informe de vehículo » de la DGT (payant, par immatriculation).

## Les règles de calcul (à ajuster dans config.json)
| Réglage | Défaut | Commentaire |
|---|---|---|
| transport_eur | FR 250, ES 900, GB 1 200, autre 1 500 | Remplace par tes devis réels. |
| Taxes UK → France | 5,5 % si 30 ans ou plus et d'origine ; sinon 10 % de droits + 20 % de TVA | Statut collection : certificat 846A en douane + attestation FFVE (75 €). |
| decote_conduite_droite | 25 % | Hypothèse : un volant à droite se revend moins bien en France. |
| decote_negociation | 8 % | Prix affiché → prix réellement payé. |
| Voiture modifiée | −25 % à la revente | Les collectionneurs veulent l'origine. |
| provision_eur | par modèle (1 500 à 6 000 €) | Augmentée si l'annonce parle de rouille (+1 000), d'accident (+1 000), de joint de culasse (+1 500), de voiture non roulante (+3 000). |
| comparables_min | 4 | En dessous, la revente vient du repère de la fiche modèle et la confiance est faible (score d'opportunité plafonné à 70). |

Le taux livre/euro est mis à jour chaque jour depuis la BCE quand c'est possible.

## Fichiers
- `vroum.py` : les commandes (`ebay`, `import`, `score`, `top`, `mot`, `serve`, `modeles`).
- `data/modeles.json` : les 36 fiches fiabilité (modifiables ; les 6 fiches reprises du site sont à compléter avec un guide d'achat). Les lignes « sources » sont vérifiées ; le reste est une synthèse à confirmer auprès du club du modèle avant un gros achat.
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
- `site/build.py` : régénère `site/data.json` et `site/index.html` depuis `site/page.html`. Il ne contient aucun chiffre : le calcul passe par `vroum_lib` (`offres.py` pour les règles du site, `score.py` pour le coût rendu, la configuration pour les taux et les frais, `data/modeles.json` pour les repères de prix, provisions et textes). Le site et `vroum.py score` donnent donc le même coût rendu, hors provision que le site affiche à part.
- Une annonce dont le modèle n'a pas de fiche, ou sans année, est écartée avec un message au lieu de faire planter la génération.

```
python3 site/build.py              # taux GBP du jour (BCE), comme vroum.py
python3 site/build.py --hors-ligne # taux de la configuration
```

Repères de prix en France (exemplaire sain, volant à gauche) et sources : champ `repere_fr` des fiches de `data/modeles.json`. Les valeurs sans source sont marquées comme estimations. La date affichée vient du champ `releve` des annonces de `site/listings.jsonl`.

Relevé brut du 10/12/2026 : `data/releves/carandclassic_2026-12-10.csv`.
