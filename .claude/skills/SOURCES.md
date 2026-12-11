# Skills d'interface venus d'ailleurs

Ajoutés le 11/12/2026 (issue #104) à la demande de fye. Chaque SKILL.md a été lu en entier avant l'ajout. Aucun n'installe rien ni n'envoie rien hors du dépôt ; seul `unslop-anything` contient un script, lancé à la main.

| Skill | Sert à | Source (commit lu) | Licence | Changé chez nous |
|---|---|---|---|---|
| `frontend-design` | choix de typo, couleurs, mise en page, textes d'interface | anthropics/skills `c82f95b` | Apache 2.0 | rien |
| `accessibility-review` | audit WCAG 2.1 AA (contraste, clavier, cibles tactiles) | anthropics/knowledge-work-plugins, plugin design, `ac1fedc` | Apache 2.0 | lien vers CONNECTORS.md retiré (fichier absent ici) |
| `design-critique` | relecture d'un écran : hiérarchie, usage, cohérence | idem | Apache 2.0 | idem |
| `ux-copy` | boutons, messages d'erreur, états vides | idem | Apache 2.0 | idem |
| `design-system` | audit des couleurs, espacements et composants | idem | Apache 2.0 | idem |
| `web-design-guidelines` | revue du code HTML/CSS/JS contre une centaine de règles (accessibilité, formulaires, mobile) | vercel-labs/agent-skills `5a37a63`, règles figées (SHA-256 `d246b026…0234`) | MIT (README du dépôt) | section « mise à jour » remplacée : pas de téléchargement, une nouvelle version passe par une PR relue |
| `unslop-anything` | repère et corrige l'interface « faite par IA » : 33 règles statiques (champs sans étiquette, focus absent, cartes qui bougent au survol…) | npm `unslop-anything` 3.5.0 (erkamyaman/unslop-anything), `detect.js` SHA-256 `9f9f826e882d…` ; ajouté le 11/12/2026, issue #187, sur le oui de fye | MIT (LICENSE copié) | contient un détecteur Node (`scripts/detect.js`, lecture seule, sans réseau ni dépendance) ; installeur, hook et fichier Codex non copiés ; ligne « npx … hook » retirée. Réglages et exceptions : `.unslop-anything/` |

**Pour Vroum** : le style existant de chaque page est le brief (couleurs, typo, ton). `frontend-design` sert à mieux organiser dans ce style, pas à en changer.

Pas ajoutés (demandent d'installer ou de lancer un programme, ou source moins établie) : liste et raisons dans l'issue #104.
