# Rapport verif-V2 : RX-7, MR2, Supra, Celica GT-Four, 200SX, Impreza

Validateur : `OK : 6 fiches`. Toutes les URL citées ont été ouvertes pendant cette tâche (10 décembre 2026). Les 6 fiches n'avaient aucune source, sauf l'Impreza (retro.fr, rouverte, conservée).
`demande`, `provision_eur`, `bonus`, `id`, `recherche` : inchangés partout.

Abréviations des sources :
- HAG-FD https://www.hagerty.com/media/buying-and-selling/fd-mazda-rx-7-buyers-guide
- AFX https://www.adrianflux.co.uk/import-edit/mazda-rx-7-fd-import-buying-guide
- AUTOCAR-FC https://www.autocar.co.uk/car-news/used-cars/used-car-buying-guide-mazda-rx-7-fc
- HAGUK-FB https://www.hagerty.co.uk/articles/buying-guide-mazda-rx-7-fb-1978-1985
- JBS-RX7 https://www.jdmbuysell.com/learn/mazda/rx-7/
- CW-SW20 https://classicsworld.co.uk/guides/toyota-mr2-mk2-sw20-buyers-guide
- HAGUK-AW11 https://www.hagerty.co.uk/articles/buying-guides/buying-guide-toyota-mr2-1984-1989/
- AUTOCAR-MR2 https://www.autocar.co.uk/car-news/used-cars-used-car-buying-guides/toyota-mr2-mk3
- JBS-W30 https://www.jdmbuysell.com/learn/toyota/mr2/w30/
- CW-A80 https://www.classicsworld.co.uk/guides/toyota-supra-a80-buyers-guide
- CSC-A80 https://www.classicandsportscar.com/features/buyers-guide-toyota-supra-a80
- AUTOCAR-SUPRA https://www.autocar.co.uk/car-news/used-cars/used-car-buying-guide-toyota-supra
- HAG-A70 https://www.hagerty.com/media/buying-and-selling/1986-93-toyota-supra-a70-buyers-guide
- RT-SUPRA https://www.roadandtrack.com/car-culture/a34921295/toyota-supra-buyers-guide (lue, hors liste `sources`)
- EVO https://www.evo.co.uk/toyota/207643/toyota-celica-gt-four-1988-1999-review-the-forgotten-group-a-rally-icon
- FASTCAR https://www.fastcar.co.uk/tuning-tech-guides/toyota-celica-gt-four-st205-buying-guide
- CCR-ST185 https://www.classiccarreviews.co.uk/review/toyota/celica-mk5/gt-four-st185-1989-1993
- JBS-CELICA https://www.jdmbuysell.com/learn/toyota/celica/
- AE-S14 https://www.autoexpress.co.uk/nissan/104944/nissan-200sxsilvia-s14-buying-guide-and-review-1995-2000
- CC-S13 https://www.carandclassic.com/magazine/1990-nissan-200sx-s13-project-profile
- BENZIN https://benzin.fr/auto/nissan/200SX
- JBS-SILVIA https://www.jdmbuysell.com/learn/nissan/silvia
- RETRO https://www.retro.fr/blog/vehicules-de-collection/cote-youngtimer
- HAGUK-IMP https://www.hagerty.co.uk/articles/buying-guide-subaru-impreza-turbo
- CW-GC8 https://classicsworld.co.uk/guides/subaru-impreza-series-one-buyers-guide
- CW-GD https://classicsworld.co.uk/guides/subaru-impreza-gd-gg-buyers-guide/
- INEWS https://inews.co.uk/essentials/lifestyle/cars/car-features/buying-used-subaru-impreza-wrx-104805 (lue, hors liste `sources`)
- TCV = pages https://www.theclassicvaluer.com/cars/... (détail par fiche)

---

## 1. mazda-rx7-fd

### Incohérence nom / années / motifs
Le nom disait « (FD) », les années 1985-2002, les générations FC + FD, et le motif `rx-?7` attrape toutes les RX-7 (y compris la 1re génération 1978-85). Fiche élargie aux trois générations.

