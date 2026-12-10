# retours/cout-rendu-france.md (tâche #5, PR #27)

Expert : déclarant en douane et marchand de youngtimers. Référence : un marchand chiffre le prix rendu en France en 2 minutes, à ±10 % du réel, chaque frais sourcé et daté. Fiche : `experts/import-douane.md`.

## Essais
| Date | Tour | Levier changé | Justesse | Traçabilité | Complétude | Utilisable en 2 min | Fiabilité | Qui note |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 0 (avant) | forfait carte grise 350 €, FFVE 75 €, pas de contrôle technique, aucune source | 5 | 3 | 5 | 5 | 5 | moi, provisoire |
| 2026-12-10 | 1 | barèmes vérifiés un par un sur sources officielles, tableau `docs/baremes-import.md` | 7 | 7 | 6 | 7 | 6 | regard neuf (sous-agent sans contexte) |
| 2026-12-10 | 2 | exclusions écrites, cas limites (modifiée, 30 ans tout juste), un test par cas, taxe fixe vérifiée | 7 | 8 | 7 | 7 | 7 | moi, provisoire |

Niveau = 7 (note la plus basse du tour 2, provisoire). Arrêt : tous les axes à la cible. Verdict de fye : en attente.

Contrôle du regard neuf sur 3 cas, calcul à la main égal au code à l'euro : Prelude 1993 à 5 000 £ = 8 192 € (réel estimé +4 à 6 %) ; MX-5 2001 à 6 000 £ = 11 764 € (réel estimé +5 à 13 %, seul cas qui peut sortir des ±10 %) ; Mercedes 190 de 1990 à 7 000 € en Espagne = 8 274 € (+1 à 3 %).

## Ce qui a marché
- Vérifier chaque chiffre sur la page officielle a trouvé 3 écarts que la mémoire ne donnait pas (FFVE 90 € depuis le 01/10/2026, demi-tarif de la carte grise après 10 ans, MOT anglais refusé).
- Écrire « non vérifié » plutôt que deviner : le regard neuf a ensuite trouvé la source manquante (taxe fixe, fiche F19211).
- Figer les frais dans `tests/test_score.py` : un barème peut changer sans casser 27 tests de logique.

## Ce qui n'a pas marché
- Compter le contrôle technique pour tout pays hors liste : l'Allemagne ou le Portugal le payaient à tort. Remplacé par une liste des pays où il est à refaire (`pays_ct_a_refaire`).
- service-public.gouv.fr et economie.gouv.fr tombent souvent en erreur : passer par la copie justice.fr ou BOFiP, et le dire dans le tableau.

## Prochains gains (non faits)
1. Réception à titre isolé pour une anglaise de moins de 30 ans sans certificat de conformité : 500 à 1 500 € non comptés (estimation). C'est le cas MX-5 qui sort des ±10 %.
2. Statut de l'acheteur : le calcul vaut pour un particulier. Pour un professionnel assujetti, la TVA d'import se déduit mais la TVA est due sur tout le prix de revente.
3. Chevaux fiscaux réels par fiche modèle au lieu de 9 CV par défaut (±60 à 120 €), et tarif de la région de fye au lieu du plafond de 60 €.
4. Transport : devis réels (tâche logistique).
5. Compter les 30 ans à la date de première immatriculation quand l'annonce la donne.

## Questions pour fye
- Ta région (tarif du cheval fiscal) ? Tu achètes en particulier ou en société assujettie à la TVA ? Ta note /10 sur le coût rendu ?
