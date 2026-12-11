/* Tableau de bord de gestion : affichage. Les calculs sont dans gestion.js (objet Gestion).
   Les données restent dans ce navigateur (localStorage) ; rien n'est envoyé nulle part. */
(() => {
  const CLE = "vroum-gestion-v1";
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const eur = x => Math.round(Math.abs(x)).toLocaleString("fr-FR") + " €";
  const sig = x => (x < 0 ? "−" : "+") + eur(x);
  const cls = x => (x < 0 ? "neg" : "pos");
  const aujourdhui = () => new Date().toISOString().slice(0, 10);
  const dateFr = d => (d ? d.split("-").reverse().join("/") : "");
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  const NOM = Object.fromEntries(Gestion.ETAPES);
  const PAYS = { FR: "France", GB: "Royaume-Uni", ES: "Espagne", PT: "Portugal" };

  let etat = { moi: "", parts: { fye: 0.5, Jerem: 0.5 }, voitures: [], supprimees: {}, reglements: [], exporte: "", modifie: "" };
  var ouverte = null, message = "", erreur = false, stockage = true;
  try {
    const texte = localStorage.getItem(CLE);
    try {
      const brut = JSON.parse(texte || "null");
      if (brut && Array.isArray(brut.voitures)) {
        Object.assign(etat, Gestion.fusionner({ voitures: [] }, brut));
        ["ajoutees", "mises_a_jour", "inchangees", "rejetees"].forEach(k => delete etat[k]);
        etat.moi = Gestion.ASSOCIES.includes(brut.moi) ? brut.moi : "";
        etat.exporte = typeof brut.exporte === "string" ? brut.exporte : ""; etat.modifie = typeof brut.modifie === "string" ? brut.modifie : "";
      }
    } catch (e) {   // données illisibles : on les met de côté au lieu de les écraser à la première saisie
      localStorage.setItem(CLE + "-illisible", texte); erreur = true;
      message = "Les données enregistrées dans ce navigateur sont illisibles. Elles ont été mises de côté ; importe ton dernier export pour repartir.";
    }
  } catch (e) { stockage = false; }
  function sauver(v) {
    if (v) v.maj = new Date().toISOString();
    etat.modifie = new Date().toISOString();
    try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch (e) { stockage = false; }
  }
  const trouver = id => etat.voitures.find(v => v.id === id);
  const options = (L, choisi, vide) => (vide ? `<option value="">${esc(vide)}</option>` : "") + L.map(x => { const [k, n] = Array.isArray(x) ? x : [x, x]; return `<option value="${esc(k)}"${k === choisi ? " selected" : ""}>${esc(n)}</option>`; }).join("");

  function carteVoiture(v) {
    const b = Gestion.bilanVoiture(v, aujourdhui());
    const retard = v.echeance && Gestion.jours(v.echeance, aujourdhui()) > 0;
    const argent = Gestion.vendue(v) ? `<span class="${cls(b.marge)}">${sig(b.marge)}</span>` : b.cout_reel ? `${eur(b.cout_reel)} sortis` : v.estime.achat ? `annonce à ${eur(v.estime.achat)}` : "";
    return `<button class="voiture" data-act="ouvrir" data-id="${esc(v.id)}"><b>${esc(v.titre)}</b>
      <span class="l">${esc(v.responsable || "sans responsable")}${b.jours_stock !== null ? ` · ${b.jours_stock} j en stock` : ""}${argent ? " · " + argent : ""}</span>
      <span class="l ${retard ? "neg" : ""}">${v.action ? esc(v.action) + (v.echeance ? ` (${retard ? "en retard, " : ""}${dateFr(v.echeance)})` : "") : "Aucune prochaine action"}</span></button>`;
  }

  // --- Accueil : meilleure offre, acheteur le plus compatible, deux graphiques (données : vroum_lib.accueil)
  function rendreVedettes() {
    const A = typeof ACCUEIL === "object" && ACCUEIL || {}, P = A.profil || {}, m = A.meilleure, a = A.acheteur;
    const profil = P.marge_min_eur != null ? `bénéfice ≥ ${eur(P.marge_min_eur)}, travaux ≤ ${eur(P.reserve_travaux_max_eur)}, risque ≤ ${P.risque_max}/100` : "";
    if (!m) $("#meilleure").innerHTML = `<span class="eti">Meilleure offre</span><p class="vide">Aucune annonce chiffrée au dernier relevé.</p>`;
    else {
      const o = m.offre;
      $("#meilleure").innerHTML = `<span class="eti">${m.passe ? "Meilleure offre" : "Offre la plus proche du profil"}</span>
        ${o.photo ? `<img src="${esc(o.photo)}" alt="" width="640" height="400" decoding="async">` : ""}
        <span class="gros ${cls(o.marge)}">${sig(o.marge)}</span>
        <span class="titre">${o.url ? `<a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(o.titre)}</a>` : esc(o.titre)}</span>
        <p class="chiffres"><span>Prix <b>${eur(o.prix_eur)}</b></span><span>Rendue en France <b>${eur(o.cout)}</b></span><span>Revente <b>${eur(o.revente)}</b></span><span>Travaux à prévoir <b>${eur(o.travaux || 0)}</b></span><span>Risque <b>${o.risque ?? "?"}/100</b></span></p>
        <p class="note">Bénéfice avant travaux. ${m.passe ? `${m.n_passent} annonce(s) passent le profil (${esc(profil)}).` : `Aucune annonce ne passe le profil (${esc(profil)}).`}</p>
        ${m.ecarts.length ? `<p class="manque">Manque : ${esc(m.ecarts.join(" ; "))}</p>` : ""}
        <p><button class="btn sec" data-act="suivre-vedette" data-id="${esc(o.id)}">Suivre cette voiture</button></p>`;
    }
    if (!a) $("#acheteur").innerHTML = `<span class="eti">Acheteur le plus compatible</span><p class="vide">Aucune demande d'acheteur de l'année ne correspond aux annonces trouvées.</p>`;
    else {
      const d = a.demande, v = a.voiture;
      const verdict = v.ecart == null ? "Budget non dit : à demander" : v.dans_budget ? `Dans son budget, ${eur(v.ecart)} de marge${v.tient_avec_travaux ? ", travaux compris" : ", mais pas avec les travaux"}` : `Hors budget de ${eur(v.ecart)}`;
      $("#acheteur").innerHTML = `<span class="eti">Acheteur le plus compatible</span>
        <span class="gros">${esc(d.cherche || d.titre)}</span>
        <span class="titre">pour ${v.url ? `<a href="${esc(v.url)}" target="_blank" rel="noopener">${esc(v.titre)}</a>` : esc(v.titre)}</span>
        <p class="chiffres"><span>${/^budget/i.test(a.budget) ? esc(a.budget) : `Budget <b>${esc(a.budget)}</b>`}</span><span>Voiture ${v.sur_place ? "sur place" : "rendue en France"} <b>${eur(v.cout)}</b></span><span>Demande du <b>${dateFr(d.date)}</b></span><span>${esc(PAYS[d.pays] || d.pays || "")}</span></p>
        <p class="${v.ecart == null ? "manque" : "note"}">${esc(verdict)}.</p>
        ${d.url ? `<p class="note"><a href="${esc(d.url)}" target="_blank" rel="noopener">Voir la demande</a> (${esc(d.source)}) · ${a.nb_demandes} demande(s) de l'année au total</p>` : ""}`;
    }
    const M = A.modeles || [];
    if (!M.length) { $("#modeles").innerHTML = `<p class="vide">Pas encore d'annonce chiffrée.</p>`; return; }
    const max = Math.max(...M.map(r => Math.max(r.achat, r.cout, r.revente))), pc = x => (100 * x / max).toFixed(1) + "%";
    $("#modeles").innerHTML = `<p class="legende"><span><i class="pa" style="background:var(--mut)"></i>prix d'achat</span><span><i style="background:var(--warn)"></i>rendue en France</span><span><i style="background:var(--ok)"></i>revente estimée</span><span>médianes, de 0 à ${eur(max)}</span></p>
      ${[M.slice(0, 8), M.slice(8)].map((G, i) => !G.length ? "" : (i ? `<details><summary class="note">${G.length} autre(s) modèle(s)</summary>` : "") + `<ul class="modeles">${G.map(r => `<li><span><b>${esc(r.modele)}</b> <span class="l">· ${r.n} annonce(s) · <span class="${cls(r.ecart)}">${sig(r.ecart)}</span></span></span>
        <div class="piste" role="img" aria-label="${esc(`${r.modele} : achat ${eur(r.achat)}, rendue ${eur(r.cout)}, revente ${eur(r.revente)}`)}"><span style="left:${pc(Math.min(r.achat, r.revente))};width:calc(${pc(Math.max(r.cout, r.revente))} - ${pc(Math.min(r.achat, r.revente))})"></span><em class="pa" style="left:${pc(r.achat)}"></em><em class="pc" style="left:${pc(r.cout)}"></em><em class="pr" style="left:${pc(r.revente)}"></em></div></li>`).join("")}</ul>` + (i ? "</details>" : "")).join("")}`;
  }
  function rendreEtapes() {
    const E = Gestion.parEtape(etat.voitures), max = Math.max(1, ...E.map(e => e.n));
    $("#etapes").innerHTML = `<ul class="barres">${E.map(e => `<li class="${e.n ? "" : "zero"}"><span>${esc(e.nom)}</span><i style="width:${(100 * e.n / max).toFixed(1)}%"></i><b>${e.n}</b></li>`).join("")}</ul>`
      + (etat.voitures.length ? "" : `<p class="note">Aucune voiture suivie dans ce navigateur : suis la meilleure offre ci-dessus, ou importe le fichier de ton associé.</p>`);
  }

  function rendreFond() {
    rendreEtapes();
    const L = etat.voitures, jour = aujourdhui();
    const cours = L.filter(v => v.etape !== "vendue" && v.etape !== "abandonnee");
    const T = Gestion.aFaire(L, jour);
    const retards = T.filter(t => t.type === "retard").length;
    // Chaque tuile mène à la partie qui la détaille ; les retards ressortent en rouge.
    $("#tuiles").innerHTML = [[cours.length, "voitures en cours", `dont ${L.filter(Gestion.possedee).length} en stock (achetées, pas encore vendues)`, "h-suivi"],
      [eur(Gestion.tresorerieImmobilisee(L)), "argent immobilisé", "dépensé pour les voitures en stock", "h-comptes"],
      [sig(Gestion.margeRealisee(L)), "bénéfice réalisé", `${L.filter(Gestion.vendue).length} voiture(s) vendue(s), tous frais et travaux déduits`, "h-comptes"],
      [retards, "actions en retard", `${T.filter(t => t.type !== "sans-action").length} à faire en tout`, "h-afaire", retards > 0]]
      .map(([n, t, d, h, chaud]) => `<a class="tuile${chaud ? " chaud" : ""}" href="#${h}"><b>${n}</b><span>${esc(t)}</span><small>${esc(d)}</small></a>`).join("");
    $("#n-afaire").textContent = T.length ? String(T.length) : "";
    $("#n-suivi").textContent = cours.length ? `${cours.length} en cours` : "";
    $("#info").innerHTML = (stockage ? "" : `<p class="alerte">Ce navigateur refuse d'enregistrer : tes saisies seront perdues à la fermeture. Exporte-les avant de quitter.</p>`) + (message ? `<p class="${erreur ? "alerte" : "ok"}" role="status">${esc(message)}</p>` : "");
    const aSauver = etat.voitures.length && etat.modifie > (etat.exporte || "");
    $("#rappel").className = aSauver ? "rappel alerte" : "rappel";
    $("#rappel").textContent = !etat.voitures.length ? "" : aSauver ? (etat.exporte ? `Des saisies ne sont pas dans ton dernier export (${dateFr(etat.exporte.slice(0, 10))}). Exporte pour ne rien perdre si ce navigateur est vidé.` : "Tu n'as encore jamais exporté : ce navigateur détient la seule copie. Exporte pour ne rien perdre.") : `Tout est dans ton export du ${dateFr(etat.exporte.slice(0, 10))}.`;
    $("#moi").innerHTML = options(Gestion.ASSOCIES, etat.moi, "Qui es-tu ?");
    const LIB = { retard: "En retard", travaux: "Travaux", stock: "Stock long", action: "À faire", "sans-action": "À préciser" };
    $("#afaire").innerHTML = !L.length ? `<p class="vide">Rien à faire tant qu'aucune voiture n'est suivie. Ajoute la première avec le bouton ci-dessus.</p>`
      : !T.length ? `<p class="vide">Rien en attente.</p>`
      : `<ul class="taches">${T.map(t => { const v = trouver(t.id); return `<li><button data-act="ouvrir" data-id="${esc(t.id)}"><span class="pastille ${t.type}">${LIB[t.type]}</span><span><b>${esc(v.titre)}</b> : ${esc(t.texte)}${t.echeance ? ` · pour le ${dateFr(t.echeance)}` : ""}${t.retard > 0 ? ` · ${t.retard} j de retard` : ""}${t.responsable ? ` · ${esc(t.responsable)}` : ""}</span></button></li>`; }).join("")}</ul>`;
    $("#suivi").innerHTML = Gestion.ETAPES.map(([k, n]) => { const G = L.filter(v => v.etape === k); return `<section class="etape${G.length ? "" : " vide-etape"}"><h3>${esc(n)} <span>${G.length}</span></h3>${G.map(carteVoiture).join("")}</section>`; }).join("");
    rendreComptes();
  }

  function rendreComptes() {
    const L = etat.voitures.filter(v => v.depenses.length || Gestion.vendue(v)), jour = aujourdhui();
    if (!L.length && !etat.reglements.length) { $("#comptes").innerHTML = `<p class="vide">Les comptes se remplissent dès la première dépense saisie sur une voiture.</p>`; return; }
    const lignes = L.map(v => { const b = Gestion.bilanVoiture(v, jour); return `<tr><th scope="row"><button class="lien" data-act="ouvrir" data-id="${esc(v.id)}">${esc(v.titre)}</button><small>${esc(NOM[v.etape])}</small></th>
      <td>${b.cout_estime ? eur(b.cout_estime) : "–"}</td><td>${eur(b.cout_hors_travaux)}${b.ecart_cout !== null ? `<small class="${cls(-b.ecart_cout)}">${sig(b.ecart_cout)}</small>` : ""}</td>
      <td>${eur(b.travaux_reels)}${b.depassement_travaux ? `<small class="neg">réserve dépassée de ${eur(b.depassement_travaux)}</small>` : ""}</td>
      <td>${Gestion.vendue(v) ? eur(v.vente.prix) : "–"}</td><td>${b.marge !== null ? `<b class="${cls(b.marge)}">${sig(b.marge)}</b><small>avant travaux ${sig(b.marge_avant_travaux)}</small>` : "–"}</td><td>${b.jours_stock !== null ? b.jours_stock + " j" : "–"}</td></tr>`; }).join("");
    const groupe = (titre, cle, nom) => { const B = Gestion.bilanPar(etat.voitures, cle); return B.length ? `<h3>${titre}</h3><div class="defile"><table><thead><tr><th>${titre.replace("Bilan par ", "").replace(/^./, c => c.toUpperCase())}</th><th>Vendues</th><th>Bénéfice</th><th>Sur le coût</th><th>Jours en stock</th></tr></thead><tbody>${B.map(b => `<tr><th scope="row">${esc(nom ? nom[b.cle] || b.cle : b.cle)}</th><td>${b.voitures}</td><td class="${cls(b.marge)}">${sig(b.marge)}</td><td>${b.marge_pct === null ? "–" : b.marge_pct + " %"}</td><td>${b.jours_moyens === null ? "–" : b.jours_moyens + " j"}</td></tr>`).join("")}</tbody></table></div>` : ""; };
    const c = Gestion.comptesAssocies(etat.voitures, etat.parts, etat.reglements);
    const assoc = Object.entries(c.associes).map(([n, a]) => `<tr><th scope="row">${esc(n)}</th><td>${eur(a.avance_en_cours)}</td><td>${eur(a.avance_vendues)}</td><td>${eur(a.encaisse)}</td><td class="${cls(a.part_benefice)}">${sig(a.part_benefice)}</td></tr>`).join("");
    const regle = c.non_attribue ? `<p class="alerte">${eur(c.non_attribue)} de dépenses ou de ventes n'ont pas de nom (payé par, encaissé par). Complète-les pour calculer qui doit quoi.</p>`
      : c.reglement ? `<p class="regle"><b>${esc(c.reglement.de)} doit ${eur(c.reglement.montant)} à ${esc(c.reglement.a)}</b> pour solder les voitures vendues ou abandonnées. <button class="btn sec" data-act="regler" data-de="${esc(c.reglement.de)}" data-a="${esc(c.reglement.a)}" data-montant="${c.reglement.montant}">Noter que c'est versé</button></p>` : `<p class="regle">Rien à régler entre vous sur les voitures vendues.</p>`;
    const verses = etat.reglements.length ? `<ul class="depenses">${etat.reglements.map(r => `<li><span>${dateFr(r.date)} · ${esc(r.de)} a versé à ${esc(r.a)}</span><b>${eur(r.montant)}</b><button data-act="oter-reglement" data-reg="${esc(r.id)}" aria-label="Annuler ce versement de ${eur(r.montant)}">Annuler</button></li>`).join("")}</ul>` : "";
    $("#comptes").innerHTML = `<h3>Par voiture</h3><div class="defile"><table><thead><tr><th>Voiture</th><th>Coût estimé</th><th>Coût réel hors travaux</th><th>Travaux</th><th>Vendue</th><th>Bénéfice</th><th>En stock</th></tr></thead><tbody>${lignes}</tbody></table></div>
      ${groupe("Bilan par modèle", "modele")}${groupe("Bilan par pays d'achat", "pays", PAYS)}
      <h3>Entre associés</h3><div class="defile"><table><thead><tr><th>Associé</th><th>Avancé, voitures en cours</th><th>Avancé, voitures vendues</th><th>Encaissé</th><th>Part du bénéfice</th></tr></thead><tbody>${assoc}</tbody></table></div>${regle}${verses}
      <p class="note">Bénéfice partagé moitié-moitié. Chacun récupère ce qu'il a avancé plus sa part, une fois la voiture vendue. Ces chiffres ne sont pas une comptabilité : ni TVA, ni impôt.</p>`;
  }

  function bilanFiche(v) {
    const b = Gestion.bilanVoiture(v, aujourdhui());
    const l = (t, x, c) => `<div><dt>${t}</dt><dd${c ? ` class="${c}"` : ""}>${x}</dd></div>`;
    return l("Coût réel hors travaux", eur(b.cout_hors_travaux) + (b.ecart_cout !== null ? ` <small class="${cls(-b.ecart_cout)}">${sig(b.ecart_cout)} sur l'estimé</small>` : ""))
      + l("Travaux", eur(b.travaux_reels) + (b.travaux_reserve ? ` <small class="${b.depassement_travaux ? "neg" : ""}">réserve ${eur(b.travaux_reserve)}</small>` : ""))
      + (b.marge !== null ? l("Bénéfice avant travaux", sig(b.marge_avant_travaux), cls(b.marge_avant_travaux)) + l("Bénéfice réalisé", sig(b.marge), cls(b.marge))
        : l("Bénéfice estimé avant travaux", b.marge_estimee === null ? "–" : sig(b.marge_estimee), b.marge_estimee === null ? "" : cls(b.marge_estimee)))
      + l("En stock", b.jours_stock === null ? "pas encore achetée" : b.jours_stock + " jours");
  }

  function rendreFiche() {
    const v = trouver(ouverte), d = $("#fiche");
    if (!v) { if (d.open) d.close(); return; }
    const champ = (lib, nom, val, type, extra) => `<label>${lib}<input type="${type || "text"}" data-champ="${nom}" value="${esc(val || (type === "number" ? "" : ""))}" ${extra || ""}></label>`;
    const nb = (lib, nom, val) => champ(lib, nom, val || "", "number", 'min="0" step="1" inputmode="decimal"');
    d.innerHTML = `<form method="dialog" class="tetefiche"><h2>${esc(v.titre)}</h2><button class="fermer" aria-label="Fermer la fiche">Fermer</button></form>
     ${v.url ? `<p><a href="${esc(v.url)}" target="_blank" rel="noopener">Voir l'annonce</a></p>` : ""}
     <div class="grille">
      <label>Étape${v.vente ? " (vendue : annule la vente pour la changer)" : ""}<select data-champ="etape"${v.vente ? " disabled" : ""}>${options(Gestion.ETAPES, v.etape)}</select></label>
      <label>Responsable<select data-champ="responsable">${options(Gestion.ASSOCIES, v.responsable, "Personne")}</select></label>
      ${champ("Prochaine action", "action", v.action, "text", 'maxlength="200" placeholder="Appeler le vendeur"')}
      ${champ("Pour le", "echeance", v.echeance, "date")}
     </div>
     <h3>Bilan</h3><dl class="bilan" id="bilan">${bilanFiche(v)}</dl>
     <h3>Estimation de départ</h3>
     <div class="grille">${nb("Prix d'achat prévu (€)", "estime.achat", v.estime.achat)}${nb("Coût rendu en France, hors travaux (€)", "estime.cout", v.estime.cout)}${nb("Revente estimée (€)", "estime.revente", v.estime.revente)}${nb("Réserve de travaux (€)", "estime.travaux", v.estime.travaux)}</div>
     <h3>Dépenses réelles</h3>
     ${v.depenses.length ? `<ul class="depenses">${v.depenses.map(x => `<li><span>${dateFr(x.date) || "sans date"} · ${esc(x.categorie)}${x.note ? " · " + esc(x.note) : ""} · payé par ${esc(x.payeur || "?")}</span><b>${eur(x.montant)}</b><button data-act="oter-depense" data-dep="${esc(x.id)}" aria-label="Retirer cette dépense de ${eur(x.montant)}">Retirer</button></li>`).join("")}</ul>` : `<p class="vide">Aucune dépense saisie.</p>`}
     <form class="grille ajout" data-form="depense">
      <label>Date<input type="date" name="date" value="${aujourdhui()}" required></label>
      <label>Nature<select name="categorie">${options(Gestion.CATEGORIES, v.depenses.some(x => x.categorie === "achat") ? "transport" : "achat")}</select></label>
      <label>Montant (€)<input type="number" name="montant" min="0.01" step="0.01" inputmode="decimal" required></label>
      <label>Payé par<select name="payeur" required>${options(Gestion.ASSOCIES, etat.moi, "Choisir")}</select></label>
      <label class="large">Note<input type="text" name="note" maxlength="200" placeholder="Facture, devis, détail"></label>
      <button class="plein">Ajouter la dépense</button></form>
     <h3>Vente</h3>
     <form class="grille ajout" data-form="vente">
      <label>Date de vente<input type="date" name="date" value="${esc(v.vente ? v.vente.date : "")}" required></label>
      <label>Prix de vente (€)<input type="number" name="prix" min="1" step="1" inputmode="decimal" value="${v.vente ? v.vente.prix : ""}" required></label>
      <label>Encaissé par<select name="encaisse_par" required>${options(Gestion.ASSOCIES, v.vente ? v.vente.encaisse_par : etat.moi, "Choisir")}</select></label>
      <button class="plein">${v.vente ? "Corriger la vente" : "Enregistrer la vente"}</button></form>
     ${v.vente ? `<p><button class="lien" data-act="annuler-vente">Annuler la vente (la voiture repasse « En vente »)</button></p>` : ""}
     <h3>Journal et décisions</h3>
     ${v.journal.length ? `<ul class="journal">${v.journal.slice().reverse().map(j => `<li><small>${dateFr(j.date)} · ${esc(j.auteur || "?")}</small>${esc(j.texte)}</li>`).join("")}</ul>` : `<p class="vide">Rien de noté. Écris ici ce qui a été dit au vendeur, le prix proposé, pourquoi on continue ou on arrête.</p>`}
     <form class="ajout" data-form="journal"><label>Nouvelle note<textarea name="texte" rows="2" maxlength="1000" required></textarea></label><button class="plein">Noter</button></form>
     <p class="danger"><button data-act="supprimer" class="lien">Supprimer cette voiture du suivi</button></p>`;
    if (!d.open) d.showModal();
  }

  function ajouter(o, titre) {
    const v = Gestion.nettoyer({ id: uid(), titre: o ? o.titre : titre, modele: o ? o.modele : "", pays: o ? o.pays : "", source: o ? "annonce Vroum" : "saisie à la main", url: o ? o.url : "",
      etape: "reperee", responsable: etat.moi, estime: o ? { achat: o.prix_eur, cout: o.cout, revente: o.revente, travaux: o.travaux } : {}, cree: aujourdhui(), depuis: aujourdhui() });
    etat.voitures.push(v); sauver(v); ouverte = v.id; message = ""; rendreFond(); rendreFiche();
  }

  document.addEventListener("click", ev => {
    const b = ev.target.closest("[data-act]"); if (!b) return;
    const act = b.dataset.act, v = trouver(ouverte);
    if (act === "ouvrir") { ouverte = b.dataset.id; rendreFiche(); }
    else if (act === "suivre-vedette") { const o = OFFRES.find(x => x.id === b.dataset.id); if (o) ajouter(o, ""); }
    else if (act === "nouvelle") { $("#choix").innerHTML = options(OFFRES.map(o => [o.id, `${o.titre} · ${eur(o.prix_eur)}`]), "", "Choisir une annonce"); $("#nouvelle").showModal(); }
    else if (act === "oter-depense" && v) {
      if (!b.dataset.sur) { b.dataset.sur = "1"; b.textContent = "Confirmer"; return; }
      v.depenses = v.depenses.filter(x => x.id !== b.dataset.dep); v.retires = [...(v.retires || []), b.dataset.dep]; sauver(v); rendreFond(); rendreFiche();
    }
    else if (act === "annuler-vente" && v) { v.vente = null; v.etape = "en-vente"; v.depuis = aujourdhui(); sauver(v); rendreFond(); rendreFiche(); }
    else if (act === "regler") { etat.reglements.push({ id: uid(), date: aujourdhui(), de: b.dataset.de, a: b.dataset.a, montant: parseFloat(b.dataset.montant) || 0 }); sauver(); rendreFond(); }
    else if (act === "oter-reglement") { etat.reglements = etat.reglements.filter(r => r.id !== b.dataset.reg); sauver(); rendreFond(); }
    else if (act === "supprimer" && v) {
      if (b.dataset.sur) { etat.voitures = etat.voitures.filter(x => x.id !== v.id); etat.supprimees[v.id] = new Date().toISOString(); ouverte = null; sauver(); $("#fiche").close(); rendreFond(); }
      else { b.dataset.sur = "1"; b.textContent = "Appuie encore pour supprimer définitivement (dépenses et journal compris)"; }
    }
    else if (act === "exporter") {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([JSON.stringify({ vroum_gestion: 1, exporte: new Date().toISOString(), voitures: etat.voitures, supprimees: etat.supprimees, reglements: etat.reglements }, null, 1)], { type: "application/json" }));
      a.download = `vroum-gestion-${aujourdhui()}.json`; a.click(); URL.revokeObjectURL(a.href);
      etat.exporte = new Date().toISOString(); try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch (e) { stockage = false; }
      erreur = false; message = "Fichier exporté. Il contient vos prix et vos notes : ne le mets pas sur le site ni dans un dépôt public."; rendreFond();
    }
    else if (act === "importer") $("#fichier").click();
  });
  document.addEventListener("change", ev => {
    const t = ev.target;
    if (t.id === "moi") { etat.moi = t.value; sauver(); return; }
    if (t.id === "fichier" && t.files[0]) {
      t.files[0].text().then(txt => {
        const recu = JSON.parse(txt);
        if (!recu || recu.vroum_gestion !== 1 || !Array.isArray(recu.voitures)) throw new Error("pas un export");
        const r = Gestion.fusionner(etat, recu);
        etat.voitures = r.voitures; etat.supprimees = r.supprimees; etat.reglements = r.reglements; sauver();
        message = `Import terminé : ${r.ajoutees} voiture(s) ajoutée(s), ${r.mises_a_jour} complétée(s), ${r.inchangees} déjà à jour${r.rejetees ? `, ${r.rejetees} illisible(s)` : ""}. Rien de ce que tu avais saisi n'a été retiré.`;
      erreur = false; }).catch(() => { erreur = true; message = "Ce fichier n'est pas un export Vroum lisible. Rien n'a été changé."; }).finally(() => { t.value = ""; rendreFond(); });
      return;
    }
    const v = trouver(ouverte), nom = t.dataset.champ; if (!v || !nom) return;
    if (nom.startsWith("estime.")) v.estime[nom.slice(7)] = Math.max(parseFloat(t.value) || 0, 0);
    else { if (nom === "etape" && v.etape !== t.value) v.depuis = aujourdhui(); v[nom] = t.value; }
    sauver(v); rendreFond(); $("#bilan").innerHTML = bilanFiche(v);
  });
  document.addEventListener("submit", ev => {
    const f = ev.target, type = f.dataset.form; if (!type) return;
    ev.preventDefault();
    const D = Object.fromEntries(new FormData(f));
    if (type === "nouvelle") {
      const o = OFFRES.find(x => x.id === D.offre);
      if (!o && !D.titre.trim()) return;
      $("#nouvelle").close(); f.reset(); ajouter(o, D.titre.trim()); return;
    }
    const v = trouver(ouverte); if (!v) return;
    if (type === "depense") {
      v.depenses.push({ id: uid(), date: D.date, categorie: D.categorie, montant: Math.max(parseFloat(D.montant) || 0, 0), payeur: D.payeur, note: D.note.slice(0, 200) });
      if (D.categorie === "achat" && ["reperee", "contactee", "vue"].includes(v.etape)) { v.etape = "achetee"; v.depuis = aujourdhui(); }
    } else if (type === "vente") {
      v.vente = { date: D.date, prix: parseFloat(D.prix) || 0, encaisse_par: D.encaisse_par };
      if (v.etape !== "vendue") { v.etape = "vendue"; v.depuis = aujourdhui(); }
      v.action = ""; v.echeance = "";
    } else if (type === "journal") v.journal.push({ date: aujourdhui(), auteur: etat.moi, texte: D.texte.slice(0, 1000) });
    sauver(v); rendreFond(); rendreFiche();
  });
  $("#fiche").addEventListener("close", () => { ouverte = null; });
  rendreVedettes();
  rendreFond();
})();