### Affirmation → source
| Affirmation | Source |
|---|---|
| SA22C mars 1978, FC3S octobre 1985, FD3S décembre 1991, fin août 2002 ; cabriolet FC3C jusqu'en 1992 | JBS-RX7 ; HAGUK-FB (1978-1985) ; AFX (FD 1991-2002) |
| Compression faible = segments d'apex ou joints latéraux, appareil spécifique, réfection | HAG-FD ; HAGUK-FB ; AUTOCAR-FC |
| Surchauffe destructrice, jauge d'origine FD peu fiable | AFX |
| Vase séparateur d'air en plastique qui se fend | HAG-FD |
| Environ 60 durites de dépression, second turbo vers 4 500 tr/min, faisceau cassant | HAG-FD (67 durites, 4 500 tr/min, faisceau) ; AFX (environ 60) |
| Consommation d'huile normale, niveau à suivre, vidanges rapprochées ; manque d'huile = moteur moins rond, segments | HAG-FD ; AUTOCAR-FC |
| Fumée blanche = liquide qui passe ; fumée après 5 minutes = refuser | HAGUK-FB ; AFX |
| FD moins sujette à la rouille (galvanisé), imports sans protection ; zones FD | AFX ; HAG-FD |
| Rouille FB : passages de roue, ailes intérieures, bas de caisse, planchers, bas de portes, pare-brise, coffre, ancrages | HAGUK-FB |
| Rouille FC : bas de caisse (toit ouvrant), cadre de lunette de hayon, base d'antenne, passages de roue | AUTOCAR-FC |
| Rarement d'origine, moteurs à pistons greffés | AFX ; AUTOCAR-FC ; HAG-FD |
| FC : synchros, silentblocs arrière, peinture | AUTOCAR-FC |

### Avant → après
- nom : « Mazda RX-7 (FD) » → « Mazda RX-7 (SA/FB, FC, FD) » (JBS-RX7).
- annees : [1985, 2002] → [1978, 2002] (JBS-RX7, HAGUK-FB).
- generations : « FC (1985-92), FD (1992-2002) » → « SA22C/FB (1978-85), FC3S (1985-92, cabriolet FC3C), FD3S (1991-2002) ». La FD sort en décembre 1991 au Japon (JBS-RX7, AFX) ; Hagerty US dit 1992.
- motifs : `rx-?7` → `\brx[- ]?7\b`. Bug réel : « Mazda RX 7 » (avec espace), écriture courante, n'était pas détecté. Les bornes de mot évitent d'attraper autre chose.
- problème 1 (apex) : conservé, précisé (joints latéraux, appareil spécifique).
- problème 2 « Biturbo séquentiel et durites, surchauffe » : scindé en surchauffe (critique) et biturbo FD (important), avec les signes à la visite.
- problème 3 « les voitures d'origine valent bien plus » : la surcote n'est chiffrée par aucune source lue ; reformulé en « rarement d'origine, juger la qualité des modifications ».
- ajoutés : consommation d'huile, fumée blanche, rouille par génération, points faibles FC.
- rouille : 2 zones génériques → 8 zones par génération.
- a_verifier : 3 → 5.
- sources : [] → 4.
- prix_repere : laissé null (voir doutes).

### Non vérifié / doutes
- « Import Japon : kilométrage justifié » : aucune source lue ne parle de compteurs trafiqués. Retiré ; reste un contrôle générique des documents d'import.
- TCV https://www.theclassicvaluer.com/cars/mazda/rx-7 affiche une médiane de 21 758 GBP depuis 2020 (591 ventes), toutes générations (voitures de 1979 à 2003). Non utilisée : `prix_repere` est multiplié par (1 + bonus) et la version `fd` a un bonus de 1,0, donc une médiane dominée par les FD donnerait une FD à 43 500 GBP. À décider par le chef de projet.
- La clé de version `fd` utilise des années (1993 à 2002) dans le titre : une FD de 1992 n'est pas reconnue par l'année seule. Non modifié (la FC cabriolet existe encore en 1992).

---

## 2. toyota-mr2-sw20

