# Vidéo « Pourquoi j'ai arrêté Supabase » (clic.droit_, Instagram, vue le 12/12/2026)

Lien : https://www.instagram.com/reel/DgumSiOoiSQ/ · environ 40 s · légende : « Commente STACK pour le skill ».
Retranscription du texte à l'écran (sous-titres mot à mot et schémas), relevée image par image sans le son.
Les temps sont approximatifs (± 1 s). [?] = mot pas lisible sur les images relevées.

| Temps | Texte à l'écran | Ce que montre le schéma |
|---|---|---|
| 0-2 s | « Si tu codes une app » | Avatar dessiné au centre. |
| 2-5 s | « [?] ta base de données. » | « Ton site » → flèche → « Ta base » (logo Supabase). |
| 5-7 s | « n'importe qui peut la lire. » | Sous « Ton site », une clé `sb_publishable_…` ; sous « Ta base », « Lisible par tous ». |
| 7-9 s | « Ce qui protège tes données » | Même schéma. |
| 9-11 s | « c'est une règle à écrire » | Apparaissent quatre tables : Comptes, Projets, Paiements, Messages, puis l'étiquette « RLS ». |
| 11-13 s | « Une seule table oubliée » | Les tables prennent un cadenas, sauf « Paiements ». |
| 13-15 s | « et elle est ouverte à tout le monde. » | Fond noir, « Paiements » cadenas ouvert, badge « OUVERTE ». |
| 15-17 s | « Et en gratuit » | Carte « Chez Supabase » : Tes utilisateurs, Ta connexion, Tes fichiers. |
| 17-19 s | « t'as deux projets » | « Projet 1 — Gratuit », « Projet 2 — Gratuit ». |
| 19-21 s | « qui se mettent en [pause] au bout de [?] » | Les deux projets passent « En pause ». |
| 21-23 s | « Si tu veux partir, bon [courage] » | Gros cadenas sur la carte Supabase, badge « Pour plus : payant ». |
| 23-26 s | « Ma méthode. La base de données c'est [Cloudflare D1] » | Carte « Ta base — Cloudflare D1 » (logo Cloudflare). |
| 26-28 s | « la connexion c'est Better Auth » | Carte « BETTER-AUTH. — La connexion ». |
| 28-30 s | « c'est gratuit et tes utilisateurs [restent chez toi] » | Badge « Gratuit » ; schéma « Ton serveur → Ta base (Cloudflare D1, + tes comptes) ». |
| 30-34 s | « [Je demande à Claude] un projet TanStack Start sur Cloudflare avec D1 et Better Auth » | Fenêtre « Claude » où se tape : « Un projet TanStack Start sur Cloudflare, avec D1 et Better Auth. » |
| 34-38 s | « Quelques minutes plus tard, j'ai la base de données, la connexion, et c'est en ligne. » | Liste cochée : Base de données ✓, Connexion ✓, En ligne ✓. |
| 38-40 s | « Et si [tu veux le skill, commente STACK] » | Fin. |

## Ce qu'il en dit, en clair
1. Avec Supabase, la clé de la base est dans le code du site : la sécurité tient à des règles (RLS) à écrire table par table. Une oubliée, et ses données sont publiques.
2. L'offre gratuite de Supabase : deux projets, mis en pause s'ils ne servent pas ; plus = payant ; difficile d'en sortir.
3. Sa méthode : Cloudflare D1 (base), Better Auth (connexion), le tout gratuit sur Cloudflare, créé en demandant à Claude un projet TanStack Start.

## Ce qu'on en retient pour Vroum (choix du 12/12, issue #173)
- Vroum n'a pas de Supabase ni de base en ligne : aucune clé n'est publiée (vérifié le 12/12).
- On prend **Cloudflare** comme dans la vidéo : Pages pour l'hébergement, **D1** pour le suivi partagé de Gestion.
- Pour la connexion, **Cloudflare Access** plutôt que Better Auth : seulement deux utilisateurs, rien à coder ni à maintenir, et la page n'est même pas servie sans connexion (Better Auth protège les données mais laisse la page publique).
- Pas de TanStack Start : le site reste généré en Python (une seule source des chiffres, `vroum_lib`).
