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
reference: amelioration/experts/inspection-risque.md
---
# Crible des 26 annonces de la page « Meilleures offres » (version 2)

**But** : dire lesquelles des 26 annonces de `site/listings.jsonl` méritent un appel, avec la raison en une phrase et la question à poser au vendeur.

**Méthode** : le relevé ne garde que le résumé de chaque annonce. J'ai relu la page complète des 26 annonces le 2026-12-10, relevé les signaux de `vroum_lib/signaux.py`, puis additionné leurs poids. Les mêmes données sont dans le fichier `2026-12-10-crible-meilleures-offres.csv` (une ligne par annonce, signaux retenus, prix lu, source).

**Règles de lecture**
- **Risque /100** = somme des poids des signaux présents. Les points rassurants que le vendeur déclare (« historique complet », « MOT valide ») sont affichés à part et **ne baissent pas** le risque tant qu'un document ne les prouve pas.
- 50 et plus : prudence forte. De 20 à 49 : à vérifier. Moins de 20 : rien relevé dans l'annonce, ce qui ne veut pas dire « sans risque ».
- Les signaux marqués `P:` dans le CSV ne sont pas encore dans le code (contradiction texte/fiche 12, plaque d'un autre pays 30, compteur converti 15, contrôle non mentionné 8, plaque non montrée 10).

**Limites, à lire avant de décider**
- **Aucune preuve indépendante.** Tout vient de ce que le vendeur écrit. L'historique MOT n'est croisé pour aucune des 18 plaques : l'API DVSA n'a pas d'identifiants (#13) et gov.uk refuse la lecture automatique. Aucun vendeur contacté, aucune photo regardée.
- Deux déductions sont des **hypothèses** : l'E30 à 75 061 km « à confirmer » en a sans doute 175 061 ; la MR2 de 1996, import japonais avec compteur en miles, a un bloc compteur changé ou converti.
- Deux pages lues étaient des copies d'octobre (Supra, Corolla). Je n'ai pas vérifié que chaque annonce est encore en ligne.
- Hors de ce crible : taxes d'import selon l'âge, immatriculation en France des imports japonais, décote du volant à droite et de la boîte automatique, visite, paiement et transport. Voir « Oublis » en bas.
- Mesure de justesse : un second lecteur, sans mon classement, a reclassé 12 annonces avec la même grille. Même classe pour 9 sur 12. Les trois écarts : Prelude 1986 (il compte les jantes comme modification et le panneau manquant comme défaut), MR2 1996 (il ne compte pas le totalisateur en panne), 190 D 1992 (voyant ABS à 15 au lieu de 12).

## Résultat en chiffres
| Classe | Nombre |
|---|---|
| Prudence forte (50 et plus) | 8 |
| À vérifier (20 à 49) | 11 |
| Rien relevé dans l'annonce, non vérifié (moins de 20) | 7 |

À sortir de la page : la **Celica AT160** (C2055863), qui est une restauration et non une revente. La **Supra** (C2055868) n'y revient que si le vendeur montre des papiers et une preuve de dédouanement.

## Prudence forte (8)
| Annonce | Risque /100 | Bonus déclarés | Pourquoi | À demander au vendeur |
|---|---|---|---|---|
| Toyota Celica AT160 1987 (Portugal) (C2055863) | 100 | – | « Rouille et pourriture à traiter », pas de contrôle depuis 2019, kilométrage absent, restauration possible | Rien : c'est un projet |
| Mazda MX-5 1990 (C2246256, MAZ5851) | 83 | – | Le vendeur dit ne pas pouvoir prouver le kilométrage ; import 1999 ; début de rouille ; sans catalyseur ; MOT non mentionné | Date de fin du MOT, catalyseur d'origine |
| Toyota MR2 1992 (Irlande du Nord) (C2240865, K698KWY) | 70 | – | Import 2003 au texte, « jamais importée » à la fiche ; longue immobilisation ; rouille au bas de caisse ; repeinte | Certificat de contrôle en cours |
| Toyota Corolla KE70 1982 (Hongrie) (C2112765) | 60 | 8 | Le vendeur n'est pas le titulaire (sa tante) ; 10 ans d'arrêt ; rouille de surface | Procuration de la titulaire, contrôle en cours |
| BMW E30 318iA 1984 (E30FR1) | 54 | 13 | 75 061 km « affichés, total à confirmer » : sans doute 175 061 ; vendue en l'état ; teinte différente entre texte et fiche | Code HistoVec (km aux contrôles) |
| Mazda MX-5 NB 1998 (C2250229, S505AWV) | 53 | 17 | Corrosion bas de caisse et arches arrière, soudures à faire avant le prochain MOT | Devis de soudure |
| Toyota Supra MK3 1988 (Portugal) (C2055868, D455HMT) | 52 | – | Plaque britannique sur une voiture vendue au Portugal ; ni papiers ni kilométrage cités ; sans garantie | V5 ou papiers portugais, preuve de dédouanement UE, kilométrage |
| Toyota MR2 1996 (C2252137, MKZ2033) | 51 | 5 | Import japonais avec compteur en miles (bloc changé ou converti) ; totalisateur partiel en panne ; bruit de train avant non diagnostiqué | Facture de conversion du compteur, km au changement |

## À vérifier (11)
| Annonce | Risque /100 | Bonus déclarés | Pourquoi | À demander au vendeur |
|---|---|---|---|---|
| Mazda Eunos V-Special 1994 (marchand) (C2239339, L643MEP) | 45 | – | 304 300 km, moteur remplacé au Japon, aile repeinte après un choc | Facture du moteur |
| Toyota MR2 1991 (Irlande du Nord) (C2232021, KSZ3151) | 45 | 5 | Bas de caisse et arches avant soudés ; joint de culasse refait ; amortisseur arrière et barre antiroulis à changer ; 8 photos | Facture du joint de culasse, photos des soudures |
| Mazda MX-5 1990 (C2249213, G613VUE) | 42 | 5 | Kilométrage absent ; « import japonais » au texte, « jamais importée » à la fiche | Kilométrage, photo du compteur |
| Toyota MR2 1998 (C2222650, S229JCK) | 34 | – | Bas de caisse, portes et arrière réparés avant peinture complète 2025 ; pas d'historique | Photos avant peinture, date de fin du MOT |
| Mazda Eunos V-Spec II 1996 (C2250766, N229FHL) | 32 | 12 | Importée en 2003 ; fuite de capote, vibration d'échappement, peinture médiocre ; MOT non mentionné | Date de fin du MOT |
| Honda Prelude S 1995 (C2227988, M759MUU) | 27 | 5 | Combinés filetés et jantes non d'origine ; texte « automatique », fiche « manuelle » ; 87 017 miles au texte, 88 500 à la fiche | Quelle boîte ? Pièces d'origine fournies ? |
| Honda Prelude 1986 (C2245145, D868ALL) | 26 | – | Rouille à la lunette arrière, panneau manquant, dessous à traiter, dispensée de MOT, pas d'historique | Photos du dessous, dernier MOT volontaire, factures |
| Mazda MX-5 Mk2 1998 (marchand) (C2246517) | 25 | 20 | Rabaissée, jantes non d'origine ; 31 923 miles à prouver, plaque non montrée | La plaque, pour le MOT |
| Mercedes 190 D 2.5 1985 (Orthez) (C2120238) | 24 | 20 | 3 photos, remise en route à prévoir, première main avec dossier et HistoVec | Depuis quand elle ne roule plus ; photos |
| Mazda MX-5 Eunos 1990 (C2252881, G837SBV) | 20 | 17 | Import japonais ; bas de caisse et arches remplacés puis repeinte | Photos des soudures avant peinture |
| Honda Civic Hondamatic 1982 (C2196028, YFR962Y) | 20 | 28 | Un propriétaire, historique Honda, jamais soudée ; dispensée de MOT ; « Hondamatic » au texte, « manuelle » à la fiche ; 6 photos | Dernier MOT volontaire, photos du dessous |

## Rien relevé dans l'annonce, non vérifié (7)
| Annonce | Risque /100 | Bonus déclarés | Pourquoi | À demander au vendeur |
|---|---|---|---|---|
| Mercedes 190 D 2.5 1992 (C2236670, J158HMB) | 17 | 17 | Voyant ABS allumé, réparation non garantie ; « 166 000 miles affichés » | Code défaut ABS lu à la valise |
| Nissan 350Z 2006 (marchand) (C2206111, SV56FXO) | 0 | – | Garantie 3 mois, texte mince | Croiser 62 000 miles avec le MOT |
| Mazda MX-5 1.6 1996 (modèle GB) (C2250856, P404BPC) | 0 | 5 | Voiture britannique d'origine, MOT jusqu'au 31/05/2027 | Croiser 54 960 miles avec le MOT |
| Mercedes 190 E 1987 (Tigy) (C2228091) | 0 | 5 | 5 photos, pas d'historique cité, rien d'alarmant | Code HistoVec, factures |
| Honda Prelude 2.3 4WS 1994 (C2225114, M121MUX) | 0 | 17 | 11 tampons, 3 propriétaires, MOT sans remarque | Croiser 59 671 miles avec le MOT |
| Mercedes 190 D 1988 Pack Confort (C2055415) | 0 | 17 | Factures, carnet, CT valide | Code HistoVec |
| Mercedes 190 D 1984 (Auxon) (C2073396) | 0 | 20 | Première main, carnet, marchand | Code HistoVec |

## Prix lus différents du relevé (4)
| Annonce | Relevé | Page lue |
|---|---|---|
| Honda Prelude 1986 (C2245145) | 4 500 £ | 5 995 £ |
| Honda Prelude 2.3 4WS 1994 (C2225114) | 5 995 £ | 6 995 £ |
| Toyota Supra MK3 (C2055868) | 3 000 € | 4 900 € (copie du 23/10) |
| Toyota Corolla KE70 (C2112765) | 6 500 € | 8 000 € (copie du 19/10) |

Soit le vendeur a baissé, soit la page lue était une copie plus ancienne. À relire avant de publier une marge.

## Plaques à passer au MOT dès que l'API DVSA est branchée (18)
M759MUU, D868ALL, M121MUX, J158HMB, S505AWV, G837SBV, P404BPC, N229FHL, MAZ5851, G613VUE, L643MEP, MKZ2033, K698KWY, KSZ3151, S229JCK, SV56FXO, YFR962Y, D455HMT.
Quatre sont nord-irlandaises (MAZ5851, MKZ2033, K698KWY, KSZ3151) : vérifier que l'API renvoie bien leurs contrôles.

## Oublis relevés par l'auditeur (hors de ce crible, à confier)
1. Taxes d'import selon l'âge : 350Z 2006, MX-5 et MR2 de 1998 ont moins de 30 ans. Responsable : coût rendu (#5).
2. Authenticité : aucune question ne demande le numéro de châssis ni le numéro moteur. À ajouter aux questions vendeur.
3. Immatriculation en France des imports japonais et des voitures modifiées (catalyseur, homologation). Responsable : logistique (#31) ou processus d'achat (#19).
4. Liquidité : volant à droite et boîte automatique ne comptent pas dans le risque. Responsable : revente (#6).
5. Provisions de travaux sans devis (soudures, train avant) et différentes de celles du site.
6. Après l'appel : visite, inspection à distance, paiement, transport d'une voiture immobilisée. Responsable : processus d'achat (#19).

## Retours de l'humain (datés)
-

## Ce qui a marché / ce qui a raté
- Marché : lire la page complète. Le résumé du relevé ne montrait aucun des signaux des 8 annonces en prudence forte.
- Marché : ne plus laisser les dires du vendeur baisser le risque. Avec les bonus, la Civic et la 190 D au voyant ABS tombaient à 0.
- Raté en version 1 : classement « au jugé » sans seuils écrits, deux annonces non lues, 16 plaques au lieu de 18.
- Raté : pas de croisement MOT. C'est l'axe le plus bas et il dépend des identifiants DVSA.