### Incohérence
Nom « (SW20) », années 1989-99, mais les motifs `mr2` / `mr-2` attrapent aussi l'AW11 (1984-89) et la ZZW30 (1999-2007). Fiche élargie aux trois générations.

### Affirmation → source
| Affirmation | Source |
|---|---|
| AW11 1984-89 ; T-bar en octobre 1985 ; mise à jour fin 1986 | HAGUK-AW11 |
| SW20 1989-99, révisions 1 à 5 avec dates | CW-SW20 |
| ZZW30 (MR-S au Japon) du 12 octobre 1999 à 2007 | JBS-W30 |
| AW11 : rouille (bas de caisse, points de levage, arches arrière, pieds A et B, traverse, pare-brise, berceau) | HAGUK-AW11 |
| SW20 : bas de caisse arrière (mousse), arches, barres de renfort, supports de phares | CW-SW20 |
| ZZW30 : pré-catalyseurs, signes, restylées toujours touchées | AUTOCAR-MR2 ; JBS-W30 |
| 3S-GTE : joint fibre rév. 1-2, turbo à axe céramique, tendeur hydraulique | CW-SW20 |
| Courroie AW11 60 000 miles / 6 ans ; SW20 souvent oubliée, accès serré | HAGUK-AW11 ; CW-SW20 |
| Toit en T qui fuit, joints très chers (SW20) ; écoulements bouchés (AW11) | CW-SW20 ; HAGUK-AW11 |
| AW11 : 5e qui saute (C50 avant 1987), synchros 1re/2e | HAGUK-AW11 |
| ZZW30 : étriers et câbles arrière, berceau arrière caché | AUTOCAR-MR2 |
| Géométrie revue en 1992 contre le survirage ; peinture rouge, vernis | CW-SW20 |
| Turbo non vendue officiellement en Europe / au Royaume-Uni | CW-SW20 |

### Avant → après
- nom : « Toyota MR2 (SW20) » → « Toyota MR2 (AW11, SW20, ZZW30) ».
- annees : [1989, 1999] → [1984, 2007].
- generations : « SW20 (1989-99), révisions 1 à 5 » → trois générations.
- motifs : ajout de `toyota mr 2\b`. Bug réel : « Toyota MR 2 » (avec espace) n'était pas détecté. La marque est exigée car « mr 2 » seul est ambigu.
- « Boîte du Turbo (E153) : synchros et différentiel fragiles » → RETIRÉ. Classics World décrit l'E153 (Getrag) sans faiblesse ; rien trouvé qui le confirme.
- « Toit en T qui fuit, rouille aux arches arrière et bas de caisse » → scindé : toit (CW-SW20), rouille SW20 détaillée (critique).
- « Imports japonais nombreux : kilométrage à justifier » → remplacé par « Turbo jamais vendue neuve en Europe, donc import » dans a_verifier (CW-SW20). La partie kilométrage n'est confirmée nulle part.
- « Premières versions (rév. 1) plus pointues » → conservé, sourcé (révision de géométrie de 1992). Classics World cite aussi un spécialiste pour qui ce survirage est surtout un mythe.
- rouille « dessous du coffre avant » → gardé pour l'AW11 (HAGUK-AW11), non confirmé pour la SW20.
- ajoutés : rouille AW11, pré-catalyseurs ZZW30, 3S-GTE, courroie, boîte AW11, freins et berceau ZZW30.
- sources : [] → 4.

