// Calculs des micro-animations (site/mouvement.js). Lancé par tests/test_gestion.py : node tests/mouvement_test.js
const assert = require("assert");
const M = require("../site/mouvement.js");
const NB = " ", MOINS = "−";
const tests = {
  lit_un_montant_signe_avec_son_unite() {
    const p = M.lireNombre("+2" + NB + "300" + NB + "€");
    assert.strictEqual(p.valeur, 2300); assert.strictEqual(p.sep, NB); assert.strictEqual(p.dec, 0);
    assert.strictEqual(M.lireNombre(MOINS + "1" + NB + "300" + NB + "€").valeur, -1300);
    assert.strictEqual(M.lireNombre("30 jours").valeur, 30);
    assert.strictEqual(M.lireNombre("12").valeur, 12);
    assert.strictEqual(M.lireNombre("4,5 %").valeur, 4.5);
  },
  ne_compte_pas_un_modele_ni_une_annee_ni_un_texte() {
    assert.strictEqual(M.lireNombre("Peugeot 205 GTI"), null);
    assert.strictEqual(M.lireNombre("1989"), null);
    assert.strictEqual(M.lireNombre("–"), null);
    assert.strictEqual(M.lireNombre("pas encore achetée"), null);
    assert.strictEqual(M.lireNombre(""), null);
  },
  reecrit_dans_le_meme_habit() {
    const p = M.lireNombre("+2" + NB + "300" + NB + "€");
    assert.strictEqual(M.ecrireNombre(p, 2300), "+2" + NB + "300" + NB + "€");
    assert.strictEqual(M.ecrireNombre(p, 950), "+950" + NB + "€");
    assert.strictEqual(M.ecrireNombre(p, -400), MOINS + "400" + NB + "€");   // en partant d'un ancien chiffre négatif
    const n = M.lireNombre(MOINS + "1" + NB + "300" + NB + "€");
    assert.strictEqual(M.ecrireNombre(n, -1300), MOINS + "1" + NB + "300" + NB + "€");
    assert.strictEqual(M.ecrireNombre(n, 0), "0" + NB + "€");
    assert.strictEqual(M.ecrireNombre(M.lireNombre("4,5 %"), 1.2), "1,2 %");
    assert.strictEqual(M.ecrireNombre(M.lireNombre("30 jours"), 7), "7 jours");
  },
  compte_de_l_ancien_au_nouveau_et_finit_juste() {
    assert.strictEqual(M.entre(0, 2300, 0), 0);
    assert.strictEqual(M.entre(0, 2300, 1), 2300);
    assert.strictEqual(M.entre(0, 2300, 2), 2300);
    const mi = M.entre(1000, 2000, 0.5);
    assert.ok(mi > 1500 && mi < 2000, "freiné : plus de la moitié du chemin à mi-temps (" + mi + ")");
    assert.strictEqual(M.entre(2000, 1000, 1), 1000);
    assert.strictEqual(M.entre(0, 4.5, 0.5, 1), +M.entre(0, 4.5, 0.5, 1).toFixed(1));
  },
  ressort_rebondit_puis_se_pose() {
    const r = M.ressort(170, 14);
    assert.strictEqual(r.valeurs[0], 0); assert.strictEqual(r.valeurs[r.valeurs.length - 1], 1);
    assert.ok(Math.max(...r.valeurs) > 1.01, "un léger dépassement (rebond)");
    assert.ok(Math.max(...r.valeurs) < 1.2, "pas un rebond de dessin animé");
    assert.ok(r.duree > 300 && r.duree < 1500, "durée " + r.duree + " ms");
    assert.ok(/^linear\(0, [\d., ]+, 1\)$/.test(r.css));
    const lourd = M.ressort(100, 40);   // sur-amorti : aucun dépassement
    assert.ok(Math.max(...lourd.valeurs) <= 1);
  },
  fiche_part_du_centre_et_de_la_taille_de_la_carte() {
    const g = M.depuis({ left: 20, top: 500, width: 200, height: 60 }, { left: 100, top: 100, width: 600, height: 400 });
    assert.strictEqual(g.dx, 120 - 400); assert.strictEqual(g.dy, 530 - 300);
    assert.strictEqual(g.cote, 200); assert.strictEqual(g.haut, 170); assert.strictEqual(g.bas, 170);
    const grande = M.depuis({ left: 0, top: 0, width: 900, height: 900 }, { left: 100, top: 100, width: 600, height: 400 });
    assert.strictEqual(grande.cote, 0); assert.strictEqual(grande.haut, 0);   // jamais de rognage négatif
  },
};
let ko = 0;
for (const [nom, f] of Object.entries(tests)) { try { f(); } catch (e) { ko++; console.error("ÉCHEC " + nom + " : " + e.message); } }
console.log(`${Object.keys(tests).length - ko}/${Object.keys(tests).length} tests de mouvement OK`);
process.exit(ko ? 1 : 0);
