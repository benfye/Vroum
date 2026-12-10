# retours/detection-risques.md
Boucle d'amélioration du 2026-12-10 sur le rôle « détection des risques » (#29). À fusionner dans `journal.md` par le chef de projet.

## Essais
2026-12-10 | crible v1 des 26 annonces | lecture des pages complètes | couverture 6, preuve 4, explication 7, chiffrage 4, justesse 4, utilisation 4 | regard neuf : non fait | verdict humain : en attente | remplacé par v2
2026-12-10 | crible v2 | 26 lues sur 26 ; score par annonce avec poids et seuils ; bonus déclarés mis à part ; CSV | couverture 7, preuve 4, explication 7, chiffrage 6, justesse 5, utilisation 6 | regard neuf : sous-agent sans contexte, même classe pour 9 annonces sur 12 | verdict humain : en attente | garder
2026-12-10 | signaux.py et mot.py | 11 règles de texte, 2 signaux dérivés, les 14 défauts listés sur #14 corrigés, analyse MOT refaite | tests 255 → 288 verts ; aucun nouveau signal à tort sur les 26 annonces d'exemple | regard neuf : non fait sur le code | verdict humain : en attente | garder

## Échecs
2026-12-10 | classes données « au jugé » en v1 : deux annonces « à écarter » sans signal bloquant, verdicts différents entre rapport et tableau | seuils écrits, une seule table
2026-12-10 | bonus déclarés par le vendeur soustraits du risque : Civic et 190 D au voyant ABS tombaient à 0 | bonus affichés à part
2026-12-10 | deux pages non lues au premier passage | relire après quelques minutes, ne pas conclure sans la page
2026-12-10 | croisement MOT impossible (pas d'identifiants DVSA, gov.uk fermé à la lecture automatique) | attendre #13 ; ne pas contourner

## Auditeur des oublis (10 trouvés, 4 corrigés ici, 6 à confier)
Corrigés : verdicts contradictoires ; bonus déclaratifs ; « rien d'anormal » sans preuve (classe renommée) ; annonces non lues notées quand même, plaques 16 → 18.
À confier : taxes selon l'âge (#5) ; authenticité, numéros de châssis et de moteur ; immatriculation des imports japonais (#19, #31) ; décote volant à droite et boîte auto (#6) ; provisions sans devis ; étapes après l'appel (#19).

## Prochain gain
L'axe le plus bas est la preuve (4/10). Il ne monte qu'avec les identifiants DVSA : 18 plaques attendent. Ensuite la justesse : borner « modifiée » (jantes seules = non) et relancer la mesure d'accord, cible 90 %.
