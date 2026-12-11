---
name: apple-design
description: Revoir ou améliorer une page du site Vroum (gestion.html, tableau.html, accueil) avec les règles des Human Interface Guidelines d'Apple (hiérarchie, espacement, typo, clarté, retour, accessibilité), sans toucher à la D.A. magazine. Pour un audit d'interface ou une passe de finition, pas pour un calcul.
---

# Règles Apple design (HIG) pour les pages Vroum

Adapté en français du skill public `dickwu/apple-design-skill` (licence MIT, © 2026 Peilin Wu,
lu le 11/12/2026), lui-même tiré des Human Interface Guidelines d'Apple
(https://developer.apple.com/design/human-interface-guidelines/). Les chiffres marqués « HIG » viennent
du fichier `references/tokens.md` de ce skill (vérifié par son auteur le 04/12/2026 sur les pages HIG
du 28/10/2026) ; ceux marqués « Vroum » sont nos propres règles. On garde les principes et les
chiffres ; on laisse de côté ce qui ne vaut que pour iOS ou macOS natif (barre d'onglets système,
Liquid Glass, SF Symbols, Apple Pay). Le site est une page web : seuls les principes et les
fondations (accessibilité, couleur, typo, mise en page, écriture) s'appliquent.

**La D.A. passe avant le style Apple.** Vroum garde son identité « magazine auto 90 »
(`site/theme.css`, `plans/veille-dashboards.md`) : rouge, jaune, bleu, Archivo italique condensé
en capitales, IBM Plex Mono, angles francs, trait encre 2 px, ombre décalée. Apple le dit aussi
(HIG, page « Branding ») : l'identité vit dans la couleur, la typo et quelques moments forts ; les commandes
gardent des tailles, des places et des comportements familiers. On n'ajoute donc ni flou, ni
arrondis, ni police système : on corrige la hiérarchie, les tailles, les contrastes, le retour et
les textes.

## Les 8 principes (premier filtre)

| Principe | Question |
| --- | --- |
| But | À quoi sert cet écran, et la page sert-elle ce but en 5 secondes ? |
| Liberté | Peut-on explorer, sauter une étape, revenir sur une erreur (Annuler) ? |
| Responsabilité | Où vont les données, qui les voit ? (ici : rien ne quitte le navigateur) |
| Familiarité | Mêmes gestes et mêmes formes partout ? |
| Souplesse | Marche à 375 px comme à 1280 px, au clavier, en grand texte, en sombre ? |
| Simplicité | Chaque élément a-t-il gagné sa place ? En retirer un. |
| Soin | Espacements, alignements, mots, chiffres : est-ce fini ? |
| Plaisir | Une émotion juste, pas de la décoration. |

## Les cinq regards, dans l'ordre

### 1. Accessibilité (un défaut = critique)
- Contraste (HIG, Accessibility › Vision) : texte jusqu'à 17 px → 4,5:1 ; texte de 24 px et plus, ou gras de 18,66 px et plus → 3:1.
  Calculer sur les vraies couleurs (clair et sombre), pas à l'œil. Petit texte de couleur : viser 7:1.
- Taille du texte (HIG, Typography) : 11 px minimum partout ; pas de graisse fine sous 15 px.
- Cibles (HIG, Accessibility › Mobility) : 44 × 44 px sur téléphone (minimum 28), 28 × 28 px à la souris (minimum 20). L'écart entre deux
  cibles compte autant que leur taille.
- Jamais la couleur seule pour dire un état : toujours un mot ou un picto avec.
- Tout bouton à picto seul a un nom lisible par un lecteur d'écran (`aria-label`).
- Tout marche au clavier, focus visible.
- Mouvement facultatif : `prefers-reduced-motion` coupe tout ce qui bouge sans perte de sens.

### 2. Hiérarchie et mise en page
- Une seule chose crie par écran ; la valeur clé est le plus gros texte de sa carte.
- Le contenu d'abord : sur téléphone, le premier écran montre déjà ce qui sert (pas 500 px d'en-tête).
- Les commandes importantes au milieu ou en bas de l'écran sur téléphone ; un bouton flottant ne
  cache jamais du texte.
