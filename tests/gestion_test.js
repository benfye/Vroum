// Calculs du tableau de bord de gestion (site/gestion.js). Lancé par tests/test_gestion.py : node tests/gestion_test.js
const assert = require("assert");
const G = require("../site/gestion.js");
const dep = (categorie, montant, payeur, date) => ({ id: categorie + montant, date: date || "2026-01-10", categorie, montant, payeur, note: "" });
const voiture = (o) => Object.assign({ id: "v1", titre: "190 E", modele: "Mercedes 190", pays: "FR", source: "annonce", etape: "achetee",
  estime: { achat: 5000, cout: 5500, revente: 8000, travaux: 2000 }, depenses: [], vente: null, journal: [], maj: "2026-01-01T00:00:00Z" }, o);
const tests = {
  pluriel_au_vrai_nombre() {   // règles Apple (#128) : « 1 voiture », « 3 voitures », jamais « voiture(s) »
    assert.strictEqual(G.pluriel(0, "voiture"), "0 voiture"); assert.strictEqual(G.pluriel(1, "chose"), "1 chose");
    assert.strictEqual(G.pluriel(3, "voiture vendue", "voitures vendues"), "3 voitures vendues");
  },
  nombre_espace_insecable_et_vrai_moins() {
    assert.strictEqual(G.nombre(22720), "22\u00a0720"); assert.strictEqual(G.nombre(-1300.4), "\u22121\u00a0300"); assert.strictEqual(G.nombre(5), "5");
  },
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
      voiture({ id: "v4", etape: "abandonnee" })];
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
  fusionner_ne_perd_la_saisie_de_personne() {
    // fye ajoute une dépense le 08 ; Jerem, parti d'une copie du 07, note le journal le 09 ; fye importe le fichier de Jerem.
    const base = voiture({ id: "a", depenses: [dep("achat", 5000, "fye")], maj: "2026-12-07T10:00:00.000Z" });
    const fye = voiture({ id: "a", depenses: [dep("achat", 5000, "fye"), dep("travaux", 800, "fye")], maj: "2026-12-08T10:00:00.000Z" });
    const jerem = Object.assign({}, base, { action: "Rappeler", journal: [{ date: "2026-12-09", auteur: "Jerem", texte: "Vu le vendeur" }], maj: "2026-12-09T10:00:00.000Z" });
    const r = G.fusionner({ voitures: [G.nettoyer(fye)] }, { voitures: [jerem] });
    assert.strictEqual(G.coutReel(r.voitures[0]), 5800); assert.strictEqual(r.voitures[0].journal.length, 1); assert.strictEqual(r.voitures[0].action, "Rappeler");
    assert.deepStrictEqual([r.ajoutees, r.mises_a_jour, r.inchangees, r.rejetees], [0, 1, 0, 0]);
  },
  fusionner_une_depense_retiree_ne_revient_pas() {
    const moi = G.nettoyer(voiture({ id: "a", depenses: [dep("achat", 5000, "fye")], retires: ["travaux800"], maj: "2026-12-09T10:00:00.000Z" }));
    const lui = voiture({ id: "a", depenses: [dep("achat", 5000, "fye"), dep("travaux", 800, "fye")], maj: "2026-12-08T10:00:00.000Z" });
    assert.strictEqual(G.coutReel(G.fusionner({ voitures: [moi] }, { voitures: [lui] }).voitures[0]), 5000);
  },
  fusionner_ajoute_rejette_et_laisse_l_identique() {
    const a = G.nettoyer(voiture({ id: "a" }));
    const r = G.fusionner({ voitures: [a] }, { voitures: [voiture({ id: "a" }), voiture({ id: "c" }), 42] });
    assert.deepStrictEqual([r.ajoutees, r.mises_a_jour, r.inchangees, r.rejetees], [1, 0, 1, 1]);
    assert.strictEqual(G.fusionner({ voitures: [a] }, "pas un objet").voitures.length, 1);
  },
  fusionner_une_voiture_supprimee_ne_revient_pas() {
    const vieille = voiture({ id: "a", maj: "2026-12-01T00:00:00.000Z" });
    const r = G.fusionner({ voitures: [], supprimees: { a: "2026-12-05T00:00:00.000Z" } }, { voitures: [vieille] });
    assert.strictEqual(r.voitures.length, 0);
    const r2 = G.fusionner({ voitures: [], supprimees: { a: "2026-12-05T00:00:00.000Z" } }, { voitures: [voiture({ id: "a", maj: "2026-12-06T00:00:00.000Z" })] });
    assert.strictEqual(r2.voitures.length, 1);   // l'autre l'a modifiée après la suppression : on la garde
    const r3 = G.fusionner({ voitures: [G.nettoyer(vieille)] }, { voitures: [], supprimees: { a: "2026-12-05T00:00:00.000Z" } });
    assert.strictEqual(r3.voitures.length, 0);
  },
  abandonnee_apres_achat_la_perte_se_partage() {
    const v = voiture({ etape: "abandonnee", depenses: [dep("achat", 10000, "fye")] });
    const c = G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 });
    assert.deepStrictEqual(c.reglement, { de: "Jerem", a: "fye", montant: 5000 });
    assert.strictEqual(G.margeRealisee([v]), -10000); assert.strictEqual(G.tresorerieImmobilisee([v]), 0);
  },
  une_vente_saisie_compte_quelle_que_soit_l_etape() {
    const v = voiture({ etape: "en-vente", depenses: [dep("achat", 5000, "fye")], vente: { date: "2026-03-01", prix: 7000, encaisse_par: "Jerem" } });
    assert.strictEqual(G.margeRealisee([v]), 2000); assert.strictEqual(G.tresorerieImmobilisee([v]), 0);
    assert.deepStrictEqual(G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 }).reglement, { de: "Jerem", a: "fye", montant: 6000 });
  },
  un_reglement_fait_solde_les_comptes() {
    const v = voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye"), dep("travaux", 1000, "Jerem")], vente: { date: "2026-03-01", prix: 8000, encaisse_par: "fye" } });
    const c = G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 }, [{ id: "r1", de: "fye", a: "Jerem", montant: 1500 }]);
    assert.deepStrictEqual(c.reglement, { de: "fye", a: "Jerem", montant: 500 });
    assert.strictEqual(G.comptesAssocies([v], { fye: 0.5, Jerem: 0.5 }, [{ id: "r1", de: "fye", a: "Jerem", montant: 2000 }]).reglement, null);
  },
  fusionner_reunit_les_reglements() {
    const r = G.fusionner({ voitures: [], reglements: [{ id: "r1", date: "2026-03-02", de: "fye", a: "Jerem", montant: 100 }] },
      { voitures: [], reglements: [{ id: "r1", date: "2026-03-02", de: "fye", a: "Jerem", montant: 100 }, { id: "r2", de: "x", a: "y", montant: 5 }, { montant: 9 }] });
    assert.strictEqual(r.reglements.length, 2);
  },
  par_etape_dans_l_ordre() {
    const E = G.parEtape([voiture({ etape: "achetee" }), voiture({ id: "v2", etape: "achetee" }), voiture({ id: "v3", etape: "vendue" }), { etape: "inconnue" }]);
    assert.strictEqual(E.length, G.ETAPES.length); assert.strictEqual(E[0].etape, "reperee");
    assert.strictEqual(E.find(e => e.etape === "achetee").n, 2); assert.strictEqual(E.find(e => e.etape === "vendue").n, 1);
    assert.strictEqual(E.reduce((s, e) => s + e.n, 0), 3);   // une étape inconnue n'est comptée nulle part
    assert.strictEqual(G.parEtape(null).every(e => e.n === 0), true);
  },
  flux_mensuels_sorti_encaisse_et_solde_cumule() {
    const v1 = voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye"), dep("travaux", 500, "Jerem")], vente: { date: "2026-03-10", prix: 8000, encaisse_par: "fye" } });
    v1.depenses[0].date = "2025-12-20"; v1.depenses[1].date = "2026-02-05";
    const v2 = voiture({ id: "v2", etape: "achetee", depenses: [dep("achat", 3000, "fye")] }); v2.depenses[0].date = "2026-03-01";
    const F = G.fluxMensuels([v1, v2], "2026-03-15", 3);
    assert.deepStrictEqual(F.map(x => x.mois), ["2026-01", "2026-02", "2026-03"]);
    assert.strictEqual(F[0].solde, -5000);              // l'achat de décembre compte dans le solde de départ
    assert.strictEqual(F[1].sorti, 500); assert.strictEqual(F[1].solde, -5500);
    assert.strictEqual(F[2].sorti, 3000); assert.strictEqual(F[2].encaisse, 8000); assert.strictEqual(F[2].solde, -500);
    assert.deepStrictEqual(G.fluxMensuels([v1], "2026-01-31", 13)[0].mois, "2025-01");   // passage d'année
    assert.deepStrictEqual(G.fluxMensuels([v1], "", 3), []);
    assert.strictEqual(G.fluxMensuels([v1], "2026-02-28", 2)[1].encaisse, 0);   // vente future ignorée
  },
  activite_recente_triee() {
    const v1 = voiture({ etape: "vendue", depenses: [dep("achat", 5000, "fye")], vente: { date: "2026-03-10", prix: 8000, encaisse_par: "Jerem" } });
    v1.depenses[0].date = "2026-01-02";
    const v2 = voiture({ id: "v2", depenses: [Object.assign(dep("transport", 700, "Jerem"), { date: "2026-02-01" }), Object.assign(dep("autre", 9, "fye"), { date: "pas une date" })] });
    const A = G.activite([v1, v2], 5);
    assert.deepStrictEqual(A.map(a => a.type + ":" + a.montant), ["vente:8000", "depense:-700", "depense:-5000"]);
    assert.strictEqual(G.activite([v1, v2], 1).length, 1);
  },
  recherche_et_filtres() {
    const L = [voiture({ id: "a", titre: "Peugeot 205 GTI", responsable: "fye", action: "Appeler", echeance: "2026-01-05", etape: "contactee" }),
      voiture({ id: "b", titre: "Clio Williams", modele: "Renault Clio", responsable: "Jerem", journal: [{ date: "2026-01-01", auteur: "fye", texte: "Bas de caisse rouillé" }] }),
      voiture({ id: "c", titre: "Citroën AX", etape: "vendue", vente: { date: "2026-01-02", prix: 4000, encaisse_par: "fye" } }),
      voiture({ id: "d", titre: "Golf", etape: "abandonnee", action: "Rappeler", echeance: "2026-01-01" })];
    const ids = f => G.filtrer(L, f, "2026-01-10").map(v => v.id).join("");
    assert.strictEqual(ids({}), "abcd");
    assert.strictEqual(ids({ q: "citroen" }), "c");              // sans accent ni majuscule
    assert.strictEqual(ids({ q: "rouille" }), "b");              // cherche aussi dans le journal
    assert.strictEqual(ids({ q: "renault williams" }), "b");     // tous les mots, n'importe où
    assert.strictEqual(ids({ qui: "Jerem" }), "b");
    assert.strictEqual(ids({ qui: "personne" }), "cd");
    assert.strictEqual(ids({ retard: true }), "a");              // une abandonnée n'est jamais en retard
    assert.strictEqual(ids({ actives: true }), "ab");
  },
  tri_des_voitures() {
    const j = "2026-03-01";
    const L = [voiture({ id: "a", action: "x", echeance: "2026-03-20", depenses: [dep("achat", 5000, "fye", "2026-02-20")], maj: "2026-02-01T00:00:00Z" }),
      voiture({ id: "b", action: "y", echeance: "2026-02-25", depenses: [dep("achat", 5000, "fye", "2026-01-01")], maj: "2026-02-03T00:00:00Z" }),
      voiture({ id: "c", etape: "reperee", estime: { achat: 1000, cout: 1000, revente: 9000, travaux: 0 }, maj: "2026-02-02T00:00:00Z" }),
      voiture({ id: "d", action: "z", echeance: "2026-03-05", depenses: [dep("achat", 5000, "fye", "2026-02-27")] })];
    const ordre = m => G.trier(L, m, j).map(v => v.id).join("");
    assert.strictEqual(ordre("urgence"), "bdac");   // b en retard, puis échéances proches, sans échéance en dernier
    assert.strictEqual(ordre("benefice"), "cabd");  // c : 8 000 estimés ; les autres 2 500, ordre d'origine gardé
    assert.strictEqual(ordre("stock"), "badc");     // c pas achetée : en dernier
    assert.strictEqual(ordre("recent"), "bcad");
  },
  etape_suivante() {
    assert.strictEqual(G.etapeSuivante("reperee"), "contactee");
    assert.strictEqual(G.etapeSuivante("travaux"), "en-vente");
    assert.strictEqual(G.etapeSuivante("en-vente"), null);
    assert.strictEqual(G.etapeSuivante("inconnue"), null);
  },
  echelle_ronde_qui_encadre() {
    const E = G.echelle(3200, 14060);
    assert.strictEqual(E.de, 2500); assert.strictEqual(E.a, 15000); assert.strictEqual(E.pas, 2500);
    assert.deepStrictEqual(E.graduations, [2500, 5000, 7500, 10000, 12500, 15000]);
    assert.ok(E.graduations.length <= 6);
    const F = G.echelle(5000, 5000);                    // un seul prix : l'axe garde une largeur
    assert.ok(F.a > F.de && F.de <= 5000 && F.a >= 5000);
    assert.deepStrictEqual(G.echelle(NaN, 3).graduations, [0, 1000]);
    const H = G.echelle(9000, 1200);                    // bornes inversées
    assert.ok(H.de <= 1200 && H.a >= 9000);
  },
  mouvement_des_30_jours() {
    const v1 = voiture({ cree: "2026-03-05", depenses: [Object.assign(dep("achat", 5000, "fye"), { date: "2026-03-02" }), Object.assign(dep("travaux", 400, "fye"), { date: "2026-01-02" })],
      vente: { date: "2026-03-20", prix: 6000, encaisse_par: "fye" }, etape: "vendue" });
    const v2 = voiture({ id: "v2", cree: "2026-01-05", depenses: [Object.assign(dep("transport", 300, "Jerem"), { date: "2026-03-25" })] });
    const M = G.mouvement([v1, v2], "2026-03-31");
    assert.strictEqual(M.suivies, 1);                   // v2 suivie il y a plus de 30 jours
    assert.strictEqual(M.depense, 5300);                // les 400 € de janvier sont hors période
    assert.strictEqual(M.ventes, 1); assert.strictEqual(M.benefice, 600);   // 6 000 − (5 000 + 400) : tous frais de la voiture
    assert.strictEqual(G.mouvement([v1, v2], "2026-03-31", 7).depense, 300);
    assert.deepStrictEqual(G.mouvement([], "2026-03-31"), { jours: 30, suivies: 0, depense: 0, ventes: 0, benefice: 0 });
  },
  origine_des_regles() {   // assistant papiers (#59)
    const P = require("../data/papiers.json");
    assert.strictEqual(G.origine("FR", P), "FR"); assert.strictEqual(G.origine("gb", P), "GB");
    assert.strictEqual(G.origine("ES", P), "UE"); assert.strictEqual(G.origine("DE", P), "UE"); assert.strictEqual(G.origine("BE", P), "UE");
    assert.strictEqual(G.origine("autre", P), null); assert.strictEqual(G.origine("", P), null);
  },
  papiers_d_une_voiture_anglaise_en_transport() {
    const P = require("../data/papiers.json");
    const v = voiture({ pays: "GB", etape: "transport", annee: 1999, papiers: { "titre-etranger": "2026-12-01" } });
    const r = G.papiers(v, P, "particulier", "2026-12-11");
    const ids = r.groupes.flatMap(g => g.items.map(d => d.id));
    assert.strictEqual(r.origine, "GB"); assert.strictEqual(r.collection, false);   // 27 ans : pas collection
    assert.ok(ids.includes("douane-gb") && ids.includes("ct-import") && ids.includes("conformite"));
    assert.ok(!ids.includes("quitus") && !ids.includes("csa-avant"));                   // pas d'UE ni d'achat en France
    assert.ok(!ids.includes("ffve") && !ids.includes("registre-achat"));                // ni collection, ni règles de société
    assert.strictEqual(r.faites, 1);
    const m = r.maintenant.map(d => d.id);
    assert.ok(m.includes("douane-gb") && m.includes("especes") && !m.includes("origine-gb"));   // étape en cours, et obligation oubliée
    assert.ok(!m.includes("titre-etranger") && !m.includes("carte-grise"));             // déjà faite, et pas encore le moment
    assert.ok(r.groupes.find(g => g.etape === "vue").items.find(d => d.id === "titre-etranger").fait);
    assert.ok(!r.groupes.find(g => g.etape === "vue").items.find(d => d.id === "origine-gb").en_retard);   // un conseil n'est pas « oublié »
    assert.ok(r.groupes.find(g => g.etape === "achetee").items.find(d => d.id === "especes").en_retard);  // une obligation, si
  },
  papiers_collection_societe_et_annee_inconnue() {
    const P = require("../data/papiers.json");
    const ids = r => r.groupes.flatMap(g => g.items.map(d => d.id));
    const c = G.papiers(voiture({ pays: "ES", etape: "reperee", annee: 1990 }), P, "societe", "2026-12-11");
    assert.strictEqual(c.collection, true);
    assert.ok(ids(c).includes("ffve") && ids(c).includes("quitus") && ids(c).includes("registre-achat") && !ids(c).includes("conformite"));
    assert.ok(c.maintenant.every(d => d.etape === "vue"));                               // repérée compte comme « avant d'acheter »
    const inc = G.papiers(voiture({ pays: "GB", etape: "papiers" }), P, "particulier", "2026-12-11");
    assert.strictEqual(inc.collection, null);
    const f = inc.groupes.flatMap(g => g.items).find(d => d.id === "ffve");
    assert.ok(f && f.selon_age && ids(inc).includes("conformite"));                     // âge inconnu : les deux cas, marqués
    assert.strictEqual(G.papiers(voiture({ pays: "HU", etape: "abandonnee" }), P, "particulier", "2026-12-11").maintenant.length, 0);
    assert.strictEqual(G.papiers(null, P, "particulier", "2026-12-11").total, 0);
  },
  papiers_reunis_a_la_fusion() {   // une case cochée sur l'autre appareil ne se perd pas (relecture du 11/12/2026)
    const a = G.nettoyer(voiture({ maj: "2026-12-10T00:00:00Z", papiers: { quitus: "2026-12-05", ffve: "2026-12-09" } }));
    const b = G.nettoyer(voiture({ maj: "2026-12-11T00:00:00Z", papiers: { quitus: "2026-12-07", "ct-import": "2026-12-11" } }));
    assert.deepStrictEqual(G.reunir(a, b).papiers, { quitus: "2026-12-05", ffve: "2026-12-09", "ct-import": "2026-12-11" });
  },
  papiers_garde_a_l_import() {
    const v = G.nettoyer(voiture({ annee: "1991", papiers: { "csa-avant": "2026-12-01", "<script>": "x", "quitus": "pas une date" } }));
    assert.strictEqual(v.annee, 0);                                                      // texte : rejeté
    assert.deepStrictEqual(v.papiers, { "csa-avant": "2026-12-01", "quitus": "2000-01-01" });
    assert.strictEqual(G.nettoyer(voiture({ annee: 1991 })).annee, 1991);
  },
};
let rates = 0;
for (const [nom, f] of Object.entries(tests)) { try { f(); } catch (e) { rates++; console.error("ÉCHEC " + nom + " : " + e.message); } }
console.log(`${Object.keys(tests).length - rates}/${Object.keys(tests).length} tests de gestion passent`);
process.exit(rates ? 1 : 0);
