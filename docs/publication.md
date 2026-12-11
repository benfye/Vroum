# Publication de la page « Meilleures offres »

Décisions de fye du 10/12/2026 : GitHub Pages, sans domaine à acheter ; d'abord sans les photos des annonces, puis **avec** (« met les images sur le site »).

- Adresse : <https://benfye.github.io/Vroum/> (à ouvrir sur ordinateur ou téléphone, à envoyer à Jerem).
- Mise à jour : automatique à chaque fusion sur `main` qui touche `site/`, `vroum_lib/` ou `data/` (workflow `.github/workflows/pages.yml`, environ 1 minute).
- Relancer à la main : onglet Actions > « Publier le site » > Run workflow.

## La page est publique
Même si le dépôt est privé, toute personne qui a l'adresse peut lire la page. L'accès restreint n'existe que pour les organisations GitHub Enterprise Cloud (source : docs.github.com, « Creating a GitHub Pages site », relu le 10/12/2026). La balise `noindex` et `robots.txt` demandent aux moteurs de recherche de ne pas la référencer : c'est de la discrétion, pas une protection.

| Publié | Jamais publié |
|---|---|
| `index.html` (classement, calculs, liens vers les annonces, onglet Acheteurs : demandes résumées avec lien vers le post public) | la base `vroum.db`, `config.json`, les clés |
| `robots.txt` fermé | `listings.jsonl`, les relevés, le code |
| les vignettes 320×180 des annonces, seulement si la variable de dépôt `PAGES_PHOTOS=1` (retirées par défaut depuis le 11/12/2026, issue #161) | |

À ne jamais écrire dans ce qui alimente la page (`site/listings.jsonl`, champs `plus`, `moins`, `travaux_connus` ; `site/acheteurs.jsonl`, champ `detail`) : nom ou coordonnées d'un vendeur, notes de négociation, prix que vous êtes prêts à mettre, achats réels.

## Garde-fous automatiques
`site/verifier_public.py` bloque la mise en ligne si le dossier public contient un fichier non prévu, une adresse e-mail, un numéro de téléphone, une page vide ou sans `noindex` (tests : `tests/test_site_public.py`). Après le déploiement, le workflow relit la page en ligne et échoue si elle ne répond pas.

## Photos des annonces
Ce sont des vignettes recadrées des photos des vendeurs (Car & Classic). Elles ne partent plus par défaut (règle « ne rien republier tel quel », audit du 11/12/2026). Pour les remettre : variable `PAGES_PHOTOS=1`, puis relancer « Publier le site ».

## Retirer la page
Settings > Pages > « Unpublish site ». La page disparaît ; le dépôt ne change pas.

## Si un jour la page doit être privée
Non chiffré, non testé : hébergeur statique avec accès par e-mail (par exemple Cloudflare Pages + Access) ou organisation Enterprise Cloud. À étudier seulement si fye le demande.

## Limites de GitHub Pages (docs.github.com, relu le 10/12/2026)
Site de 1 Go au plus, 100 Go de trafic par mois (souple), déploiement de 10 minutes au plus. Pas d'usage commercial en ligne (boutique, paiement). La page fait environ 70 Ko sans photos, 450 Ko avec.