- Grouper, aligner, indenter pour montrer la structure ; préférer dévoiler peu à peu que tout entasser.
- La mise en page suit la place disponible, pas l'appareil ; mêmes fonctions à toutes les largeurs.
- Espacements en multiples de 4 px (4, 8, 12, 16, 20, 24, 32) ; marges de page 16 à 20 px sur téléphone
  (suggestion du skill d'origine : Apple ne donne pas d'échelle d'espacement).

### 3. Typographie et couleur
- Peu de polices, une échelle claire ; la taille et la graisse portent la hiérarchie.
  Échelle de référence iOS, taille par défaut (HIG, Typography › Specifications), en px : 34 grand titre, 28, 22, 20 titres, 17 corps, 15 sous-titre, 13 note,
  12 et 11 légende. Vroum : titres condensés italiques, texte, étiquettes mono (3 voix).
- Une couleur = un sens (Vroum : rouge action ou alerte, vert argent gagné, bleu information,
  jaune mise en avant). Vérifier le thème sombre.
- Chiffres : même format partout (`2 334 €`, espace insécable, vrai signe moins `−`), chasse fixe
  dans les colonnes.

### 4. Interaction et retour
- Quelque chose apparaît tout de suite ; on peut continuer à travailler pendant un chargement.
- Le retour vit dans la page, pas dans une alerte. Pas d'alerte pour une action qu'on peut annuler :
  « Fait » + message « Annuler ».
- Action destructrice et définitive : avertissement et bouton Annuler.
- Un avertissement propose l'action qui le règle (« Exporter maintenant » à côté de « non exporté »).
- Fenêtre (dialog) : une seule tâche courte et une sortie évidente.
- Saisie : choix plutôt que frappe, bon clavier sur téléphone (`inputmode`), erreur au bon endroit.
- Survol, focus, appui visibles sur tout ce qui se clique.

### 5. Textes
- Le bouton dit ce qui se passe et commence par un verbe (« Exporter », pas « OK »).
  Une action garde son nom du bouton au message (« Exporter » → « Exporté »).
- Pas de « voiture(s) » : accorder au vrai nombre (« 1 voiture », « 3 voitures »).
- Erreur : ce qui ne va pas et comment le régler, sans s'excuser. Écran vide : invite à l'action suivante.
- Les mots de l'utilisateur (étape, dépense, revente), pas ceux du code. Ni jargon ni remplissage.

## Méthode sur Vroum
1. Captures à 375 et 1280 px, clair et sombre, avec des données fictives (localStorage
   `vroum-gestion-v1` injecté par Playwright). Juger sur captures.
2. Mesurer automatiquement : contrastes de chaque texte sur son fond réel, textes sous 11 px,
   cibles sous 44 px (téléphone) ou 28 px (souris), défilement horizontal à 375 px.
3. Passer les cinq regards ; noter chaque défaut : élément, constat chiffré, correction, gravité
   (critique, haute, moyenne, basse).
4. Corriger dans `site/theme.css` (section « Règles Apple ») ou dans le gabarit ; tout calcul ou
   format nouveau dans `site/gestion.js` avec un test (`tests/gestion_test.js`).
5. Captures après, mesures après (chiffre avant → après), décisions en 2-3 lignes dans l'issue.

## Ce qui ne fait pas « Apple » (à éviter même en D.A. magazine)
- Texte gris sur fond gris sous 4,5:1.
- Plus de deux boutons forts dans une même vue.
- Animation longue qui retarde l'action suivante (Vroum : retour ≤ 300 ms, `plans/veille-dashboards.md`).
- Alerte qui ne fait qu'informer.
- Onglet coupé au bord de l'écran sans indice qu'il défile.
