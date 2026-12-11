// Calculs du tableau de bord de gestion (site/gestion.js). Lancé par tests/test_gestion.py : node tests/gestion_test.js
const assert = require("assert");
const G = require("../site/gestion.js");
const dep = (categorie, montant, payeur, date) => ({ id: categorie + montant, date: date || "2026-01-10", categorie, montant, payeur, note: "" });
const voiture = (o) => Object.assign({ id: "v1", titre: "190 E", modele: "Mercedes 190", pays: "FR", source: "annonce", etape: "achetee",
  estime: { achat: 5000, cout: 5500, revente: 8000, travaux: 2000 }, depenses: [], vente: null, journal: [], maj: "2026-01-01T00:00:00Z" }, o);
const tests = {
  jours() { assert.strictEqual(G.jours("2026-01-01", "2026-01-31"), 30); assert.strictEqual(G.jours("", "2026-01-31"), null); assert.strictEqual(G.jours("hier", "2026-01-31"), null); },
  cout_reel_et_travaux_a_part() {
    const v = voiture({ depenses: [dep("achat", 5000, "fye"), dep("papiers", 300, "fye"), dep("travaux", 900, "Jerem")] });
    assert.strictEqual(G.coutReel(v), 6200); assert.strictEqual(G.coutHorsTravaux(v), 5300);
    const b = G.bilanVoiture(v, "2026-02-09");
    assert.strictEqual(b.ecart_cout, -200);            // 5 300 réels hors travaux contre 5 500 estimés
    assert.strictEqual(b.depassement_travaux, 0); assert.strictEqual(b.jours_stock, 30); assert.strictEqual(b.marge, null);
    assert.strictEqual(b.marge_estimee, 2500);
  },
  depassement_de_la_reserve() {
    const v = voiture({ depenses: [dep("achat", 5000, "fye"), dep("travaux", 2600, "fye")] });
    assert.strictEqual(G.bilanVoiture(v, "2026-02-09").depassement_travaux, 600);
  },
  pas_d_ecart_de_cout_avant_l_achat() { assert.strictEqual(G.bilanVoiture(voiture({ etape: "contactee" }), "2026-02-09").ecart_cout, null); },
  marge_d_une_vendue() {
    const v = voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye"), dep("travaux", 1000, "Jerem")], vente: { date: "2026-03-11", prix: 8200, encaisse_par: "fye" } });
    const b = G.bilanVoiture(v, "2026-12-01");
    assert.strictEqual(b.marge, 2200); assert.strictEqual(b.marge_avant_travaux, 3200); assert.strictEqual(b.ecart_revente, 200); assert.strictEqual(b.jours_stock, 60);
  },
  vendue_sans_prix_ne_compte_pas() { assert.strictEqual(G.margeRealisee([voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye")] })]), 0); },
  tresorerie() {
    const L = [voiture({ depenses: [dep("achat", 5000, "fye")] }), voiture({ id: "v2", etape: "contactee", depenses: [dep("autre", 80, "fye")] }),
      voiture({ id: "v3", etape: "vendue", depenses: [dep("achat", 3000, "fye")], vente: { date: "2026-02-01", prix: 4000, encaisse_par: "fye" } }),
      voiture({ id: "v4", etape: "abandonnee", depenses: [dep("achat", 9999, "fye")] })];
    assert.strictEqual(G.tresorerieImmobilisee(L), 5000); assert.strictEqual(G.margeRealisee(L), 1000);
  },
  bilan_par_modele() {
    const L = [voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye")], vente: { date: "2026-02-09", prix: 6000, encaisse_par: "fye" } }),
      voiture({ id: "v2", etape: "vendue", depenses: [dep("achat", 5000, "fye")], vente: { date: "2026-03-11", prix: 5500, encaisse_par: "fye" } }),
      voiture({ id: "v3", modele: "MX-5", etape: "vendue", depenses: [dep("achat", 4000, "fye")], vente: { date: "2026-01-20", prix: 3400, encaisse_par: "fye" } }),
      voiture({ id: "v4", modele: "MX-5" })];
    const B = G.bilanPar(L, "modele");
    assert.deepStrictEqual(B.map(b => [b.cle, b.voitures, b.marge, b.marge_pct, b.jours_moyens]), [["Mercedes 190", 2, 1500, 15, 45], ["MX-5", 1, -600, -15, 10]]);
  },
  comptes_associes_benefice_partage() {
    // fye avance 5 000, Jerem 1 000 ; vendue 8 000 encaissés par fye ; bénéfice 2 000, moitié chacun.
    const v = voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye"), dep("travaux", 1000, "Jerem")], vente: { date: "2026-03-01", prix: 8000, encaisse_par: "fye" } });
    const c = G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 });
    assert.strictEqual(c.associes.fye.solde, 2000); assert.strictEqual(c.associes.Jerem.solde, -2000);
    assert.deepStrictEqual(c.reglement, { de: "fye", a: "Jerem", montant: 2000 });   // Jerem récupère 1 000 avancés + 1 000 de bénéfice
    assert.strictEqual(c.associes.fye.solde + c.associes.Jerem.solde, 0);
  },
  comptes_associes_perte_partagee() {
    const v = voiture({ etape: "vendue", depenses: [dep("achat", 6000, "fye")], vente: { date: "2026-03-01", prix: 5000, encaisse_par: "Jerem" } });
    const c = G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 });
    assert.deepStrictEqual(c.reglement, { de: "Jerem", a: "fye", montant: 5500 });   // fye récupère 6 000 moins sa moitié de la perte
  },
  comptes_associes_en_cours_rien_n_est_du() {
    const c = G.comptesAssocies([voiture({ depenses: [dep("achat", 5000, "fye"), dep("papiers", 200, "Jerem")] })], { fye: 0.5, Jerem: 0.5 });
    assert.strictEqual(c.associes.fye.avance_en_cours, 5000); assert.strictEqual(c.associes.Jerem.avance_en_cours, 200); assert.strictEqual(c.reglement, null);
  },
  comptes_associes_payeur_inconnu() {
    const c = G.comptesAssocies([voiture({ depenses: [dep("achat", 5000, "")] })], { fye: 0.5, Jerem: 0.5 });
    assert.strictEqual(c.non_attribue, 5000); assert.strictEqual(c.reglement, null);
  },
  a_faire_ordre() {
    const L = [voiture({ id: "a", action: "Appeler", echeance: "2026-02-20" }), voiture({ id: "b", action: "Relancer la douane", echeance: "2026-02-01" }),
      voiture({ id: "c", etape: "reperee" }), voiture({ id: "d", etape: "vendue", action: "x" }),
      voiture({ id: "e", etape: "en-vente", action: "Baisser le prix", depenses: [dep("achat", 5000, "fye", "2025-10-01")] })];
    const T = G.aFaire(L, "2026-02-10");
    assert.deepStrictEqual(T.map(t => [t.id, t.type]), [["b", "retard"], ["e", "stock"], ["a", "action"], ["e", "action"], ["c", "sans-action"]]);
    assert.strictEqual(T[0].retard, 9);
  },
  nettoyer_un_import() {
    const v = G.nettoyer({ id: "x", titre: "<img src=x onerror=1>".repeat(20), url: "javascript:alert(1)", etape: "volee", estime: { cout: "5000" },
      depenses: [{ categorie: "pot-de-vin", montant: -50, date: "demain" }, "n'importe quoi"], vente: { prix: 0 }, journal: "non", inconnu: 1 });
    assert.strictEqual(v.url, ""); assert.strictEqual(v.etape, "reperee"); assert.strictEqual(v.estime.cout, 0); assert.strictEqual(v.titre.length, 120);
    assert.deepStrictEqual(v.depenses, [{ id: "", date: "", categorie: "autre", montant: 0, payeur: "", note: "" }]);
    assert.strictEqual(v.vente, null); assert.deepStrictEqual(v.journal, []); assert.strictEqual(v.inconnu, undefined);
    assert.strictEqual(G.nettoyer(null), null); assert.strictEqual(G.nettoyer({ titre: "sans id" }), null);
  },
  fusionner_la_plus_recente_gagne() {
    const locales = [voiture({ id: "a", titre: "ancienne", maj: "2026-01-01T00:00:00Z" }), voiture({ id: "b", titre: "la mienne", maj: "2026-03-01T00:00:00Z" })];
    const r = G.fusionner(locales, [voiture({ id: "a", titre: "nouvelle", maj: "2026-02-01T00:00:00Z" }), voiture({ id: "b", titre: "la sienne", maj: "2026-02-01T00:00:00Z" }), voiture({ id: "c" }), 42]);
    assert.deepStrictEqual([r.ajoutees, r.remplacees, r.gardees, r.rejetees], [1, 1, 1, 1]);
    assert.deepStrictEqual(r.voitures.map(v => v.titre), ["nouvelle", "la mienne", "190 E"]);
    assert.strictEqual(G.fusionner(locales, "pas une liste").voitures.length, 2);
  },
};
let rates = 0;
for (const [nom, f] of Object.entries(tests)) { try { f(); } catch (e) { rates++; console.error("ÉCHEC " + nom + " : " + e.message); } }
console.log(`${Object.keys(tests).length - rates}/${Object.keys(tests).length} tests de gestion passent`);
process.exit(rates ? 1 : 0);
