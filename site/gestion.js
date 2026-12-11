/* Tableau de bord de gestion : calculs purs (sans page), testés par tests/gestion_test.js.
   Une voiture suivie : {id, titre, modele, pays, source, url, etape, responsable, action, echeance,
   estime:{achat, cout, revente, travaux}, depenses:[{id, date, categorie, montant, payeur, note}],
   vente:{date, prix, encaisse_par}|null, journal:[{date, auteur, texte}], cree, depuis, maj,
   annee (0 si inconnue), papiers:{id de démarche: date où elle a été faite}}.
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
  const possedee = v => RANG[v.etape] >= ACHETEE && v.etape !== "abandonnee" && v.etape !== "vendue" && !(v.vente && num(v.vente.prix) > 0);
  const vendue = v => !!v.vente && num(v.vente.prix) > 0;   // une vente saisie fait foi, quelle que soit l'étape
  /* Opération terminée : vendue, ou abandonnée après avoir coûté de l'argent (recette nulle, la perte se partage). */
  const soldee = v => vendue(v) || (v.etape === "abandonnee" && (v.depenses || []).length > 0);
  const recette = v => (vendue(v) ? num(v.vente.prix) : 0);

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
  const margeRealisee = L => somme(L.filter(soldee).map(v => recette(v) - coutReel(v)));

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
     Voitures vendues, ou abandonnées après des dépenses (recette nulle) : chacun a droit à ce qu'il a avancé plus sa part du bénéfice (ou de la perte).
     solde = encaissé − dû : positif, il détient de l'argent qui revient à l'autre.
     Voitures en cours : seulement ce que chacun a avancé (rien n'est dû avant la vente).
     `reglements` : [{de, a, montant}] déjà versés entre associés, retirés du solde. */
  function comptesAssocies(L, parts, reglements) {
    const noms = Object.keys(parts);
    const C = Object.fromEntries(noms.map(n => [n, { avance_en_cours: 0, avance_vendues: 0, encaisse: 0, part_benefice: 0, solde: 0 }]));
    let hors = 0;
    for (const v of L) {
      const fini = soldee(v);
      for (const d of v.depenses || []) {
        if (!C[d.payeur]) { hors += num(d.montant); continue; }
        C[d.payeur][fini ? "avance_vendues" : "avance_en_cours"] += num(d.montant);
      }
      if (fini) {
        const benef = recette(v) - coutReel(v);
        for (const n of noms) C[n].part_benefice += benef * parts[n];
        if (vendue(v)) { if (C[v.vente.encaisse_par]) C[v.vente.encaisse_par].encaisse += recette(v); else hors += recette(v); }
      }
    }
    for (const n of noms) C[n].regle = 0;
    for (const r of reglements || []) { if (C[r.de] && C[r.a]) { C[r.de].regle += num(r.montant); C[r.a].regle -= num(r.montant); } }
    for (const n of noms) C[n].solde = Math.round((C[n].encaisse - C[n].avance_vendues - C[n].part_benefice - C[n].regle) * 100) / 100;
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
  const horodatage = x => (typeof x === "string" && !isNaN(Date.parse(x)) ? new Date(x).toISOString() : "");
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
      retires: (Array.isArray(v.retires) ? v.retires : []).slice(0, 500).map(x => txt(x, 60)).filter(Boolean),
      cree: date(v.cree), depuis: date(v.depuis), maj: horodatage(v.maj),
      annee: num(v.annee) >= 1900 && num(v.annee) <= 2100 ? Math.round(num(v.annee)) : 0,
      papiers: Object.fromEntries(Object.entries(v.papiers && typeof v.papiers === "object" ? v.papiers : {}).slice(0, 200)
        .map(([k, d]) => [txt(k, 40), date(d) || "2000-01-01"]).filter(([k]) => /^[a-z0-9-]+$/.test(k))),
    };
  }
  /* Réunit deux versions de la même voiture : les champs simples viennent de la plus récente, les dépenses et
     le journal sont réunis (rien de ce que l'un a saisi ne se perd), sauf les dépenses retirées par l'un des deux. */
  function reunir(a, b) {
    const [neuve, vieille] = (b.maj || "") > (a.maj || "") ? [b, a] : [a, b];
    const retires = [...new Set([...(a.retires || []), ...(b.retires || [])])];
    const D = new Map();
    for (const d of [...vieille.depenses, ...neuve.depenses]) if (!retires.includes(d.id)) D.set(d.id || JSON.stringify(d), d);
    const J = new Map();
    for (const j of [...vieille.journal, ...neuve.journal]) J.set(j.date + "|" + j.auteur + "|" + j.texte, j);
    // Cases des papiers : réunies (une démarche cochée par l'un reste cochée), date la plus ancienne gardée.
    const papiers = Object.assign({}, vieille.papiers || {});
    for (const [k, d] of Object.entries(neuve.papiers || {})) if (!papiers[k] || d < papiers[k]) papiers[k] = d;
    return Object.assign({}, neuve, { papiers, depenses: [...D.values()], retires, journal: [...J.values()].sort((x, y) => x.date.localeCompare(y.date)) });
  }
  /* Fusionne un fichier reçu dans nos données, sans rien perdre de ce que chacun a saisi.
     `local` et `recu` : {voitures, supprimees:{id: horodatage}, reglements:[{id, date, de, a, montant}]}.
     Une voiture supprimée par l'un reste supprimée, sauf si l'autre l'a modifiée après la suppression.
     Renvoie {voitures, supprimees, reglements, ajoutees, mises_a_jour, inchangees, rejetees}. */
  function fusionner(local, recu) {
    recu = recu && typeof recu === "object" ? recu : {};
    const sup = Object.assign({}, local.supprimees || {});
    for (const [id, quand] of Object.entries(recu.supprimees && typeof recu.supprimees === "object" ? recu.supprimees : {})) {
      const h = horodatage(quand); if (h && h > (sup[id] || "")) sup[txt(id, 60)] = h;
    }
    const M = new Map((local.voitures || []).map(v => [v.id, v]));
    const bilan = { ajoutees: 0, mises_a_jour: 0, inchangees: 0, rejetees: 0 };
    for (const brut of Array.isArray(recu.voitures) ? recu.voitures : []) {
      const v = nettoyer(brut);
      if (!v) { bilan.rejetees++; continue; }
      const l = M.get(v.id);
      if (!l) { M.set(v.id, v); bilan.ajoutees++; continue; }
      const r = reunir(l, v);
      if (JSON.stringify(r) === JSON.stringify(l)) bilan.inchangees++; else { M.set(v.id, r); bilan.mises_a_jour++; }
    }
    const voitures = [...M.values()].filter(v => !(sup[v.id] && sup[v.id] >= (v.maj || "")));
    const R = new Map();
    for (const r of [...(local.reglements || []), ...(Array.isArray(recu.reglements) ? recu.reglements : [])]) {
      if (r && typeof r === "object" && txt(r.id, 60) && num(r.montant) > 0) R.set(txt(r.id, 60), { id: txt(r.id, 60), date: date(r.date), de: txt(r.de, 30), a: txt(r.a, 30), montant: num(r.montant) });
    }
    return Object.assign({ voitures, supprimees: sup, reglements: [...R.values()] }, bilan);
  }

  // Accueil : nombre de voitures par étape, dans l'ordre des étapes (étapes vides comprises).
  function parEtape(L) {
    const n = Object.fromEntries(ETAPES.map(([k]) => [k, 0]));
    for (const v of L || []) if (v && v.etape in n) n[v.etape]++;
    return ETAPES.map(([k, nom]) => ({ etape: k, nom, n: n[k] }));
  }


  /* Accueil, courbe de trésorerie : argent sorti (dépenses) et encaissé (ventes) mois par mois sur les `n` derniers
     mois jusqu'au mois de `fin` (AAAA-MM-JJ), et le solde cumulé depuis le début (tout l'historique compte).
     Renvoie [{mois:"AAAA-MM", sorti, encaisse, solde}] du plus ancien au plus récent. */
  function fluxMensuels(L, fin, n) {
    const f = /^\d{4}-\d{2}/.test(fin || "") ? fin.slice(0, 7) : "";
    if (!f || !(n > 0)) return [];
    const [a, m] = f.split("-").map(Number), mois = [];
    for (let i = n - 1; i >= 0; i--) { const t = a * 12 + (m - 1) - i; mois.push(`${Math.floor(t / 12)}-${String(t % 12 + 1).padStart(2, "0")}`); }
    const S = Object.fromEntries(mois.map(k => [k, { sorti: 0, encaisse: 0 }]));
    let avant = 0;
    const compter = (date, champ, x) => {
      const k = (/^\d{4}-\d{2}-\d{2}$/.test(date || "") ? date : "").slice(0, 7);
      if (!k || k > f) return;
      if (S[k]) S[k][champ] += x; else avant += champ === "encaisse" ? x : -x;
    };
    for (const v of L || []) {
      for (const d of v.depenses || []) compter(d.date, "sorti", num(d.montant));
      if (vendue(v)) compter(v.vente.date, "encaisse", recette(v));
    }
    let solde = avant;
    return mois.map(k => { solde += S[k].encaisse - S[k].sorti; return { mois: k, sorti: S[k].sorti, encaisse: S[k].encaisse, solde }; });
  }

  /* Accueil, activité récente : dernières dépenses et ventes, de la plus récente à la plus ancienne. */
  function activite(L, n) {
    const out = [];
    for (const v of L || []) {
      for (const d of v.depenses || []) if (jour(d.date) === jour(d.date)) out.push({ id: v.id, titre: v.titre, date: d.date, type: "depense", categorie: d.categorie, montant: -num(d.montant), qui: d.payeur || "" });
      if (vendue(v) && jour(v.vente.date) === jour(v.vente.date)) out.push({ id: v.id, titre: v.titre, date: v.vente.date, type: "vente", categorie: "vente", montant: recette(v), qui: v.vente.encaisse_par || "" });
    }
    return out.sort((x, y) => y.date.localeCompare(x.date) || y.montant - x.montant).slice(0, n);
  }

  /* Nos voitures, barre de recherche : garde les voitures qui répondent à tous les critères de `f`.
     f.q : mots cherchés dans le titre, le modèle, l'action, le responsable et le journal (sans accents ni casse) ;
     f.qui : "" (tous), "fye", "Jerem" ou "personne" ; f.retard : seulement les actions en retard ;
     f.actives : cache les vendues et les abandonnées. */
  const plat = s => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const terminee = v => v.etape === "vendue" || v.etape === "abandonnee";
  function enRetard(v, aujourdhui) { const r = v.echeance ? jours(v.echeance, aujourdhui) : null; return !!v.action && r !== null && r > 0 && !terminee(v); }
  function filtrer(L, f, aujourdhui) {
    f = f || {};
    const mots = plat(f.q).split(/\s+/).filter(Boolean);
    return (L || []).filter(v => {
      if (f.actives && terminee(v)) return false;
      if (f.qui === "personne" ? v.responsable : f.qui && v.responsable !== f.qui) return false;
      if (f.retard && !enRetard(v, aujourdhui)) return false;
      if (!mots.length) return true;
      const texte = plat([v.titre, v.modele, v.action, v.responsable, v.pays, ...(v.journal || []).map(j => j.texte)].join(" "));
      return mots.every(m => texte.includes(m));
    });
  }
  /* Ordre des voitures dans chaque étape. mode : "urgence" (retards, puis échéance la plus proche, sans échéance en dernier),
     "benefice" (réalisé, sinon estimé, du plus grand au plus petit), "stock" (le plus longtemps en stock d'abord), "recent" (dernière modification). */
  function trier(L, mode, aujourdhui) {
    const cle = {
      urgence: v => [enRetard(v, aujourdhui) ? 0 : 1, v.action && v.echeance ? jour(v.echeance) : Infinity],
      benefice: v => { const b = bilanVoiture(v, aujourdhui); const m = b.marge !== null ? b.marge : b.marge_estimee; return [m === null ? Infinity : -m]; },
      stock: v => { const j = joursEnStock(v, aujourdhui); return [j === null ? Infinity : -j]; },
      recent: v => [-(Date.parse(v.maj || "") || 0)],
    }[mode] || (() => [0]);
    return (L || []).map((v, i) => [cle(v), i, v]).sort((a, b) => { for (let k = 0; k < a[0].length; k++) if (a[0][k] !== b[0][k]) return a[0][k] < b[0][k] ? -1 : 1; return a[1] - b[1]; }).map(x => x[2]);
  }
  /* Étape suivante pour le bouton « Passer à … » de la fiche ; null en vente (il faut saisir la vente) et après. */
  function etapeSuivante(e) { const i = RANG[e]; return i === undefined || i >= RANG["en-vente"] ? null : ETAPES[i + 1][0]; }

  /* Mouvement des n derniers jours (30 par défaut), pour la ligne sous chaque chiffre clé :
     voitures ajoutées au suivi, argent dépensé (toutes voitures), bénéfice des voitures vendues dans la période. */
  function mouvement(L, aujourdhui, n) {
    n = n || 30;
    const dans = d => { const j = jours(d, aujourdhui); return j !== null && j >= 0 && j < n; };
    const vendues = (L || []).filter(v => vendue(v) && dans(v.vente.date));
    return {
      jours: n,
      suivies: (L || []).filter(v => dans(v.cree)).length,
      depense: somme((L || []).flatMap(v => v.depenses.filter(d => dans(d.date)).map(d => num(d.montant)))),
      ventes: vendues.length,
      benefice: somme(vendues.map(v => recette(v) - coutReel(v))),
    };
  }

  /* Échelle d'un axe en euros : bornes rondes qui encadrent [min, max] et graduations régulières (6 au plus).
     Sert au graphique des prix par modèle : sa ligne de base n'est pas 0 (des points, pas des longueurs). */
  function echelle(min, max, nMax) {
    nMax = nMax || 6;
    if (!(isFinite(min) && isFinite(max))) return { de: 0, a: 1000, pas: 1000, graduations: [0, 1000] };
    if (max < min) [min, max] = [max, min];
    const etendue = Math.max(max - min, 1);
    const pas = [100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 25000, 50000, 100000].find(p => Math.ceil(max / p) - Math.floor(min / p) <= nMax - 1) || Math.pow(10, Math.ceil(Math.log10(etendue)));
    let de = Math.floor(min / pas) * pas, a = Math.ceil(max / pas) * pas;
    if (a === de) a = de + pas;
    if (de < 0 && min >= 0) de = 0;
    const graduations = [];
    for (let x = de; x <= a + 1e-9; x += pas) graduations.push(x);
    return { de, a, pas, graduations };
  }


  /* Papiers et démarches d'une voiture (issue #59). P = data/papiers.json (injecté dans la page).
     Origine des règles : FR, UE ou GB d'après v.pays ; un pays inconnu montre tout. Collection (30 ans et plus)
     d'après v.annee ; année inconnue : les deux cas restent affichés et marqués. statut : "particulier" ou "societe".
     Une démarche « conseil » (pas une obligation) n'est jamais marquée oubliée.
     Renvoie {origine, collection, groupes:[{etape, nom, items:[démarche + {fait, en_retard, courante}]}], maintenant, faites, total}. */
  function origine(pays, P) {
    const p = String(pays || "").toUpperCase();
    return p === "FR" ? "FR" : p === "GB" || p === "UK" ? "GB" : ((P && P.pays_ue) || []).includes(p) ? "UE" : null;
  }
  function papiers(v, P, statut, aujourdhui) {
    const vide = { origine: null, collection: null, groupes: [], maintenant: [], faites: 0, total: 0 };
    if (!v || !P || !Array.isArray(P.demarches)) return vide;
    const o = origine(v.pays, P), an = num(v.annee), annee = parseInt(String(aujourdhui || "").slice(0, 4), 10);
    const collection = an > 1900 && annee ? annee - an >= 30 : null;
    const faits = v.papiers && typeof v.papiers === "object" ? v.papiers : {};
    const cur = v.etape === "abandonnee" ? null : Math.max(RANG[v.etape] === undefined ? RANG["vue"] : RANG[v.etape], RANG["vue"]);
    const items = P.demarches.filter(d => (!o || d.origines.includes(o)) && (!d.statut || d.statut === statut)
      && (d.collection === null || collection === null || d.collection === collection))
      .map(d => { const r = RANG[d.etape], fait = !!faits[d.id];
        return Object.assign({}, d, { fait, fait_le: fait ? faits[d.id] : "", courante: cur !== null && r === cur, en_retard: cur !== null && !fait && !d.conseil && r < cur, selon_age: d.collection !== null && collection === null }); });
    const groupes = Object.keys(P.etapes || {}).map(e => ({ etape: e, nom: P.etapes[e], items: items.filter(d => d.etape === e) })).filter(g => g.items.length);
    return { origine: o, collection, groupes, maintenant: items.filter(d => !d.fait && (d.courante || d.en_retard)), faites: items.filter(d => d.fait).length, total: items.length };
  }

  // Textes (règles Apple, issue #128) : accord au vrai nombre au lieu de « voiture(s) », chiffres au même format partout.
  function pluriel(n, un, plusieurs) { return `${nombre(n)} ${Math.abs(n) >= 2 ? (plusieurs || un + "s") : un}`; }
  // Espace insécable ordinaire : l'espace fine de toLocaleString n'existe pas dans Archivo, d'où « 22720 € » collé.
  const nombre = x => Math.round(num(x)).toLocaleString("fr-FR").replace(/[\u202f\u00a0]/g, "\u00a0").replace("-", "\u2212");

  return { ETAPES, echelle, pluriel, nombre, mouvement, CATEGORIES, parEtape, filtrer, trier, enRetard, etapeSuivante, fluxMensuels, activite, ASSOCIES, STOCK_LONG, jours, coutReel, coutHorsTravaux, dateAchat, joursEnStock, bilanVoiture,
    tresorerieImmobilisee, margeRealisee, bilanPar, comptesAssocies, aFaire, nettoyer, reunir, fusionner, possedee, vendue, soldee, origine, papiers };
})();
if (typeof module !== "undefined") module.exports = Gestion;
