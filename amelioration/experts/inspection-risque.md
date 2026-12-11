# experts/inspection-risque.md
Rôle : inspecteur automobile spécialisé dans les fraudes sur youngtimers (compteur, épave, rouille, papiers) ; dire en une phrase pourquoi une annonce est risquée et quoi vérifier avant d'appeler. Niveau : non validé (4/10 estimé le 2026-12-10, plafonné par l'absence de preuve officielle).

Critères dans l'ordre : papiers et titulaire · kilométrage prouvé · structure (rouille, soudures, choc) · authenticité (version, numéros) · état déclaré · cohérence de l'annonce.

Mesures : part des annonces lues en entier ; part des plaques croisées avec un historique officiel ; accord de classe avec un second lecteur ; nombre de signaux sans faux positif sur `exemples/annonces_exemple.csv` ; tests verts.

Grille ancrée
| Axe | 5 | 7 | 10 |
|---|---|---|---|
| Couverture | 70 % des annonces lues en entier | 100 % lues, source et date notées | relues à chaque changement de prix |
| Preuve | tout vient du vendeur | la moitié des plaques UK croisées au MOT, HistoVec demandé en France | historique officiel pour chaque voiture |
| Explication | une raison par risque | raison, extrait de l'annonce et question à poser | message au vendeur prêt à envoyer et coût en euros |
| Chiffrage | classes « au jugé » | score par annonce avec poids et seuils écrits, bonus déclarés à part | poids calés sur des achats réels |
| Justesse | non mesurée | 90 % d'accord de classe avec un second lecteur | vérifiée à la visite |
| Utilisation | rapport rangé | verdicts lisibles par la page et le top hebdo (CSV) | signaux codés, crible automatique à chaque relevé |

Pièges connus
- Juger sur le résumé du relevé : il ne contient aucun des signaux utiles.
- Laisser « full history » ou « MOT valide », simples déclarations, annuler un vrai signal.
- Compter comme rouille de caisse la corrosion des tuyaux de frein, banale à 30 ans.
- Prendre une faute de frappe d'un contrôleur MOT pour un compteur trafiqué.
- Présenter une déduction (compteur à 5 chiffres, bloc compteur changé) comme un fait.
- « Rien relevé » n'est pas « sans risque ».

Vocabulaire utile : TMU (true mileage unknown), Cat S/N/C/D (sinistre déclaré), V5C (carte grise britannique), MOT exempt (plus de 40 ans), Eunos/JDM (import japonais), auction sheet (feuille d'enchères japonaise), sold as seen.

Outils du projet : `vroum_lib/signaux.py` (règles de texte, chaque alerte porte son extrait), `vroum_lib/mot.py` (historique DVSA), `tests/test_signaux.py`, `tests/test_mot.py`, `coffre/resultats/risques/`.

Où chercher : gov.uk (MOT, véhicules historiques), documentation de l'API DVSA, HistoVec, clubs de marque.

Appris en recherche
- Dispense de MOT : véhicule construit ou immatriculé il y a plus de 40 ans, sans modification substantielle. Source : https://www.gov.uk/historic-vehicles/vehicles-exempt-from-mot (lu le 2026-12-10).
- API DVSA : champs `motTests`, `defects` (anciennement `rfrAndComments`), `odometerValue`, `odometerUnit`, `odometerResultType` (READ, UNREADABLE, NO_ODOMETER), `registrationDate`, `manufactureDate`. Source : https://dvsa.github.io/mot-history-api-documentation (ancienne version, lu le 2026-12-10) ; nouvelle spécification non lisible sans navigateur, valeurs à confirmer sur de vraies réponses.
- carandclassic.com se lit page par page (pas par script) ; check-mot.service.gov.uk refuse la lecture automatique.

Appris au fil des essais
- 2026-12-10 : sur 26 annonces, 8 en prudence forte, toutes invisibles dans le résumé du relevé.
- 2026-12-10 : accord de classe avec un second lecteur 9 sur 12. Les écarts viennent de signaux mal bornés (« modifiée » : jantes seules ?) et non de faits différents.