### Non vérifié / doutes
- prix_repere laissé null : TCV sépare les générations (3e génération : médiane 9 030 GBP sur 204 ventes, https://www.theclassicvaluer.com/cars/toyota/mr2-third-generation ; 1re génération affichée à 8 550 GBP dans un encart). Je n'ai pas pu lire de valeur pour la SW20, ni de valeur toutes générations.
- La clé `turbo` (+40 %) se déclenche aussi sur un titre d'AW11 ou de ZZW30 contenant « turbo » (kit TTE). Non modifié.

---

## 3. toyota-supra-mk4

### Incohérence
Nom « (A80) », années 1986-2002, générations A70 + A80, motif `supra` qui attrape aussi la Celica Supra (1978-86) et la GR Supra de 2019. Fiche élargie à A60/A70/A80, GR Supra exclue.

### Affirmation → source
| Affirmation | Source |
|---|---|
| Nom Supra depuis 1978 ; A80 de 1993 à 2002 ; ventes britanniques jusqu'en 1996 | CW-A80 ; CSC-A80 |
| A70 : 1986 (1986.5) à 1992 aux États-Unis, 1993 au titre de l'article | HAG-A70 |
| A60 = 2e génération, rouille autour du hayon et des tourelles arrière | RT-SUPRA |
| A70 : joint de culasse, serrage usine insuffisant | HAG-A70 ; RT-SUPRA |
| A80 : la plupart modifiées, souvent mal, beaucoup accidentées ; échappement décatalysé sur biturbo japonaise = surpression | CSC-A80 |
| Atmosphérique convertie au turbo | AUTOCAR-SUPRA |
| Second turbo vers 4 000 tr/min, diagnostics, actionneurs | CSC-A80 ; CW-A80 ; AUTOCAR-SUPRA |
| Turbos céramique plus petits sur les japonaises | CW-A80 ; CSC-A80 |
| Joints de queue de soupape, segments | AUTOCAR-SUPRA ; RT-SUPRA |
| Courroie 50 000 miles / 5 ans, facture lourde | CSC-A80 ; CW-A80 |
| Getrag 6 : remplacement très cher, synchro de 2e, volant moteur | CW-A80 ; AUTOCAR-SUPRA ; CSC-A80 |
| Rouille A70 : bac de batterie, passages de roue, jonction aile/bas de caisse, roue de secours | HAG-A70 |
| Rouille A80 : arches arrière, jupes, châssis, ancrages de ceinture, réservoir ; japonaises sans protection | CW-A80 |
| A70 : capteur de cliquetis (fil), compteur, vanne de chauffage | HAG-A70 |
| A80 : toit amovible qui fuit ; planche de bord fissurée | RT-SUPRA ; CSC-A80 |
| SZ / SZ-R atmosphériques, RZ / RZ-S / GZ biturbo, certaines SZ-R en boîte 6 | CSC-A80 |
| Voitures britanniques : prise d'air de capot, lave-phares, toit fixe | CW-A80 ; AUTOCAR-SUPRA |

### Avant → après
- nom : « Toyota Supra (A80) » → « Toyota Supra (A60, A70, A80) ».
- annees : [1986, 2002] → [1978, 2002].
- generations : « A70 (1986-93), A80 (1993-2002) » → « Celica Supra (1978-86, dont A60), A70 (1986-93), A80 (1993-2002) ».
- motifs : `supra` → `^(?!.*\b(gr|a9[01]|j29|mk ?5|mk ?v)\b).*supra`. Bug réel : une « Toyota GR Supra » (2019 et après) recevait cette fiche. Le filtre ne voit que les titres qui disent GR, A90, A91, J29, Mk5 ou MkV ; une GR Supra annoncée « Toyota Supra 3.0 » passe encore.
- versions[a80-tt].motif : `...|rz` → `...|bi-?turbo|...|\brz\b`. Deux bugs réels : (1) `rz` sans borne se déclenchait sur « schwarz » ou « marzo » et donnait +200 % à une A70 ; (2) le mot français « biturbo » n'était pas reconnu.
- « Majorité des A80 modifiées... atmosphériques rebadgées Turbo » → conservé, reformulé et sourcé. « Les voitures d'origine valent beaucoup plus » retiré du texte (non chiffré par les sources).
- « Imports japonais : compteurs reculés fréquents, documents d'export » (critique) → RETIRÉ : aucune page lue ne le dit.
- « Accidents de piste ou de rue » → fusionné dans le problème 2 (CSC-A80).
- a_verifier « Code châssis JZA80 et moteur 2JZ-GTE » → remplacé par les finitions (le code JZA80 est commun aux atmosphériques). « Boîte V160 » → « Getrag 6 rapports » : le code V160 n'apparaît pas dans les pages retenues. « Certificat d'export japonais (kilométrage) » → retiré.
- ajoutés : joint de culasse A70, turbos séquentiels, joints de soupape, courroie, boîte, rouille par génération.
- sources : [] → 4.

### Non vérifié / doutes
- Années exactes de la Celica Supra : je n'ai lu que « nom depuis 1978 » (CW-A80) et le début de l'A70 en 1986 (HAG-A70). Le code A40 de la 1re génération n'a été lu sur aucune page, donc non écrit.
- prix_repere laissé null. TCV https://www.theclassicvaluer.com/cars/Toyota/Supra : médiane 39 664 GBP depuis 2020 (655 ventes), mais toutes générations de 1979 à 2025, GR Supra comprise. Avec le bonus de 2,0, cela donnerait 119 000 GBP pour une A80 biturbo.
- La clé `a80-tt` se déclenche sur « a80 » ou « mk4 » seuls : une A80 atmosphérique reçoit le bonus « biturbo ». Et « twin turbo » attrape aussi l'A70 2.5 Twin Turbo japonaise. Hypothèse de travail, non modifiée, à trancher.
- Le filtre `gr` peut exclure à tort un titre qui contient le mot isolé « gr » (par exemple « Gr. A »).

---

## 4. toyota-celica-gt4

### Incohérence
Nom, années et motifs cohérents. Seule erreur de date : ST185 « 1990-93 ».

### Affirmation → source
| Affirmation | Source |
|---|---|
| ST165 1986-89, ST185 1989-93, ST205 1994-99 | FASTCAR ; JBS-CELICA (1er octobre 1986, septembre 1989, 2 février 1994) |
| Vidanges tous les 5 000 miles, fumée = turbo usé | FASTCAR ; EVO ; CCR-ST185 |
| Embrayage : 8 heures, moteur déposé | FASTCAR ; EVO |
| Super Strut ST205 : biellettes, réparation coûteuse | EVO ; FASTCAR |
| Supports de différentiel, tringlerie ; boîtes cassées si maltraitées | EVO ; CCR-ST185 |
| Refroidissement, échangeur air/eau, courroie | CCR-ST185 ; FASTCAR ; EVO |
| Fausses GT-Four | EVO |
| Radiateur de chauffage, capot aluminium ; garnitures ST185 rares | FASTCAR ; CCR-ST185 |
| Phares escamotables, accidents | EVO |
| Rouille : bas de caisse, arches, ancrages de jambes de force, toit ouvrant, points de levage, plancher, tuyaux de frein | EVO ; CCR-ST185 ; FASTCAR |
| Imports sans lave-phares | FASTCAR |
| Médiane 11 699 GBP depuis 2020, 84 ventes | https://www.theclassicvaluer.com/cars/toyota/celica-gt-four |

### Avant → après
- generations : « ST185 (1990-93) » → « ST185 (1989-93) ».
- motifs : `gt-?four` → `gt[- ]?four` ; `gt4\b` → `gt-?4\b` dans les deux autres. Bugs réels : « Celica GT Four » (espace) et « Celica GT-4 » (tiret) n'étaient pas détectés. L'espace n'est pas accepté devant le 4, sinon « GT 4 places » serait attrapé.
- « Joint de culasse et refroidissement du 3S-GTE (ST185) » → joint de culasse RETIRÉ (aucune source ne le cite pour la ST185) ; refroidissement gardé (CCR-ST185).
- « Turbo CT26 fatigué, viscocoupleur de différentiel central » → turbo gardé sans le code CT26 ; viscocoupleur RETIRÉ (Fast Car confirme un central visqueux sur ST205, mais aucune faiblesse).
- « Pièces spécifiques rares (carrosserie, intérieur) » → précisé : capot ST205, garnitures ST185.
- rouille « coupelles d'amortisseur (ST205) » → « ancrages de jambes de force », toutes générations (EVO).
- a_verifier « Transmission intégrale (pneus identiques) » → RETIRÉ, non confirmé.
- ajoutés : embrayage, Super Strut, supports de différentiel, fausses GT-Four, chauffage, phares.
- prix_repere : null → 11 699 GBP (TCV).
- sources : [] → 4.

### Non vérifié / doutes
- La médiane TCV mélange les trois générations ; avec le bonus ST205 de 0,5 le repère ST205 monte à 17 500 GBP.
- Le motif `gt[- ]?four` seul attrape aussi une Toyota Caldina GT-Four (import rare). Non modifié.
- classiccarreviews.co.uk est signé Keith Adams mais ses listes sont brèves ; je ne m'en sers que pour la ST185.

---

## 5. nissan-200sx

### Incohérence
Nom « S13/S14 », années 1989-2000, mais le motif `silvia` attrape aussi la S13 japonaise (1988) et la S15 (1999-2002). Erreur technique : la fiche attribuait le SR20DET à toute la gamme alors que la S13 européenne a le 1.8 CA18DET.

### Affirmation → source
| Affirmation | Source |
|---|---|
| S13 au Japon en 1988, Europe 1989-94, CA18DET ; S14 1994-2000, SR20DET ; S15 1999-2002 | BENZIN ; JBS-SILVIA |
| Drift, modifications, accidents, différentiel soudé ; origine très rare | AE-S14 ; BENZIN ; CC-S13 |
| Corrosion : longerons, bas de caisse, batterie, arches, coffre, ancrages, tourelles, plancher | BENZIN ; AE-S14 ; CC-S13 |
| CA18DET : courroie tous les 35 000 miles, rupture destructrice | CC-S13 |
| CA18DET : coussinets si lubrification négligée | BENZIN |
| SR20DET : arbres à cames, claquement du calage variable | AE-S14 |
| Turbo : joints, collecteur, fumée bleue, catalyseur supprimé ; turbos non d'origine | AE-S14 ; BENZIN |
| Synchros (2e et 3e), boîte 6 de la S15 | BENZIN ; AE-S14 ; CC-S13 |
| HICAS, silentblocs de berceau | BENZIN |
| Médiane 14 086 GBP depuis 2020, 36 ventes | https://www.theclassicvaluer.com/cars/nissan/200sx |

### Avant → après
- nom : « Nissan 200SX (S13/S14) » → « Nissan 200SX / Silvia (S13, S14, S15) ».
- annees : [1989, 2000] → [1988, 2002].
- generations : « S13 (1989-94), S14 (1994-99) » → avec moteurs et S15. Fin de la S14 : 2000 (BENZIN, titre AE-S14).
- « Chaîne de distribution du SR20DET bruyante, turbo T28 » → CORRIGÉ : le bruit au démarrage cité par Auto Express vient du calage variable, pas de la chaîne ; le code T28 n'est confirmé nulle part ; et la S13 européenne a un CA18DET à courroie.
- « Quasiment toutes utilisées en drift : châssis tordu... rare et chère » → conservé, reformulé (« très rare », sans « chère »).
- « Rouille des arches arrière, bas de caisse et coupelles » → précisé, passé en critique (BENZIN parle de corrosion perforante).
- a_verifier « Pneus usés de façon anormale » → intégré au point HICAS.
- ajoutés : CA18DET, SR20DET, turbo, boîte, HICAS.
- prix_repere : null → 14 086 GBP (TCV).
- sources : [] → 4.
- motifs et versions : inchangés.

### Non vérifié / doutes
- benzin.fr est un site d'enchères français sans auteur nommé ; il est recoupé par Auto Express et Car & Classic sauf pour les coussinets du CA18DET, le HICAS et la boîte de la S15 (source unique).
- L'intervalle de courroie du CA18DET (35 000 miles) vient d'un seul article (CC-S13).
- La médiane TCV porte sur 36 ventes seulement et sa page décrit le modèle « de 1975 à 2002 » : elle peut inclure des générations plus anciennes.
- `200 ?sx` attrape aussi la 200SX S12 (années 80) et `silvia` les Silvia plus anciennes. Rare, non modifié.

---

## 6. subaru-impreza-gt

### Incohérence
Nom « (GC8) », années 1993-2001 contre générations « 1993-2000 », et motif `impreza` qui attrape toutes les Impreza. Fiche élargie à la GD (2000-2007).

### Affirmation → source
| Affirmation | Source |
|---|---|
| WRX au Japon en 1992, Turbo au Royaume-Uni en 1994, GC8 jusqu'en 2000 | HAGUK-IMP ; CW-GC8 |
| GT Turbo importée en France en 1995 | RETRO |
| GD à partir de 2000-2001, jusqu'en 2007 | CW-GC8 ; INEWS (2000-2007) |
| Reprogrammation trop pauvre, piston fondu, bielles, cordons de segments | CW-GC8 ; HAGUK-IMP |
| Tourelles arrière GC8, réparation lourde | CW-GC8 ; HAGUK-IMP |
| Bas moteur, claquement de piston, joints de culasse, cache-culbuteurs | CW-GC8 ; HAGUK-IMP |
| GD : déjaugeage, cylindre n°4, cognement de bielle | CW-GD |
| 5e qui saute (GC8) ; boîte 5 de la WRX GD plus fragile que la 6 de la STI | CW-GC8 ; HAGUK-IMP ; CW-GD |
| Longerons avant déformables | CW-GC8 ; HAGUK-IMP |
| Séries limitées, garnitures spécifiques | HAGUK-IMP |
| Étriers grippés | CW-GC8 ; CW-GD |
| Rouille : arches, tourelles, bas de caisse arrière, lunette arrière ; GD arches et soubassement | CW-GC8 ; HAGUK-IMP ; CW-GD |
| Repère 18 000 à 20 000 EUR (GT Turbo, estimation 2025) | RETRO, rouverte : le tableau affiche toujours « 18 000 € - 20 000 € » |

### Avant → après
- nom : « ... (GC8) » → « ... (GC8, GD) ».
- annees : [1993, 2001] → [1992, 2007].
- generations : « GC8 (1993-2000) » → « GC8 (1992-2000, GT Turbo en France dès 1995), GD (2000-2007) ».
- versions[sti].motif : `sti|22b|p1` → `\bsti(?![a-z])|\b22b\b|\bp1\b`. Bug réel : `sti` sans borne se déclenchait sur « Castilla », « gestion », « question » et donnait +100 %.
- « Très souvent modifiée ; casse de pistons (ringlands) » → conservé et précisé.
- « Joint de culasse EJ20, rouille des arches arrière » → scindé ; la rouille des tourelles arrière devient un point critique.
- « STI importées du Japon : kilométrage et authenticité » → remplacé par les séries limitées (HAGUK-IMP). Le kilométrage n'est confirmé nulle part.
- ajoutés : GD, boîte, longerons, étriers.
- prix_repere : vérifié, inchangé.
- sources : retro.fr gardée + 3 guides.

### Non vérifié / doutes
- Le motif `impreza` attrape aussi les Impreza d'après 2007 et les versions non turbo (1.6, 1.8, 2.0 atmosphériques). Je ne l'ai pas restreint : aucun mot du titre ne permet de trier sans risque. À trancher.
- retro.fr est le blog d'un assureur ; il sert seulement au prix et à la date d'import en France.
- Intervalle de courroie de distribution : aucune valeur lue pour la GC8, donc rien d'écrit.
- « Papiers d'import pour une STI japonaise » reste un contrôle générique, sans source.
- INEWS ajoute des points GD que je n'ai pas repris faute de place : joint de culasse du 2.5 (2005 et après), supports de radiateur, amortisseurs arrière qui collent.

---

## Remarques transversales
- La base stockait les 6 fiches avec des points « imports japonais : kilométrage trafiqué » : aucune des pages lues ne le confirme, pour aucun modèle. Tous retirés.
- Le validateur ne teste que mon lot fusionné avec le dépôt. J'ai recoupé à la main avec les autres lots présents dans /tmp/fiches/out : pas de conflit.
- Incident : /tmp/fiches/work/build.py est partagé avec un autre agent (lot Honda). J'y ai écrit mon script au début, il a été réécrit par l'autre agent, puis j'ai relancé ce fichier deux fois par erreur (cela a régénéré ses sorties à partir de son propre script, sans autre effet). Si l'autre lot signale un script disparu vers 20 h 39, c'est moi. J'ai ensuite travaillé dans /tmp/fiches/work-verif-V2.
