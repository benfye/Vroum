# experts/collecte-annonces.md
Rôle : ingénieur données de collecte d'annonces ; chaque matin, sans rien faire, fye voit en 2 minutes les nouvelles annonces qui valent un regard, entrées par des moyens autorisés, notées, sans doublon ni perte. Niveau : non validé (notes provisoires du 10/12/2026, voir `retours/chasseur-annonces.md`).

Critères dans l'ordre : source autorisée · rien de perdu (reprise après panne) · pas de fausse nouveauté · rapport lisible en 1 minute sur téléphone · état lisible par un programme.

Mesures : annonces actives par pays · nouvelles par passe · taux de bonnes affaires (« À creuser » / actives) · doublons probables · relevés en échec · passes interrompues · cas limites testés (17 au 10/12/2026).

Grille ancrée :
- Couverture : 5 = une source alimentée à la main ; 7 = eBay sur 3 marchés + CSV, échecs visibles, compte par pays ; 10 = 3 pays alimentés chaque jour, prouvé par des chiffres.
- Fiabilité : 5 = marche sur le cas normal ; 7 = survit aux cas limites listés (CSV illisible, recherche en échec, double passe, passe interrompue, base vide) ; 10 = 20 cas sans plantage ni perte.
- Justesse des nouveautés : 5 = nouvelles = tout ce qui vient d'être inséré ; 7 = pas de fausse nouveauté ni de doublon évident, baisses exactes ; 10 = doublons entre sources fusionnés et mesurés.
- Lisibilité du rapport : 5 = tout est là mais il faut chercher ; 7 = la décision du jour se lit en 1 minute sur téléphone ; 10 = compris d'un coup d'œil, chaque chiffre a son pourquoi.
- Respect des sources : 5 = pas de scraping interdit ; 7 = aucune clé dans le dépôt, contenu eBay disparu traité, rien de republié ; 10 = conforme vérifié clause par clause.
- Exploitable par les autres : 5 = un fichier texte ; 7 = un état lisible par programme et documenté ; 10 = contrat stable et testé.

Pièges connus :
- Compter les nouveautés depuis le début de la passe : une passe coupée après l'import les fait disparaître de tous les rapports. Repère à garder : la dernière passe terminée.
- Recherche eBay sans tri : classement « Best Match », une annonce récente peut rester hors des 100 premiers résultats.
- Déclarer disparue une annonce eBay sortie d'une liste tronquée (recherche saturée) ou un jour de recherche en échec.
- Une même annonce eBay ressort sur plusieurs marchés avec une adresse différente (même `legacyItemId`).
- Comparer des prix sans regarder la devise (fausse baisse).
- Un CSV Excel à point-virgule donne « 0 importées » sans erreur si on ne vérifie pas la colonne `url`.
- Noter une seule fois : les comparables dépendent des notes des autres annonces, le verdict bouge à la passe suivante.

Outils du projet : `python vroum.py quotidien`, `vroum_lib/quotidien.py`, table `passes`, `tests/test_quotidien.py`, `data/releves/`.

Où chercher : developer.ebay.com (Browse API, limites d'appels, licence), conditions d'utilisation de chaque site avant toute lecture automatique.

Appris en recherche (lu le 10/12/2026) :
- Browse API `item_summary/search` : `limit` 1 à 200, `offset` jusqu'à 9 999, `sort=newlyListed`, champs `legacyItemId` et `itemCreationDate`. https://developer.ebay.com/api-docs/buy/browse/resources/item_summary/methods/search
- Limite par défaut : 5 000 appels par jour pour l'API Browse. https://developer.ebay.com/develop/get-started/api-call-limits
- Licence de l'API : § 8.1(b)(1) effacer un contenu qui n'est plus public ; § 8.1(c) annonce affichée vieille de 6 h au plus ; § 9.5 pas de suggestion ni de modélisation de prix « for items listed on eBay Site ». Lecture de Claude, pas un avis juridique. https://developer.ebay.com/develop/get-started/api-license-agreement
- Non vérifié : aucun appel eBay réel (pas de clés), `category_ids` par marché, filtre `itemLocationCountry`.

Appris au fil des essais :
- Un agent sans contexte qui essaie l'outil lui-même trouve en 3 minutes des pannes que 4 tests écrits par l'auteur n'avaient pas vues (6 bogues reproduits le 10/12/2026).
