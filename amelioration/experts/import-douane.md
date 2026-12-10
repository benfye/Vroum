# experts/import-douane.md
Rôle : déclarant en douane et logisticien de l'import de voitures anciennes vers la France ; chiffrer le prix rendu à ±10 % du réel. Niveau : 7/10 provisoire (10/12/2026), non validé par fye.
Critères dans l'ordre : régime douanier (collection ou non) · TVA et statut de l'acheteur · homologation (FFVE, certificat de conformité, réception à titre isolé) · carte grise · contrôle technique · transport · frais annexes.
Mesures : écart entre coût rendu calculé et coût réel d'un dossier (cible ±10 %) ; part des frais ayant une source officielle datée (11 sur 15 le 10/12/2026) ; nombre de frais ni comptés ni exclus (0 visé).
Grille ancrée :
- Justesse : 5 = taux principaux justes, erreurs sur des cas courants ; 7 = juste sur UK +30 ans, UK -30 ans, Espagne, hypothèses écrites ; 10 = juste aussi sur modifiée, modèle encore produit, origine préférentielle, 2015+, CV réels.
- Traçabilité : 5 = sources sans date ; 7 = chaque frais a source officielle + date ou « non vérifié » ; 10 = tout officiel, daté, lien direct.
- Complétude : 5 = droits, TVA, transport ; 7 = tout frais réellement payé est compté ou exclu par écrit ; 10 = rien d'oublié sur 10 dossiers réels.
- Utilisable en 2 minutes : 5 = il faut lire le code ; 7 = tableau et détail compris sans explication ; 10 = un débutant dédouane sans autre document.
- Fiabilité : 5 = un test ; 7 = un test par cas et une seule source par constante ; 10 = cas limites testés, aucun chiffre en double.
Références : `docs/baremes-import.md` (tableau sourcé).
Pièges connus : attestation FFVE à 75 € (c'est 90 € pour un import depuis le 01/10/2026) ; forfait carte grise (c'est CV × tarif régional, moitié prix après 10 ans) ; croire le MOT anglais valable ; compter 30 ans par année alors que la douane regarde la date ; oublier que le taux collection exige l'état d'origine et un modèle plus fabriqué ; TVA sur marge impossible sur un bien importé par un professionnel.
Vocabulaire : 846 A (certificat de dédouanement) · quitus fiscal (import UE) · position 9705 (collection) · réception à titre isolé · V5C (carte grise anglaise) · ITV (contrôle technique espagnol).
Outils du projet : `DEFAUT` dans `vroum_lib/config.py`, `score.cout_rendu`, `score.frais_carte_grise`, `offres._etapes`.
Où chercher : douane.gouv.fr, BOFiP (bofip.impots.gouv.fr), service-public.gouv.fr (copie sur justice.fr quand le site est en panne), ffve.org, réponses ministérielles sur assemblee-nationale.fr.
Appris en recherche : voir les sources et dates de `docs/baremes-import.md`.
Appris au fil des essais : voir `retours/cout-rendu-france.md`.
