# Accès protégé (Gestion, Dossiers) puis suivi partagé

Audit du 11/12/2026, points 22 et 23 validés par jérém (issue #173). Rien n'est branché : il faut d'abord un compte et l'accord de fye.

## Le problème
GitHub Pages est public pour qui a l'adresse, même avec un dépôt privé ; la balise noindex n'empêche que le référencement. Gestion et Dossiers (« réservé à fye et Jerem ») sont donc ouverts à tous. Le suivi de Gestion vit dans le navigateur de chacun (localStorage) et passe par un fichier qu'on s'échange.

## Proposition
1. **Hébergement** : publier `_site/` (le même dossier que celui de GitHub Pages) sur **Cloudflare Pages**, depuis le workflow « Publier le site ».
2. **Accès** : une application **Cloudflare Access** (Zero Trust) devant l'adresse `*.pages.dev`. Connexion par code reçu par mail (« one-time PIN »), réservée aux deux adresses de fye et jérém. L'offre gratuite de Zero Trust couvre de petites équipes (plafond d'utilisateurs à vérifier sur la page des tarifs le jour de l'inscription).
3. **Adresse publique** : GitHub Pages ne garde que la page Offres (et Acheteurs), ou rien du tout. À trancher par fye.
4. **Suivi partagé (point 23, après 1 et 2)** : une petite fonction Cloudflare Pages (`functions/suivi.js`) qui lit et écrit le suivi de Gestion dans un espace **Workers KV**. Elle n'est joignable qu'à travers Access. Gestion garde le localStorage comme copie de secours, et l'export de fichier reste.

## Choix du 12/12 (vidéo vue par jérém)
La vidéo compare Supabase (clé de base dans la page, projets mis en pause en gratuit) et Cloudflare (D1 + Better Auth). Pour Vroum : **Cloudflare Pages + Access**. Gratuit, rien à coder pour la connexion, aucune base exposée. D1 remplacera KV pour le suivi partagé (point 4). Better Auth et TanStack Start écartés : pas de comptes publics à gérer, site généré en Python.

## Mise en route (une fois, 10 minutes)
1. Créer un compte Cloudflare gratuit, puis Workers & Pages > Créer > Pages > « Envoi direct » : projet `vroum` (adresse `https://vroum.pages.dev`).
2. Zero Trust > Access > Applications > Self-hosted : domaine `vroum.pages.dev` (et `*.vroum.pages.dev`), règle « Emails » avec les adresses de fye et jérém, connexion par code à usage unique.
3. Mon profil > Jetons d'API : jeton « Cloudflare Pages : modifier ». Dans le dépôt (Settings > Secrets and variables > Actions) : secrets `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, variable `CLOUDFLARE_ADRESSE` = `https://vroum.pages.dev`.
Le workflow « Publier le site » refuse d'envoyer tant que l'adresse ne redirige pas vers la connexion Access.

## Ce qu'il faut de fye (et de jérém)
- [ ] fye : d'accord pour ce montage (nouveau compte, hébergement en plus de GitHub) ?
- [ ] fye : créer un compte Cloudflare (gratuit) et activer Zero Trust (choisir un nom d'équipe).
- [ ] fye : créer un jeton d'API Cloudflare « Pages : modifier » et l'ajouter aux secrets du dépôt : `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
- [ ] fye et jérém : donner l'adresse mail qui recevra le code de connexion (à mettre dans la règle Access, pas dans le dépôt).
- [ ] fye : dire si GitHub Pages reste public pour Offres ou s'il est coupé.

## Ce que Claude fera ensuite (une PR par étape)
1. ✓ (12/12) Étape de déploiement Cloudflare dans `pages.yml`, sautée tant que les secrets manquent, refusée si l'adresse n'est pas derrière Access. Contrôle après déploiement : l'adresse répond 302 vers la connexion Access sans session.
2. Retirer « Envoi activé une fois l'accès protégé » de Dossiers seulement quand l'adresse protégée est vérifiée.
3. Fonction `suivi` + KV, puis Gestion qui synchronise (dernier écrit gagne, date de modification par voiture).

## Sources
- Protéger l'adresse `*.pages.dev` avec Access : [classmethod, Cloudflare Pages et Access](https://dev.classmethod.jp/articles/cloudflare-pages-access/)
- Déploiements d'aperçu et Access : [documentation Cloudflare Pages](https://developers.cloudflare.com/pages/configuration/preview-deployments/)
