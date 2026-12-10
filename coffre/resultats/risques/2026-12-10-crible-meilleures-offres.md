---
type: resultat
categorie: risques
nom: Crible des 26 annonces de la page « Meilleures offres »
outil: lecture des annonces complètes (Car & Classic) + grille de vroum_lib/signaux.py
date: 2026-12-10
note:
note_claude: 3
verdict: à noter
prompt:
regles: CLAUDE.md (risque lisible, le vrai avant l'inventé)
reference: amelioration/experts/achat-revente-youngtimer.md
---
# Crible des 26 annonces de la page « Meilleures offres »

**But** : dire lesquelles des 26 annonces de `site/listings.jsonl` sont à écarter ou à creuser avant d'y passer du temps, avec la raison en une phrase et ce qu'il faut demander au vendeur.

**Méthode** : le relevé ne garde que le résumé de chaque annonce (cylindrée, km, boîte, ville). J'ai donc relu la page complète de chaque annonce le 2026-12-10 et appliqué la grille de `signaux.py` à la main, plus ce qu'un inspecteur regarderait (contradictions, import, compteur, papiers).

**Limites, à lire avant de décider**
- 24 annonces lues sur 26. Deux pages n'ont pas pu être lues : MR2 1991 (C2232021) et Civic 1982 (C2196028).
- **Historique MOT : non croisé.** L'API DVSA n'a pas encore d'identifiants (#13) et le site gov.uk refuse la lecture automatique (erreur 403). Les 16 plaques sont listées en bas, prêtes à passer dès que l'API marche. Tout ce qui est dit ici sur le MOT vient donc du vendeur.
- Certaines pages lues étaient des copies de quelques semaines (octobre). Les faits de description bougent peu, les prix oui (voir « Prix à revérifier »).
- Aucun vendeur contacté.

## Résultat en chiffres
| Verdict | Nombre |
|---|---|
| À écarter | 2 |
| Prudence forte (un point bloquant à lever d'abord) | 7 |
| À vérifier (risque moyen, chiffrable) | 10 |
| Rien d'anormal dans l'annonce | 5 |
| Non lues | 2 |

## À écarter (2)
| Annonce | Pourquoi | Ce qui la ferait revenir |
|---|---|---|
| Toyota Supra MK3 1988, Portugal (C2055868) | Voiture à conduite à droite avec une plaque britannique (D455HMT), vendue au Portugal par un marchand de sorties de grange. L'annonce ne parle ni de papiers ni de kilométrage, et vend « sans aucune garantie ». Une voiture encore immatriculée au Royaume-Uni et stockée au Portugal peut ne pas être dédouanée dans l'UE : droits et TVA resteraient à payer à l'arrivée en France (à confirmer auprès des douanes). | Copie du V5 britannique au nom du vendeur ou papiers portugais, preuve de dédouanement, kilométrage. |
| Toyota Celica AT160 1987, Portugal (C2055863) | Le vendeur écrit lui-même « rouille et pourriture à traiter », pas de contrôle technique depuis 2019, kilométrage absent, vendue en l'état. C'est une restauration, pas une revente. | Rien, sauf si tu cherches un projet. |

## Prudence forte (7)
| Annonce | Point bloquant | À demander |
|---|---|---|
| Honda Prelude 1986 (C2245145, D868ALL) | Dispensée de MOT (plus de 40 ans) : aucun contrôle récent indépendant. Panneau de carrosserie manquant, rouille autour de la lunette arrière, « aurait besoin d'un traitement du dessous », pas d'historique d'entretien, 9 photos. | Photos du dessous et des bas de caisse, dernier MOT passé volontairement, factures. |
| Mazda MX-5 1990 (C2246256, MAZ5851) | Le vendeur écrit qu'il ne peut pas prouver le kilométrage (58 000 miles affichés, import de 1999). Début de rouille sur l'aile, peinture à refaire, clim démontée, échappement sans catalyseur (contrôle technique français). MOT non mentionné. | Date de fin du MOT, catalyseur d'origine fourni ou non. Compter le kilométrage comme inconnu pour la revente. |
| Mazda MX-5 1990 (C2249213, G613VUE) | Kilométrage absent. Le texte dit « import japonais », la fiche du site dit « jamais importée ». Texte très court, 10 photos. | Kilométrage, photo du compteur, date d'import. |
| Toyota MR2 1992, Irlande du Nord (C2240865, K698KWY) | Importée du Japon en 2003 selon le texte, « jamais importée » selon la fiche. Restée longtemps à l'arrêt avant l'achat par le vendeur l'an dernier. Rouille sur un bas de caisse, repeinte dans une autre teinte, 8 photos, contrôle non mentionné. | Certificat de contrôle nord-irlandais en cours, photos des bas de caisse avant peinture. |
| Toyota MR2 1996 (C2252137, MKZ2033) | Import japonais dont le compteur est en miles : le bloc compteur a donc été changé ou converti, le kilométrage total (106 000 miles annoncés) ne se prouve plus par le compteur seul. Totalisateur partiel en panne, bruit de train avant non diagnostiqué, clim en panne, dossier d'entretien mince. | Preuve de la conversion du compteur (facture, km au moment du changement), devis du train avant. |
| BMW E30 318iA 1984, France (E30FR1) | L'annonce dit 75 061 km « affichés, kilométrage total à confirmer ». Sur une voiture de 42 ans, c'est très probablement 175 061 km. Vendue en l'état, frais de plateforme non remboursables. Teinte beige dans le texte, grise dans la fiche. | Code HistoVec (relevés de km aux contrôles techniques). Chiffrer la revente sur 175 000 km tant que ce n'est pas prouvé. |
| Toyota Corolla KE70 1982, Hongrie (C2112765) | Le vendeur n'est pas le titulaire (la carte grise est au nom de sa tante). Dix ans d'arrêt en garage, rouille de surface qui démarre, fuite d'essence qui a abîmé la peinture, rétro fêlé, ciel de toit décollé. | Procuration ou présence de la titulaire à la vente, papiers hongrois, contrôle technique en cours. |

## À vérifier, risque moyen (10)
| Annonce | Point à chiffrer ou à vérifier |
|---|---|
| Honda Prelude S 1995 (C2227988, M759MUU) | Modifiée (combinés filetés Tein, jantes de Civic ; pièces d'origine fournies, jantes à refaire). Le texte dit boîte automatique, la fiche dit manuelle. 87 017 miles au compteur contre 88 500 annoncés. Historique partiel. Faire préciser la boîte : ça change la revente. |
| Mercedes 190 D 2.5 1992 (C2236670, J158HMB) | Voyant ABS allumé depuis peu, le vendeur ne garantit pas la réparation. « 166 000 miles affichés ». Le texte parle d'une enchère alors que la page affiche un prix fixe. |
| Mazda MX-5 NB 1998 (C2250229, S505AWV) | Le prix bas (1 995 £) a une raison écrite : corrosion des bas de caisse et des arches arrière, soudures à faire avant le prochain MOT. Demander un devis de soudure avant de calculer la marge. Kilométrage « indiqué ». |
| Mazda MX-5 Mk2 1998 (C2246517, marchand) | 31 923 miles en 28 ans, plaque non montrée : kilométrage très bas à prouver par le MOT. Rabaissée (ressorts Eibach) et jantes neuves non d'origine. Demander la plaque. |
| Mazda MX-5 Eunos 1990 (C2252881, G837SBV) | Import japonais (vie au Japon non vérifiable). Bas de caisse et arches arrière déjà remplacés, repeinte il y a un an : demander les photos des soudures avant peinture. |
| Mazda Eunos V-Spec II 1996 (C2250766, N229FHL) | Importée en 2003, compteur en km (103 000). Peinture médiocre, petite fuite de capote, vibration d'échappement, entretien fait à la maison, MOT non mentionné. |
| Toyota MR2 1998 (C2222650, S229JCK) | Bas de caisse, portes et arrière « réparés avant peinture », peinture complète en 2025 : qualité des réparations invisible sous la peinture neuve. Pas d'historique, MOT non mentionné. |
| Mazda Eunos V-Special 1994 (C2239339, L643MEP, marchand) | 304 300 km affichés, moteur remplacé au Japon, nombreuses modifications, aile repeinte après un choc contre une clôture. Le marchand dit tout, mais la revente en France sera difficile à ce kilométrage. |
| Mercedes 190 D 2.5 1985, Orthez (C2120238) | Première main avec dossier complet et rapport HistoVec, mais 3 photos seulement et « remise en route à prévoir avant usage » : voiture restée à l'arrêt. En vente depuis juillet. |
| Mercedes 190 E 1987, Tigy (C2228091) | 5 photos, aucun historique d'entretien cité. Rien d'alarmant, mais rien de prouvé. Demander HistoVec et factures. |

## Rien d'anormal dans l'annonce (5)
| Annonce | Ce qui rassure | Reste à faire |
|---|---|---|
| Honda Prelude 2.3 4WS 1994 (C2225114, M121MUX) | 59 671 miles, 11 tampons d'entretien, 3 propriétaires, dernier entretien chez Honda en mai 2026 à 58 875 miles, MOT sans remarque. | Croiser le kilométrage avec le MOT. |
| Mazda MX-5 1.6 1996, modèle britannique (C2250856, P404BPC) | Voiture britannique d'origine (tout l'historique MOT existe), 3 propriétaires, MOT jusqu'au 31 mai 2027, plus de 2 000 £ d'entretien récent. | Croiser les 54 960 miles avec le MOT. |
| Mercedes 190 D 1984, Auxon (C2073396, marchand) | Première main, carnet Mercedes, « pas de corrosion », 29 photos. | Code HistoVec. |
| Mercedes 190 D 1988 Pack Confort (C2055415) | Factures et carnet à jour, contrôle technique valide, 23 photos. En vente depuis le 1er septembre : marge de négociation. | Code HistoVec. |
| Nissan 350Z 2006 (C2206111, SV56FXO, marchand) | Marchand avec garantie de 3 mois, 48 photos. Texte mince, mais voiture britannique donc MOT complet. | Croiser les 62 000 miles avec le MOT. |

## Prix à revérifier (4)
Le prix lu sur la page diffère de celui du relevé. Soit le vendeur a baissé, soit la page lue était une copie plus ancienne. À relire avant de publier une marge.
| Annonce | Relevé | Page lue |
|---|---|---|
| Honda Prelude 1986 (C2245145) | 4 500 £ | 5 995 £ |
| Honda Prelude 2.3 4WS 1994 (C2225114) | 5 995 £ | 6 995 £ |
| Toyota Supra MK3 (C2055868) | 3 000 € | 4 900 € (copie du 23/10) |
| Toyota Corolla KE70 (C2112765) | 6 500 € | 8 000 € (copie du 19/10) |

## Plaques à passer au MOT dès que l'API DVSA est branchée (16)
M759MUU, D868ALL, M121MUX, J158HMB, S505AWV, G837SBV, P404BPC, N229FHL, MAZ5851, G613VUE, L643MEP, MKZ2033, K698KWY, S229JCK, SV56FXO, D455HMT.
Trois d'entre elles (MAZ5851, MKZ2033, K698KWY) sont nord-irlandaises : vérifier que l'API renvoie bien leurs contrôles.

## Ce que la grille actuelle ne voit pas (transmis sur #14)
Vus sur ces vraies annonces et absents de `signaux.py` : vendeur qui dit ne pas pouvoir prouver le kilométrage, kilométrage « affiché, total à confirmer », import japonais et compteur converti, contradiction entre texte et fiche, soudures à prévoir, dispense de MOT, plaque d'un autre pays que le pays de vente, vendeur qui n'est pas le titulaire, longue immobilisation, peinture neuve sur réparations.
Mesure : sur les 61 annonces d'exemple et du relevé, l'alerte « annonce courte » se déclenche 57 fois, parce que le relevé ne contient que le résumé. Elle ne dit donc rien du vendeur.

## Retours de l'humain (datés)
-

## Ce qui a marché / ce qui a raté
- Marché : lire la page complète change le verdict de 9 annonces sur 24 (2 à écarter, 7 en prudence forte) que le résumé seul ne signalait pas.
- Raté : pas de croisement MOT (identifiants DVSA absents, gov.uk fermé à la lecture automatique). Deux pages illisibles.
