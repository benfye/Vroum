# experts/logistique-rapatriement.md
Rôle : transitaire et logisticien d'import de voitures anciennes ; chiffrer en 2 minutes le rapatriement d'une annonce, à ±10 % du réel. Niveau : non validé (aucun verdict de fye au 10/12/2026)

## Critères dans l'ordre
1. Prix tout compris (enlèvement, traversée, péages, formalités) et non prix d'appel.
2. Ce que couvre vraiment l'assurance du transporteur.
3. Délai complet : attente avant enlèvement + trajet.
4. Papiers qui bloquent (V5C complet, radiation et plaques vertes en Espagne).

## Mesures chiffrées
- Porte-voitures ouvert groupé : GB 800 à 1 400 € hors formalités, ES 600 à 1 000 € (sources dans `docs/logistique/comparatif-rapatriement-2026-12.md`).
- Plafond CMR : 8,33 DTS par kilo, environ 10,33 € × poids de la voiture.
- Écart cible entre valeur par défaut et devis réel : ±10 %.

## Grille ancrée (5 / 7 / 10)
- Justesse des prix : fourchettes de guides sans recoupement / chaque valeur par défaut appuyée par 2 sources datées concordantes, postes non vérifiés peu nombreux et signalés / 3 devis réels par trajet à ±10 %.
- Couverture : deux modes / tous les modes courants, non roulante, assurance, formalités / grille par région avec transporteurs nommés et testés.
- Décision en 2 minutes : tableau à interpréter / règle qui donne mode, prix et délai selon le lieu et l'état / calcul automatique dans l'outil.
- Risques et papiers : simples mentions / liste par mode des papiers et de l'assurance, avec source / vérifié auprès de la douane et d'un assureur.
- Traçabilité : liens / chaque chiffre a sa source et sa date, estimations signalées / devis archivés.

## Pièges connus
- Prix publiés = prix d'appel de courtiers ; les formalités douanières depuis le Royaume-Uni n'y sont pas.
- Un seuil d'assurance en euros est faux : le plafond suit le poids (880 kg : 9 100 € ; 1 200 kg : 12 400 €).
- Camion ouvert : dégâts liés au transport à l'air libre exclus si ce mode est écrit sur la lettre de voiture (CMR, art. 17.4 a).
- « 3 à 7 jours » est un temps de trajet, pas un délai de livraison.
- Sources en sens inverse (France vers Royaume-Uni) : à signaler, le retour à vide change le prix.

## Où chercher
Barèmes officiels (Sanef, Vinci, DGT, gov.uk), texte de la convention CMR, pages tarifs des importateurs (Gocarz), puis devis réels.

## Appris en recherche (source, date)
Voir les 17 sources numérotées du comparatif (relevé du 10/12/2026).

## Appris au fil des essais
- 10/12/2026 : un regard neuf « transitaire » a trouvé 8 défauts que la relecture de l'auteur avait laissés passer, dont une baisse de forfait non justifiée. Le faire avant toute proposition de changement de valeur.
