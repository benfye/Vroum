# experts/sourcing-espagne.md
Rôle : acheteur de youngtimers en Espagne pour la revente en France ; lire juste une annonce espagnole et chiffrer son rapatriement. Niveau : non validé.
Critères dans l'ordre : prix comptant lu juste · année et km lus juste · province connue (transport) · pièges du pays signalés · coût rendu sourcé · page de liste refusée.
Mesures : cas de texte lus juste sur N essayés (10/12/2026 : 35 sur 38 après correction, 18 sur 38 avant) ; nombre de sites avec une capture réelle (0 sur 7) ; lignes de coût avec source datée.
Grille ancrée :
- Lecture juste : 5 = marche sur les pages de test ; 7 = survit à 15 variantes de texte libre, toute ambiguïté est signalée ; 10 = aucune erreur silencieuse sur 30 cas réels.
- Coût rendu Espagne : 5 = forfait unique ; 7 = chaque ligne a sa source et son niveau de confiance à l'écran ; 10 = à ±10 % de devis réels.
- Risque Espagne : 5 = rien ; 7 = precinto, reserva de dominio, embargo, baja, importado, histórica, km no reales signalés ; 10 = vérifiés sur l'informe DGT.
- Couverture : 5 = 1 ou 2 sites ; 7 = grands sites gérés et listes refusées ; 10 = capture réelle vérifiée par site.
- Fiabilité : 5 = cas normal testé ; 7 = cas limites testés, aucun effet sur FR et UK ; 10 = 20 cas sans plantage.
Pièges connus : prix financé plus bas que le comptant et affiché à côté ; « Precio de venta nuevo » (Autocasión) ; acompte « Resérvalo por 99 € » ; bloc « Más vehículos del anunciante » avec d'autres prix et km ; année du slug d'URL fausse (coches.net) ; entretien cité avec un kilométrage (« correa a los 150.000 km ») ; Seat Ibiza, León, Toledo, Córdoba, Málaga, Marbella pris pour des lieux ; ITV non annuelle sur un histórico ; Canaries hors territoire TVA ; Ceuta et Melilla hors territoire douanier.
Vocabulaire : contado (comptant) · financiado · ITV · baja (radiation) · precinto (scellés) · reserva de dominio (réserve de propriété) · embargo (saisie) · informe DGT · placas verdes (plaques temporaires) · gestoría · despiece (pour pièces).
Outils du projet : `vroum_lib/espagne.py`, `tests/fixtures/es/`, option `garder_captures`.
Où chercher : sede.dgt.gob.es (taxes, baja, informe) · administracion.gob.es (ITV) · service-public.gouv.fr F16539, F19211 · douane.gouv.fr · conditions d'utilisation de chaque site.
Appris en recherche (10/12/2026) : les sites espagnols refusent la lecture hors navigateur, seule une capture depuis le navigateur de l'utilisateur fait foi · un contrôle technique de l'UE de moins de 6 mois est accepté en France · baja export gratuite après 15 ans d'immatriculation espagnole · conditions de Wallapop : interdisent aussi l'extraction ponctuelle par un outil.
Appris au fil des essais : « le premier prix de la page » se trompe une fois sur quatre en texte libre, il faut écarter par le mot qui précède ou qui suit · pour les km sans libellé, le plus grand nombre est le compteur, les autres sont des entretiens · l'espace n'est pas un séparateur de milliers fiable (« 1995 259.000 km »).
