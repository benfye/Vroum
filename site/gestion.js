/* Tableau de bord de gestion : calculs purs (sans page), testés par tests/gestion_test.js.
   Une voiture suivie : {id, titre, modele, pays, source, url, etape, responsable, action, echeance,
   estime:{achat, cout, revente, travaux}, depenses:[{id, date, categorie, montant, payeur, note}],
   vente:{date, prix, encaisse_par}|null, journal:[{date, auteur, texte}], cree, depuis, maj}.
   Montants en euros. Dates au format AAAA-MM-JJ. */
const Gestion = (() => {
  const ETAPES = [
    ["reperee", "Repérée"], ["contactee", "Contactée"], ["vue", "Vue"], ["achetee", "Achetée"],
    ["transport", "En transport"], ["papiers", "En papiers"], ["travaux", "En travaux"],
    ["en-vente", "En vente"], ["vendue", "Vendue"], ["abandonnee", "Abandonnée"],
  ];
  const CATEGORIES = ["achat", "transport", "taxes d'import", "papiers", "travaux", "annonce", "autre"];
  const ASSOCIES = ["fye", "Jerem"];
  const STOCK_LONG = 90;        // jours en stock au-delà desquels on alerte (hypothèse, à régler sur nos ventes)
  const RANG = Object.fromEntries(ETAPES.map(([k], i) => [k, i]));
  const ACHETEE = RANG["achetee"];

  const num = x => (typeof x === "number" && isFinite(x) ? x : 0);
  const jour = d => (/^\d{4}-\d{2}-\d{2}$/.test(d || "") ? Date.parse(d + "T00:00:00Z") : NaN);
  function jours(debut, fin) {
    const a = jour(debut), b = jour(fin);
    return isNaN(a) || isNaN(b) ? null : Math.round((b - a) / 86400000);
  }
  const somme = L => L.reduce((s, x) => s + x, 0);
  const possedee = v => RANG[v.etape] >= ACHETEE && v.etape !== "abandonnee" && v.etape !== "vendue";
  const vendue = v => v.etape === "vendue" && !!v.vente && num(v.vente.prix) > 0;

  function depenses(v, categorie) {
    return somme((v.depenses || []).filter(d => !categorie || d.categorie === categorie).map(d => num(d.montant)));
  }
  /* Coût réel = toutes les dépenses saisies. Les travaux y sont, mais restent lisibles à part. */
  const coutReel = v => depenses(v);
  const coutHorsTravaux = v => depenses(v) - depenses(v, "travaux");
  const dateAchat = v => {
    const L = (v.depenses || []).filter(d => d.categorie === "achat" && !isNaN(jour(d.date))).map(d => d.date).sort();
    return L[0] || null;
  };
  function joursEnStock(v, aujourdhui) {
    const debut = dateAchat(v);
    if (!debut) return null;
    return jours(debut, vendue(v) && v.vente.date ? v.vente.date : aujourdhui);
  }
  /* Bilan d'une voiture : estimé contre réel. `marge` n'existe qu'une fois vendue. */
  function bilanVoiture(v, aujourdhui) {
    const e = v.estime || {};
    const reel = coutReel(v), hors = coutHorsTravaux(v), travaux = depenses(v, "travaux");
    const out = {
      cout_estime: num(e.cout) || null, cout_reel: reel, cout_hors_travaux: hors, travaux_reels: travaux,
      travaux_reserve: num(e.travaux) || null,
      ecart_cout: num(e.cout) && RANG[v.etape] >= ACHETEE ? hors - num(e.cout) : null,
      depassement_travaux: num(e.travaux) && travaux > num(e.travaux) ? travaux - num(e.travaux) : 0,
      revente_estimee: num(e.revente) || null, jours_stock: joursEnStock(v, aujourdhui),
      marge: null, marge_avant_travaux: null, marge_estimee: num(e.revente) && num(e.cout) ? num(e.revente) - num(e.cout) : null, ecart_revente: null,
    };
    if (vendue(v)) {
      out.marge = num(v.vente.prix) - reel;
      out.marge_avant_travaux = num(v.vente.prix) - hors;
      out.ecart_revente = num(e.revente) ? num(v.vente.prix) - num(e.revente) : null;
    }
    return out;
  }
  /* Argent sorti pour des voitures qu'on possède encore. */
  const tresorerieImmobilisee = L => somme(L.filter(possedee).map(coutReel));
  const margeRealisee = L => somme(L.filter(vendue).map(v => num(v.vente.prix) - coutReel(v)));

  /* Bilan des voitures vendues regroupées par `cle` ("modele", "pays", "source"). */
  function bilanPar(L, cle) {
    const G = {};
    for (const v of L.filter(vendue)) {
      const k = v[cle] || "non renseigné";
      const g = (G[k] = G[k] || { cle: k, voitures: 0, ventes: 0, couts: 0, marge: 0, jours: [] });
      g.voitures++; g.ventes += num(v.vente.prix); g.couts += coutReel(v); g.marge += num(v.vente.prix) - coutReel(v);
      const j = joursEnStock(v); if (j !== null) g.jours.push(j);
    }
    return Object.values(G).map(g => ({ cle: g.cle, voitures: g.voitures, ventes: g.ventes, couts: g.couts, marge: g.marge,
      marge_pct: g.couts ? Math.round(g.marge / g.couts * 100) : null,
      jours_moyens: g.jours.length ? Math.round(somme(g.jours) / g.jours.length) : null })).sort((a, b) => b.marge - a.marge);
  }

  /* Comptes entre associés. `parts` : {fye: 0.5, Jerem: 0.5}.
     Voitures vendues : chacun a droit à ce qu'il a avancé plus sa part du bénéfice (ou de la perte).
     solde = encaissé − dû : positif, il détient de l'argent qui revient à l'autre.
     Voitures en cours : seulement ce que chacun a avancé (rien n'est dû avant la vente). */
  function comptesAssocies(L, parts) {
    const noms = Object.keys(parts);
    const C = Object.fromEntries(noms.map(n => [n, { avance_en_cours: 0, avance_vendues: 0, encaisse: 0, part_benefice: 0, solde: 0 }]));
    let hors = 0;
    for (const v of L) {
      if (v.etape === "abandonnee" && !(v.depenses || []).length) continue;
      const fini = vendue(v);
      for (const d of v.depenses || []) {
        if (!C[d.payeur]) { hors += num(d.montant); continue; }
        C[d.payeur][fini ? "avance_vendues" : "avance_en_cours"] += num(d.montant);
      }
      if (fini) {
        const benef = num(v.vente.prix) - coutReel(v);
        for (const n of noms) C[n].part_benefice += benef * parts[n];
        if (C[v.vente.encaisse_par]) C[v.vente.encaisse_par].encaisse += num(v.vente.prix); else hors += num(v.vente.prix);
      }
    }
    for (const n of noms) C[n].solde = Math.round((C[n].encaisse - C[n].avance_vendues - C[n].part_benefice) * 100) / 100;
    let reglement = null;
    if (noms.length === 2 && !hors) {
      const [a, b] = noms;
      if (C[a].solde > 0.005) reglement = { de: a, a: b, montant: C[a].solde };
      else if (C[b].solde > 0.005) reglement = { de: b, a: a, montant: C[b].solde };
    }
    return { associes: C, reglement, non_attribue: hors };
  }

  /* Ce qui demande une action, du plus urgent au moins urgent. */
  function aFaire(L, aujourdhui) {
    const out = [];
    for (const v of L) {
      if (v.etape === "vendue" || v.etape === "abandonnee") continue;
      const retard = v.echeance ? jours(v.echeance, aujourdhui) : null;
      if (v.action) out.push({ id: v.id, type: retard !== null && retard > 0 ? "retard" : "action", texte: v.action, echeance: v.echeance || null, retard: retard, responsable: v.responsable || null });
      else out.push({ id: v.id, type: "sans-action", texte: "Aucune prochaine action notée", echeance: null, retard: null, responsable: v.responsable || null });
      const b = bilanVoiture(v, aujourdhui);
      if (possedee(v) && b.jours_stock !== null && b.jours_stock > STOCK_LONG) out.push({ id: v.id, type: "stock", texte: `${b.jours_stock} jours en stock : revoir le prix ou le canal de vente`, echeance: null, retard: null, responsable: v.responsable || null });
      if (b.depassement_travaux > 0) out.push({ id: v.id, type: "travaux", texte: `Travaux au-dessus de la réserve de ${Math.round(b.depassement_travaux)} €`, echeance: null, retard: null, responsable: v.responsable || null });
    }
    const poids = { retard: 0, travaux: 1, stock: 2, action: 3, "sans-action": 4 };
    return out.sort((x, y) => poids[x.type] - poids[y.type] || Math.max(y.retard || 0, 0) - Math.max(x.retard || 0, 0) || String(x.echeance || "9").localeCompare(String(y.echeance || "9")));
  }

  /* Nettoie une voiture venue d'un fichier importé : types forcés, textes bornés, champs inconnus jetés. */
  const txt = (x, n) => (typeof x === "string" ? x : x == null ? "" : String(x)).slice(0, n || 200);
  const date = x => (isNaN(jour(x)) ? "" : x);
  const horodatage = x => (typeof x === "string" && !isNaN(Date.parse(x)) ? x : "");
  function nettoyer(v) {
    if (!v || typeof v !== "object" || !txt(v.id, 60)) return null;
    const e = v.estime && typeof v.estime === "object" ? v.estime : {};
    const url = txt(v.url, 500);
    return {
      id: txt(v.id, 60), titre: txt(v.titre, 120) || "Voiture sans titre", modele: txt(v.modele, 60), pays: txt(v.pays, 20), source: txt(v.source, 60),
      url: /^https?:\/\//.test(url) ? url : "", etape: RANG[v.etape] === undefined ? "reperee" : v.etape,
      responsable: txt(v.responsable, 30), action: txt(v.action, 200), echeance: date(v.echeance),
      estime: { achat: num(e.achat), cout: num(e.cout), revente: num(e.revente), travaux: num(e.travaux) },
      depenses: (Array.isArray(v.depenses) ? v.depenses : []).filter(d => d && typeof d === "object").slice(0, 500).map(d => ({
        id: txt(d.id, 60), date: date(d.date), categorie: CATEGORIES.includes(d.categorie) ? d.categorie : "autre",
        montant: Math.max(num(d.montant), 0), payeur: txt(d.payeur, 30), note: txt(d.note, 200) })),
      vente: v.vente && typeof v.vente === "object" && num(v.vente.prix) > 0 ? { date: date(v.vente.date), prix: num(v.vente.prix), encaisse_par: txt(v.vente.encaisse_par, 30) } : null,
      journal: (Array.isArray(v.journal) ? v.journal : []).filter(j => j && typeof j === "object").slice(0, 500).map(j => ({ date: date(j.date), auteur: txt(j.auteur, 30), texte: txt(j.texte, 1000) })),
      cree: date(v.cree), depuis: date(v.depuis), maj: horodatage(v.maj),
    };
  }
  /* Fusionne les voitures d'un fichier reçu dans les nôtres : par id, la plus récemment modifiée gagne.
     Renvoie {voitures, ajoutees, remplacees, gardees, rejetees}. */
  function fusionner(locales, recues) {
    const M = new Map(locales.map(v => [v.id, v]));
    const bilan = { ajoutees: 0, remplacees: 0, gardees: 0, rejetees: 0 };
    for (const brut of Array.isArray(recues) ? recues : []) {
      const v = nettoyer(brut);
      if (!v) { bilan.rejetees++; continue; }
      const l = M.get(v.id);
      if (!l) { M.set(v.id, v); bilan.ajoutees++; }
      else if ((v.maj || "") > (l.maj || "")) { M.set(v.id, v); bilan.remplacees++; }
      else bilan.gardees++;
    }
    return Object.assign({ voitures: [...M.values()] }, bilan);
  }

  return { ETAPES, CATEGORIES, ASSOCIES, STOCK_LONG, jours, coutReel, coutHorsTravaux, dateAchat, joursEnStock, bilanVoiture,
    tresorerieImmobilisee, margeRealisee, bilanPar, comptesAssocies, aFaire, nettoyer, fusionner, possedee, vendue };
})();
if (typeof module !== "undefined") module.exports = Gestion;
