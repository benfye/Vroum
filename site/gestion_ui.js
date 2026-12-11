/* Tableau de bord de gestion : affichage. Les calculs sont dans gestion.js (objet Gestion).
   Les données restent dans ce navigateur (localStorage) ; rien n'est envoyé nulle part. */
(() => {
  const CLE = "vroum-gestion-v1";
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const eur = x => Gestion.nombre(Math.abs(x)) + "\u00a0€";
  const sig = x => (x < 0 ? "−" : "+") + eur(x);
  const cls = x => (x < 0 ? "neg" : "pos");
  const aujourdhui = () => new Date().toISOString().slice(0, 10);
  const dateFr = d => (d ? d.split("-").reverse().join("/") : "");
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  const NOM = Object.fromEntries(Gestion.ETAPES);
  const PAYS = { FR: "France", GB: "Royaume-Uni", ES: "Espagne", DE: "Allemagne", BE: "Belgique", IT: "Italie", NL: "Pays-Bas", PT: "Portugal" };
  // Papiers (#59) : règles dans PAPIERS (data/papiers.json), tri par voiture dans Gestion.papiers.
  const STAT = { particulier: "Particulier", societe: "Société (marchand)" };
  const ORIG = { GB: "Royaume-Uni", UE: "Espagne, Allemagne, Belgique (UE)", FR: "France" };
  const vuePapiers = { origine: "GB" };

  let etat = { statut: "", moi: "", parts: { fye: 0.5, Jerem: 0.5 }, voitures: [], supprimees: {}, reglements: [], exporte: "", modifie: "" };
  var ouverte = null, message = "", erreur = false, stockage = true;
  try {
    const texte = localStorage.getItem(CLE);
    try {
      const brut = JSON.parse(texte || "null");
      if (brut && Array.isArray(brut.voitures)) {
        Object.assign(etat, Gestion.fusionner({ voitures: [] }, brut));
        ["ajoutees", "mises_a_jour", "inchangees", "rejetees"].forEach(k => delete etat[k]);
        etat.moi = Gestion.ASSOCIES.includes(brut.moi) ? brut.moi : ""; etat.statut = STAT[brut.statut] ? brut.statut : "";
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
        <p class="note">Bénéfice avant travaux. ${m.passe ? `${m.n_passent >= 2 ? m.n_passent + " annonces passent" : m.n_passent + " annonce passe"} le profil (${esc(profil)}).` : `Aucune annonce ne passe le profil (${esc(profil)}).`}</p>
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
        <p class="chiffres"><span>${/^budget/i.test(a.budget) ? esc(a.budget) : `Budget <b>${esc(a.budget)}</b>`}</span><span>Voiture ${v.sur_place ? "sur place" : "rendue en France"} <b>${eur(v.cout)}</b></span><span>${d.date ? `Demande du <b>${dateFr(d.date)}</b>` : "Date inconnue"}</span><span>${esc(PAYS[d.pays] || d.pays || "")}</span></p>
        <p class="${v.ecart == null ? "manque" : "note"}">${esc(verdict)}.</p>
        ${d.url ? `<p class="note"><a href="${esc(d.url)}" target="_blank" rel="noopener">Voir la demande</a> (${esc(d.source)}) · ${Gestion.pluriel(a.nb_demandes, "demande")} de l'année au total</p>` : ""}`;
    }
    rendreModeles(A.modeles || []);
  }
  /* Prix par modèle : une ligne par modèle sur un axe commun (bornes rondes, pas forcément 0 : on lit des positions).
     ○ achat, ◆ rendue en France, ● revente ; trait fin achat → rendue (frais), trait épais rendue → revente
     (vert si on gagne, rouge si on perd). Points trop proches : décalés en hauteur. Survol, doigt ou Tab : bulle. */
  function rendreModeles(M) {
    if (!M.length) { $("#modeles").innerHTML = `<p class="vide">Pas encore d'annonce chiffrée.</p>`; return; }
    const E = Gestion.echelle(Math.min(...M.map(r => Math.min(r.achat, r.cout, r.revente))), Math.max(...M.map(r => Math.max(r.achat, r.cout, r.revente))));
    const x = v => 100 * (v - E.de) / (E.a - E.de), pc = v => x(v).toFixed(2) + "%";
    const k = v => E.a >= 10000 ? (v / 1000).toLocaleString("fr-FR") + " k€" : v.toLocaleString("fr-FR") + " €";   // un seul style par axe
    const grille = E.graduations.map(g => `<i class="g" style="left:${pc(g)}"></i>`).join("");
    const ligne = r => {
      const P = [["a", r.achat], ["c", r.cout], ["r", r.revente]].sort((p, q) => p[1] - q[1]);
      const pres = i => x(P[i + 1][1]) - x(P[i][1]) < 3, dy = {};   // points à moins de 3 % : décalés en hauteur, les trois s'il le faut
      if (pres(0) && pres(1)) [dy[P[0][0]], dy[P[1][0]], dy[P[2][0]]] = [-7, 0, 7];
      else for (const i of [0, 1]) if (pres(i)) { dy[P[i][0]] = -5; dy[P[i + 1][0]] = 5; }
      const seg = (u, v, c) => `<s class="${c}" style="left:${pc(Math.min(u, v))};width:${(Math.abs(x(v) - x(u))).toFixed(2)}%"></s>`;
      const pt = (c, v) => `<em class="m-${c}" style="left:${pc(v)};--dy:${dy[c] || 0}px"></em>`;
      const texte = `${r.modele}, ${r.n} annonce${r.n > 1 ? "s" : ""} : achat ${eur(r.achat)}, rendue en France ${eur(r.cout)}, revente ${eur(r.revente)}, ${r.ecart < 0 ? "perte" : "gain"} ${sig(r.ecart)}`;
      return `<li><div class="lm" tabindex="0" role="img" aria-label="${esc(texte)}" data-modele="${esc(r.modele)}" data-n="${r.n}" data-achat="${r.achat}" data-cout="${r.cout}" data-revente="${r.revente}" data-ecart="${r.ecart}">
        <span class="nom"><b>${esc(r.modele)}</b> <small>${r.n} annonce${r.n > 1 ? "s" : ""}</small></span><b class="ecart ${cls(r.ecart)}">${sig(r.ecart)}</b>
        <div class="piste2" aria-hidden="true">${grille}${seg(r.achat, r.cout, "frais")}${seg(r.cout, r.revente, r.ecart < 0 ? "perte" : "gain")}${pt("a", r.achat)}${pt("c", r.cout)}${pt("r", r.revente)}</div></div></li>`;
    };
    const tableau = `<details class="chiffres-modeles"><summary class="note">Voir les chiffres</summary><div class="defile"><table><thead><tr><th>Modèle</th><th>Annonces</th><th>Achat</th><th>Rendue</th><th>Revente</th><th>Rendue → revente</th></tr></thead><tbody>${M.map(r => `<tr><th scope="row">${esc(r.modele)}</th><td>${r.n}</td><td>${eur(r.achat)}</td><td>${eur(r.cout)}</td><td>${eur(r.revente)}</td><td class="${cls(r.ecart)}">${sig(r.ecart)}</td></tr>`).join("")}</tbody></table></div></details>`;
    $("#modeles").innerHTML = `<p class="legende-m"><span><em class="m-a"></em>achat</span><span><em class="m-c"></em>rendue en France</span><span><em class="m-r"></em>revente</span><span><s class="gain"></s><s class="perte"></s>rendue → revente</span></p>
      <div class="pm">
      <div class="axe-m" aria-hidden="true">${E.graduations.map((g, i, T) => `<span style="left:${pc(g)}"${(T.length - 1 - i) % 2 ? ' class="impair"' : ""}>${k(g)}</span>`).join("")}</div>
      ${[M.slice(0, 8), M.slice(8)].map((G, i) => !G.length ? "" : (i ? `<details><summary class="note">${G.length} autre${G.length > 1 ? "s" : ""} modèle${G.length > 1 ? "s" : ""}</summary>` : "") + `<ul class="modeles2">${G.map(ligne).join("")}</ul>` + (i ? "</details>" : "")).join("")}
      <p class="bulle" aria-hidden="true" hidden></p></div>
      <p class="note">Médianes des annonces du relevé, en euros. Écart = revente estimée − prix rendu en France, avant travaux.</p>${tableau}`;
    const boite = $("#modeles .pm"), bulle = boite.querySelector(".bulle");
    const montrer = li => {
      const d = li.dataset, piste = li.querySelector(".piste2"), rb = boite.getBoundingClientRect(), pb = piste.getBoundingClientRect();
      bulle.innerHTML = `<b>${sig(+d.ecart)}</b> ${esc(d.modele)}<br><span>achat ${eur(+d.achat)} · rendue ${eur(+d.cout)} · revente ${eur(+d.revente)} · ${d.n} annonce${d.n > 1 ? "s" : ""}</span>`;
      const px = pb.left - rb.left + pb.width * x(Math.max(+d.cout, +d.revente)) / 100;
      bulle.hidden = false; bulle.style.setProperty("--dx", "0%");
      const w = bulle.offsetWidth;                         // la bulle reste dans la carte, même sur téléphone
      bulle.style.left = Math.max(0, Math.min(px - w / 2, rb.width - w)) + "px"; bulle.style.top = (pb.top - rb.top) + "px";
      boite.querySelectorAll(".lm.actif").forEach(l => l.classList.remove("actif")); li.classList.add("actif");
    };
    const cacher = () => { bulle.hidden = true; boite.querySelectorAll(".lm.actif").forEach(l => l.classList.remove("actif")); };
    boite.querySelectorAll(".modeles2 .lm").forEach(li => {
      li.addEventListener("pointerenter", () => montrer(li)); li.addEventListener("focus", () => montrer(li));
      li.addEventListener("pointerleave", cacher); li.addEventListener("blur", cacher);
    });
  }
  // Pictos au trait (24×24), couleur du texte : même famille partout.
  const PICTO = {
    voiture: '<path d="M3 16v-3l2-5h11l3 5h2v3"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="16.5" cy="16.5" r="2"/><path d="M5 13h16"/>',
    euro: '<path d="M18 6.5A7 7 0 1 0 18 17.5"/><path d="M4 10h9M4 14h9"/>',
    courbe: '<path d="M3 19h18"/><path d="M4 15l5-5 4 3 7-7"/><path d="M15 6h5v5"/>',
    alerte: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    liste: '<path d="M9 6h12M9 12h12M9 18h12"/><path d="M3.5 6h.5M3.5 12h.5M3.5 18h.5"/>',
    balance: '<path d="M12 3v18M5 21h14M4 7h16"/><path d="M4 7l-3 7a3 3 0 0 0 6 0zM20 7l-3 7a3 3 0 0 0 6 0z"/>',
    fichier: '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M4 17v3h16v-3"/>',
    tel: '<path d="M5 3h4l2 5-3 2a11 11 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
  };
  const picto = n => `<svg class="picto" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${PICTO[n]}</svg>`;
  const calme = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
  // Couleur de chaque étape : bleus pour la recherche, rouges pour l'achat et le rapatriement, jaune pour l'atelier, vert pour la vente.
  /* Une couleur par phase, pas par étape : l'œil lit d'abord où en est l'argent (repérer, acheter et remettre en état,
     vendre, clos). Les étapes d'une même phase se distinguent par leur nom dans la légende et le blanc entre les arcs. */
  const PHASES = [["Prospection", "var(--bleu-trait)", ["reperee", "contactee", "vue"]],
    ["Achat et remise", "var(--rouge-mag)", ["achetee", "transport", "papiers", "travaux"]],
    ["Vente", "var(--encre)", ["en-vente"]], ["Vendue", "var(--vert)", ["vendue"]], ["Abandonnée", "var(--gris)", ["abandonnee"]]];
  const TEINTE = Object.fromEntries(PHASES.flatMap(([, c, L]) => L.map(k => [k, c])));
  let periode = 6, anime = !calme();

  function rendreSalut() {
    const L = etat.voitures, jour = aujourdhui(), T = Gestion.aFaire(L, jour);
    const retards = T.filter(t => t.type === "retard").length, auj = T.filter(t => t.echeance === jour).length;
    const d = new Date(), date = d.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
    const h = d.getHours(), bonjour = h >= 18 ? "Bonsoir" : "Bonjour";
    const resume = !L.length ? "Aucune voiture suivie pour l'instant : commence par la meilleure offre ci-dessous."
      : [`${Gestion.pluriel(T.filter(t => t.type !== "sans-action").length, "chose")} à faire`, auj ? `${auj} pour aujourd'hui` : "", retards ? `<b class="neg">${retards} en retard</b>` : "<b class=\"pos\">rien en retard</b>", `${eur(Gestion.tresorerieImmobilisee(L))} immobilisés`].filter(Boolean).join(" · ");
    $("#salut").innerHTML = `<div><p class="date">${esc(date)}</p><p class="bonjour">${bonjour}${etat.moi ? " " + esc(etat.moi) : ""}</p><p class="resume">${resume}</p></div>
      <div class="rapides">
        <button class="rapide" data-act="nouvelle">${picto("plus")}<span>Suivre une voiture</span></button>
        <a class="rapide" href="#titre-afaire">${picto("liste")}<span>À faire${retards ? `<em>${retards}</em>` : ""}</span></a>
        <a class="rapide" href="#r3">${picto("balance")}<span>Comptes</span></a>
        <a class="rapide" href="tableau.html">${picto("tel")}<span>À appeler</span></a>
        <button class="rapide" data-act="exporter">${picto("fichier")}<span>Exporter</span></button>
      </div>`;
    const b = $("#badge-retard"); b.hidden = !retards; b.textContent = retards; b.title = `${Gestion.pluriel(retards, "action")} en retard`;
  }

  // Anneau : une part par étape non vide, total au centre ; la légende mène à la colonne de l'étape.
  function rendreEtapes() {
    const E = Gestion.parEtape(etat.voitures), total = E.reduce((s, e) => s + e.n, 0);
    const pleines = E.filter(e => e.n), vides = E.filter(e => !e.n);
    const R = 15.915, C = 100;   // circonférence de 100 : un pourcentage = une longueur
    let deja = 0;
    const parts = pleines.map(e => { const p = C * e.n / total, arc = `<circle class="part" r="${R}" cx="21" cy="21" stroke="${TEINTE[e.etape]}" stroke-dasharray="${(p - (pleines.length > 1 ? .8 : 0)).toFixed(2)} ${(C - p + (pleines.length > 1 ? .8 : 0)).toFixed(2)}" stroke-dashoffset="${(25 - deja).toFixed(2)}"><title>${esc(e.nom)} : ${e.n}</title></circle>`; deja += p; return arc; }).join("");
    const enCours = E.filter(e => e.etape !== "vendue" && e.etape !== "abandonnee").reduce((s, e) => s + e.n, 0);
    $("#etapes").innerHTML = !total ? `<p class="note">Aucune voiture suivie dans ce navigateur : suis la meilleure offre ci-dessus, ou importe le fichier de ton associé.</p>`
      : `<div class="anneau"><svg viewBox="0 0 42 42" role="img" aria-label="${esc(pleines.map(e => `${e.nom} ${e.n}`).join(", "))}"><circle r="${R}" cx="21" cy="21" stroke="var(--trait)"/>${parts}</svg>
        <p class="centre"><b>${enCours}</b><span>en cours</span><small>${Gestion.pluriel(total, "suivie")}</small></p></div>
        <div class="phases">${PHASES.map(([nom, c, K]) => { const P = pleines.filter(e => K.includes(e.etape)); if (!P.length) return ""; const n = P.reduce((s, e) => s + e.n, 0);
          const tete = `<i style="background:${c}"></i>${esc(nom)}<b>${n}</b><small>${Math.round(100 * n / total)} %</small>`;
          return K.length > 1 ? `<div class="phase"><p class="phase-nom">${tete}</p><ul class="legende-etapes">${P.map(e => `<li><button data-act="voir-etape" data-etape="${esc(e.etape)}">${esc(e.nom)}<b>${e.n}</b></button></li>`).join("")}</ul></div>`
            : `<div class="phase"><button class="phase-nom" data-act="voir-etape" data-etape="${esc(P[0].etape)}">${tete}</button></div>`; }).join("")}</div>
        ${vides.length ? `<p class="note">Aucune voiture : ${esc(vides.map(e => e.nom.toLowerCase()).join(", "))}.</p>` : ""}`;
  }

  // Courbe du solde cumulé (encaissé − sorti), barres du mois : sorti en rouge, encaissé en vert. Survol ou doigt : bulle du mois.
  function rendreTresorerie() {
    const F = Gestion.fluxMensuels(etat.voitures, aujourdhui(), periode);
    if (!F.some(f => f.sorti || f.encaisse || f.solde)) { $("#tresorerie").innerHTML = `<p class="vide">La courbe se dessine dès la première dépense saisie sur une voiture.</p>`; return; }
    const W = 320, H = 160, g = 6, d = 30, bas = H - 18;   // deux bandes : courbe du solde en haut, barres du mois en bas (échelles séparées)
    const hautM = Math.max(1, ...F.map(f => Math.max(f.sorti, f.encaisse)));
    const lo = Math.min(0, ...F.map(f => f.solde)), hi = Math.max(0, ...F.map(f => f.solde)), et = hi - lo || 1;
    const x = i => g + (i + .5) * (W - 2 * g) / F.length, y = v => 8 + (hi - v) / et * (bas - d - 18);
    const pts = F.map((f, i) => [x(i), y(f.solde)]);
    const ligne = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
    const zone = `${ligne} L${pts[pts.length - 1][0].toFixed(1)} ${y(0).toFixed(1)} L${pts[0][0].toFixed(1)} ${y(0).toFixed(1)} Z`;
    const bw = Math.min(10, (W - 2 * g) / F.length / 3);
    const barres = F.map((f, i) => `<rect x="${(x(i) - bw - 1).toFixed(1)}" y="${(bas - d * f.sorti / hautM).toFixed(1)}" width="${bw.toFixed(1)}" height="${(d * f.sorti / hautM).toFixed(1)}" fill="var(--rouge-mag)" opacity=".85"/><rect x="${(x(i) + 1).toFixed(1)}" y="${(bas - d * f.encaisse / hautM).toFixed(1)}" width="${bw.toFixed(1)}" height="${(d * f.encaisse / hautM).toFixed(1)}" fill="var(--vert)"/>`).join("");
    const nomMois = k => MOIS[+k.slice(5) - 1];
    const etiq = F.map((f, i) => (F.length <= 6 || i % 2 === F.length % 2) ? `<text x="${x(i).toFixed(1)}" y="${H - 4}" text-anchor="middle">${nomMois(f.mois)}</text>` : "").join("");
    const der = F[F.length - 1], tot = k => F.reduce((s, f) => s + f[k], 0);
    $("#tresorerie").innerHTML = `<div class="courbe" data-n="${F.length}"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(`Solde cumulé fin ${nomMois(der.mois)} : ${sig(der.solde)}`)}">
      <defs><linearGradient id="degrade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--bleu-trait)" stop-opacity=".16"/><stop offset="1" stop-color="var(--bleu-trait)" stop-opacity="0"/></linearGradient></defs>
      <line x1="${g}" x2="${W - g}" y1="${y(0).toFixed(1)}" y2="${y(0).toFixed(1)}" class="zero"/><text class="axe0" x="${g}" y="${(y(0) + (y(0) < 20 ? 11 : -4)).toFixed(1)}">0 €</text>
      <line class="base" x1="${g}" x2="${W - g}" y1="${bas}" y2="${bas}"/>
      ${barres}<path d="${zone}" fill="url(#degrade)"/><path d="${ligne}" class="trace" pathLength="1"/>
      <line class="guide" x1="0" x2="0" y1="0" y2="${bas}"/><circle class="point" r="4.5" cx="${pts[pts.length - 1][0].toFixed(1)}" cy="${pts[pts.length - 1][1].toFixed(1)}"/>${etiq}
      <text class="fin" x="${(pts[pts.length - 1][0] + 2).toFixed(1)}" y="${(pts[pts.length - 1][1] + (pts[pts.length - 1][1] > bas - 50 ? -10 : 16)).toFixed(1)}" text-anchor="end">${sig(der.solde)}</text></svg>
      <p class="bulle" aria-hidden="true"></p><p class="vh" aria-live="polite"></p></div>
      <p class="legende"><span><i style="background:var(--bleu-trait)"></i>solde cumulé (encaissé − sorti)</span><span><i style="background:var(--rouge-mag)"></i>sorti</span><span><i style="background:var(--vert)"></i>encaissé</span></p>
      <dl class="mini"><div><dt>Sorti</dt><dd>${eur(tot("sorti"))}</dd></div><div><dt>Encaissé</dt><dd>${eur(tot("encaisse"))}</dd></div><div><dt>Solde à ce jour</dt><dd class="${cls(der.solde)}">${sig(der.solde)}</dd></div></dl>`;
    const boite = $("#tresorerie .courbe"), svg = boite.querySelector("svg"), bulle = boite.querySelector(".bulle"), guide = svg.querySelector(".guide"), point = svg.querySelector(".point");
    const montrer = i => {
      const f = F[i], [px, py] = pts[i];
      point.setAttribute("cx", px.toFixed(1)); point.setAttribute("cy", py.toFixed(1)); guide.setAttribute("x1", px); guide.setAttribute("x2", px);
      bulle.innerHTML = `<b>${sig(f.solde)}</b> ${nomMois(f.mois)} ${f.mois.slice(0, 4)}<br><span>sorti ${eur(f.sorti)} · encaissé ${eur(f.encaisse)}</span>`;
      bulle.style.left = (100 * px / W) + "%";   // bulle dans la bande réservée au-dessus du graphique : elle ne cache ni courbe ni barres
      bulle.style.setProperty("--dx", px > W * .66 ? "-100%" : px < W * .33 ? "0%" : "-50%");
    };
    montrer(F.length - 1);
    const annonce = boite.querySelector(".vh");
    const suivre = ev => { const r = svg.getBoundingClientRect(); i0 = Math.max(0, Math.min(F.length - 1, Math.floor((ev.clientX - r.left) / r.width * F.length))); montrer(i0); boite.classList.add("actif"); };
    svg.addEventListener("pointermove", suivre); svg.addEventListener("pointerdown", suivre);
    svg.tabIndex = 0; let i0 = F.length - 1;              // clavier : flèches gauche et droite d'un mois à l'autre
    svg.addEventListener("keydown", ev => { if (!/Arrow(Left|Right)/.test(ev.key)) return; ev.preventDefault(); i0 = Math.max(0, Math.min(F.length - 1, i0 + (ev.key === "ArrowLeft" ? -1 : 1))); montrer(i0); boite.classList.add("actif");
      annonce.textContent = `${nomMois(F[i0].mois)} ${F[i0].mois.slice(0, 4)} : solde ${sig(F[i0].solde)}, sorti ${eur(F[i0].sorti)}, encaissé ${eur(F[i0].encaisse)}`; });
    svg.addEventListener("blur", () => { i0 = F.length - 1; montrer(i0); boite.classList.remove("actif"); });
    svg.addEventListener("pointerleave", () => { i0 = F.length - 1; montrer(i0); boite.classList.remove("actif"); });
  }

  function rendreActivite() {
    const A = Gestion.activite(etat.voitures, 6);
    $("#activite").innerHTML = !A.length ? `<p class="vide">Les dépenses et les ventes saisies apparaîtront ici.</p>`
      : `<ul class="operations">${A.map(a => `<li><button data-act="ouvrir" data-id="${esc(a.id)}"><span class="cat ${a.type === "vente" ? "vente" : ""}">${esc(a.categorie)}</span>
        <span class="quoi"><b>${esc(a.titre)}</b><small>${dateFr(a.date)}${a.qui ? " · " + esc(a.qui) : ""}</small></span><b class="${cls(a.montant)}">${sig(a.montant)}</b></button></li>`).join("")}</ul>`;
  }

  // Chiffres qui montent jusqu'à leur valeur au premier affichage (désactivé si l'appareil demande moins d'animation).
  function compter(racine) {
    if (!anime) return;
    for (const el of racine.querySelectorAll("[data-compte]")) {
      const fin = el.textContent, m = fin.match(/^(\D*)(\d[\d\s\u202f\u00a0]*\d|\d)(\D*)$/);
      const cible = m ? parseInt(m[2].replace(/\D/g, ""), 10) : 0;
      if (!(cible > 0)) continue;
      const t0 = performance.now(), duree = 700;
      const pas = t => { const k = Math.min(1, (t - t0) / duree), v = Math.round(cible * (1 - Math.pow(1 - k, 3)));
        el.textContent = k < 1 ? m[1] + Gestion.nombre(v) + m[3] : fin;
        if (k < 1) requestAnimationFrame(pas); };
      requestAnimationFrame(pas);
    }
  }

  // --- Praticité (#114) : vue filtrée (gardée dans ce navigateur, jamais exportée), message bref avec « Annuler ».
  const CLE_VUE = "vroum-gestion-vue";
  let vue = { q: "", qui: "", retard: false, actives: false, tri: "urgence" }, tachesToutes = false;
  try { Object.assign(vue, JSON.parse(localStorage.getItem(CLE_VUE) || "{}")); vue.q = ""; } catch (e) { /* vue par défaut */ }
  const garderVue = () => { try { localStorage.setItem(CLE_VUE, JSON.stringify(vue)); } catch (e) { /* sans effet */ } };
  const filtreActif = () => !!(vue.q.trim() || vue.qui || vue.retard || vue.actives);
  let minuterie = null;
  const TOAST = $("#toast");
  function toast(texte, defaire) {
    const t = TOAST; clearTimeout(minuterie);
    (document.querySelector("dialog[open]") || document.body).appendChild(t);   // au-dessus de la fiche ouverte
    t.innerHTML = `<span>${esc(texte)}</span>${defaire ? `<button type="button" data-act="defaire">Annuler</button>` : ""}`;
    t.hidden = false; t.defaire = defaire || null;
    minuterie = setTimeout(() => { t.hidden = true; t.defaire = null; }, defaire ? 7000 : 3500);
  }
  // Fait un changement annulable : la copie d'avant est remise si on appuie sur « Annuler ».
  function annulable(texte, changer) {
    const avant = JSON.stringify(etat);
    changer(); sauver(); rendreFond(); if (ouverte) rendreFiche();
    toast(texte, () => { etat = JSON.parse(avant); sauver(); rendreFond(); if (ouverte) rendreFiche(); toast("Annulé."); });
  }

  function rendreFond() {
    rendreEtapes();
    const L = etat.voitures, jour = aujourdhui();
    const cours = L.filter(v => v.etape !== "vendue" && v.etape !== "abandonnee");
    const T = Gestion.aFaire(L, jour);
    const retards = T.filter(t => t.type === "retard").length;
    const marge = Gestion.margeRealisee(L);
    const Mv = Gestion.mouvement(L, jour, 30), pl = (n, mot) => Gestion.pluriel(n, mot);
    // Ligne « 30 derniers jours » : ce qui a bougé, flèche et sens écrits (jamais la couleur seule).
    const mvt = (n, texte, signe) => n ? `<em class="mvt ${signe || ""}">${signe ? `<span aria-hidden="true">${signe === "neg" ? "▼" : "▲"}</span> ` : ""}${esc(texte)} <i>en 30 j</i></em>` : `<em class="mvt calme">rien de neuf en 30 j</em>`;
    // Issue #104 : chaque tuile mène à la partie qui la détaille.
    const CIBLES_TUILES = ["titre-etapes", "r3", "r3", "titre-afaire"];
    $("#tuiles").innerHTML = [["voiture", cours.length, "voitures en cours", `dont ${L.filter(Gestion.possedee).length} en stock (achetées, pas encore vendues)`, "", mvt(Mv.suivies, `+${Mv.suivies} au suivi`, "pos")],
      ["euro", eur(Gestion.tresorerieImmobilisee(L)), "argent immobilisé", "dépensé pour les voitures en stock", "", mvt(Mv.depense, `${eur(Mv.depense)} dépensés`)],
      ["courbe", sig(marge), "bénéfice réalisé", `${Gestion.pluriel(L.filter(Gestion.vendue).length, "voiture vendue", "voitures vendues")}, tous frais et travaux déduits`, marge ? cls(marge) : "", mvt(Mv.ventes, `${sig(Mv.benefice)}, ${pl(Mv.ventes, "vente")}`, Mv.benefice < 0 ? "neg" : "pos")],
      ["alerte", retards, "actions en retard", `${T.filter(t => t.type !== "sans-action").length} à faire en tout`, retards ? "neg" : "", `<em class="mvt ${retards ? "neg" : "calme"}">${retards ? `<span aria-hidden="true">▼</span> à rattraper d'abord` : "tout est à l'heure"}</em>`]]
      .map(([p, n, t, d, c, m], i) => `<a class="tuile${c === "neg" && i === 3 ? " chaud" : ""}" href="#${CIBLES_TUILES[i]}"><span class="ico">${picto(p)}</span><b class="${c}" data-compte>${n}</b><span>${esc(t)}</span><small>${esc(d)}</small>${m}</a>`).join("");
    compter($("#tuiles")); anime = false;
    rendreSalut(); rendreTresorerie(); rendreActivite();
    $("#info").innerHTML = (stockage ? "" : `<p class="alerte">Ce navigateur refuse d'enregistrer : tes saisies seront perdues à la fermeture. Exporte-les avant de quitter.</p>`) + (message ? `<p class="${erreur ? "alerte" : "ok"}" role="status">${esc(message)}</p>` : "");
    const aSauver = etat.voitures.length && etat.modifie > (etat.exporte || "");
    // Règles Apple (#128) : un avertissement propose l'action qui le règle, au lieu d'une phrase seule.
    const rappel = $("#rappel"), aFaire = etat.voitures.length && (aSauver || !etat.exporte);
    rappel.classList.toggle("a-sauver", !!aFaire);
    rappel.innerHTML = !etat.voitures.length ? "" : aFaire ? `<span>${etat.exporte ? `Des saisies ne sont pas dans ton dernier export (${dateFr(etat.exporte.slice(0, 10))}). Exporte pour ne rien perdre si ce navigateur est vidé.` : "Tu n'as encore jamais exporté : ce navigateur détient la seule copie. Exporte pour ne rien perdre."}</span><button type="button" class="btn sec" data-act="exporter">Exporter maintenant</button>` : `Tout est dans ton export du ${dateFr(etat.exporte.slice(0, 10))}.`;
    $("#moi").innerHTML = options(Gestion.ASSOCIES, etat.moi, "Qui es-tu ?");
    rendreListe();
    rendreComptes();
  }

  // À faire et Par étape, selon la recherche et les filtres ; les chiffres clés restent sur toutes les voitures.
  let plusVu = false;  // « Plus de filtres » ouvert une fois au chargement si des filtres y sont actifs
  function rendreListe() {
    const L = etat.voitures, jour = aujourdhui(), actif = filtreActif();
    const F = Gestion.trier(Gestion.filtrer(L, vue, jour), vue.tri, jour), garde = new Set(F.map(v => v.id));
    const T = Gestion.aFaire(L, jour).filter(t => garde.has(t.id));
    if (document.activeElement !== $("#q")) $("#q").value = vue.q;
    $("#qui").value = vue.qui; $("#tri").value = vue.tri;
    document.querySelectorAll("[data-filtre]").forEach(b => b.setAttribute("aria-pressed", !!vue[b.dataset.filtre]));
    // Filtres repliés sous « Plus de filtres » : leur nombre reste visible sur le bouton.
    const replies = (vue.qui ? 1 : 0) + (vue.retard ? 1 : 0) + (vue.actives ? 1 : 0);
    $("#f-actifs").textContent = replies ? String(replies) : "";
    if (replies && !plusVu) { $("#f-plus").open = true; plusVu = true; }
    $("#compte").innerHTML = !L.length ? "" : actif ? `${F.length} sur ${Gestion.pluriel(L.length, "voiture")} · ${Gestion.pluriel(T.length, "chose")} à faire<button type="button" class="lien" data-act="effacer-filtres">Tout afficher</button>` : `${Gestion.pluriel(L.length, "voiture suivie", "voitures suivies")} · ${Gestion.pluriel(T.length, "chose")} à faire`;
    const LIB = { retard: "En retard", travaux: "Travaux", stock: "Stock long", action: "À faire", "sans-action": "À préciser" };
    const MAX = 6, vues = tachesToutes ? T : T.slice(0, MAX);
    const videFiltre = `<div class="vide-filtre"><b>Aucune voiture ne correspond</b><span class="note">${vue.q.trim() ? `Rien pour « ${esc(vue.q.trim())} »` : "Aucune voiture avec ces filtres"}.</span><button type="button" class="btn sec" data-act="effacer-filtres">Tout afficher</button></div>`;
    $("#afaire").innerHTML = !L.length ? `<p class="vide">Rien à faire tant qu'aucune voiture n'est suivie. Ajoute la première avec le bouton « Suivre une voiture ».</p>`
      : actif && !F.length ? videFiltre
      : !T.length ? `<p class="vide">${actif ? "Rien à faire pour ces voitures." : "Rien en attente."}</p>`
      : `<ul class="taches">${vues.map(t => { const v = trouver(t.id), finissable = t.type === "action" || t.type === "retard"; return `<li><button data-act="ouvrir" data-id="${esc(t.id)}"><span class="pastille ${t.type}">${LIB[t.type]}</span><span><b>${esc(v.titre)}</b> : ${esc(t.texte)}${t.echeance ? ` · pour le ${dateFr(t.echeance)}` : ""}${t.retard > 0 ? ` · ${t.retard} j de retard` : ""}${t.responsable ? ` · ${esc(t.responsable)}` : ""}</span></button>${finissable ? `<button class="fait" data-act="fait" data-id="${esc(t.id)}" aria-label="${esc(`Fait : ${t.texte}, ${v.titre}`)}">Fait</button>` : ""}</li>`; }).join("")}</ul>`
        + (T.length > MAX ? `<p class="plus-taches"><button type="button" class="btn sec" data-act="toutes-taches" aria-expanded="${tachesToutes}">${tachesToutes ? "N'afficher que les plus urgentes" : `Voir les ${T.length - MAX} autres`}</button></p>` : "");
    $("#suivi").classList.toggle("filtre", actif); $("#titre-etapes").hidden = !!(L.length && actif && !F.length);
    $("#suivi").innerHTML = L.length && actif && !F.length ? "" : Gestion.ETAPES.map(([k, n]) => { const G = F.filter(v => v.etape === k); return `<section class="etape${G.length ? "" : " vide-etape"}" id="etape-${k}" style="--teinte:${TEINTE[k]}"><h3>${esc(n)} <span>${G.length}</span></h3>${G.map(carteVoiture).join("")}</section>`; }).join("");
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

  // --- Papiers et démarches (#59) : rubrique 05 et liste à cocher de la fiche
  const statut = () => (STAT[etat.statut] ? etat.statut : STAT[PAPIERS.statut_defaut] ? PAPIERS.statut_defaut : "particulier");
  function sourceTxt(id) { const s = PAPIERS.sources[id]; return s ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.titre)}</a>, ${dateFr(s.date)}${s.officielle === false ? " (source non officielle)" : ""}` : ""; }
  function demarcheHtml(d, coche) {
    const meta = [d.delai && `Délai : ${esc(d.delai)}`, d.cout && `Coût : ${esc(d.cout)}`].filter(Boolean).join(" · ");
    const marques = (d.en_retard ? `<span class="pp-r">Oubliée</span>` : "") + (d.verifie ? "" : `<span class="pp-nv">Non vérifié</span>`) + (d.conseil ? `<span class="pp-age">Conseil</span>` : "")
      + (d.pro ? `<span class="pp-pro">Voir un pro : ${esc(d.pro)}</span>` : "")
      + (d.collection === true ? `<span class="pp-age">30 ans et plus</span>` : d.collection === false ? `<span class="pp-age">Moins de 30 ans</span>` : "");
    const tete = coche ? `<label class="pp-coche"><input type="checkbox" data-papier="${esc(d.id)}"${d.fait ? " checked" : ""}><b>${esc(d.titre)}</b></label>` : `<b>${esc(d.titre)}</b>`;
    return `<li class="pp${d.fait ? " pp-fait" : ""}">${tete}<div class="pp-marques">${marques}</div><p>${esc(d.detail || d.texte)}</p>${meta ? `<p class="note">${meta}</p>` : ""}${d.source ? `<p class="pp-src">Source : ${sourceTxt(d.source)}${d.voir ? ` ; voir aussi ${sourceTxt(d.voir)}` : ""}</p>` : ""}</li>`;
  }
  function papiersFiche(v) {
    const r = Gestion.papiers(v, PAPIERS, statut(), aujourdhui());
    if (!r.total) return "";
    const avis = (r.origine ? "" : `<p class="note">Pays d'achat « ${esc(v.pays || "non renseigné")} » non reconnu : toutes les démarches s'affichent. Choisis le pays plus haut.</p>`)
      + (r.collection === null ? `<p class="note">Année inconnue : les démarches « 30 ans et plus » et « moins de 30 ans » s'affichent toutes. Renseigne l'année plus haut.</p>` : "");
    const groupes = r.groupes.map(g => `<details class="pp-groupe"${g.items.some(d => d.courante || d.en_retard) ? " open" : ""}><summary>${esc(g.nom)}<small>${g.items.filter(d => d.fait).length} sur ${g.items.length}</small></summary><ul class="pp-liste">${g.items.map(d => demarcheHtml(d, true)).join("")}</ul></details>`).join("");
    return `<h3 id="papiers-fiche">Papiers et démarches<small>${r.faites} sur ${r.total} faites · ${esc(STAT[statut()])}</small></h3>${avis}
      ${r.maintenant.length ? `<p class="pp-maintenant">${Gestion.pluriel(r.maintenant.length, "démarche")} à faire maintenant${r.maintenant.some(d => d.en_retard) ? `, dont ${Gestion.pluriel(r.maintenant.filter(d => d.en_retard).length, "oubliée")} d'une étape passée` : ""}.</p>` : ""}
      ${groupes}<p class="note">Pas un conseil juridique : ce qui porte « Voir un pro » se règle avec lui avant d'agir. <a href="#r5" data-act="voir-papiers">Toutes les règles et leurs sources</a>.</p>`;
  }
  function rendrePapiers() {
    const st = statut(), o = vuePapiers.origine;
    const choix = (grp, k, nom, actif) => `<button type="button" class="pp-choix" data-act="pp-${grp}" data-val="${k}" aria-pressed="${actif}">${esc(nom)}</button>`;
    const L = PAPIERS.demarches.filter(d => d.origines.includes(o) && (!d.statut || d.statut === st));
    const etapes = Object.entries(PAPIERS.etapes).map(([e, nom]) => { const I = L.filter(d => d.etape === e);
      return I.length ? `<div class="pp-etape"><h3>${esc(nom)}</h3><ul class="pp-liste">${I.map(d => demarcheHtml(d, false)).join("")}</ul></div>` : ""; }).join("");
    const regles = Object.entries(PAPIERS.themes).map(([t, nom]) => { const R = PAPIERS.regles.filter(r => r.theme === t);
      return R.length ? `<div class="pp-theme"><h4>${esc(nom)}</h4><ul class="pp-liste">${R.map(r => demarcheHtml(r, false)).join("")}</ul></div>` : ""; }).join("");
    $("#papiers").innerHTML = `<p class="pp-avert">${esc(PAPIERS.avertissement)}</p>
      <div class="pp-barre" role="group" aria-label="Nous achetons en tant que"><span class="eti">Nous sommes</span>${Object.entries(STAT).map(([k, n]) => choix("statut", k, n, k === st)).join("")}</div>
      <div class="pp-barre" role="group" aria-label="Pays d'achat"><span class="eti">Achat</span>${Object.entries(ORIG).map(([k, n]) => choix("origine", k, n, k === o)).join("")}</div>
      <div class="pp-cols">${etapes}</div>
      <h3 class="pp-titre-regles">Les règles à connaître</h3><div class="pp-regles">${regles}</div>
      <p class="note">Règles lues le ${dateFr(PAPIERS.maj)}. Le statut choisi vaut aussi pour la liste de chaque fiche. Une règle manque ou a changé : elle se corrige dans data/papiers.json, avec sa source.</p>`;
  }

  function rendreFiche() {
    const v = trouver(ouverte), d = $("#fiche");
    if (!v) { if (d.open) d.close(); return; }
    const haut = d.open ? d.scrollTop : 0, suite = Gestion.etapeSuivante(v.etape);
    if (d.contains(TOAST)) document.body.appendChild(TOAST);   // le message survit au redessin de la fiche
    const champ = (lib, nom, val, type, extra) => `<label>${lib}<input type="${type || "text"}" data-champ="${nom}" value="${esc(val || (type === "number" ? "" : ""))}" ${extra || ""}></label>`;
    const nb = (lib, nom, val) => champ(lib, nom, val || "", "number", 'min="0" step="1" inputmode="decimal"');
    d.innerHTML = `<form method="dialog" class="tetefiche"><h2>${esc(v.titre)}</h2><button class="fermer" aria-label="Fermer la fiche">Fermer</button></form>
     <p class="passer"><span class="etiq">${esc(NOM[v.etape])}</span>${suite ? `<button class="btn" data-act="passer" data-etape="${suite}">Passer à « ${esc(NOM[suite])} »</button>` : v.etape === "en-vente" ? `<a class="btn sec" href="#vente-fiche" style="display:inline-flex;align-items:center;text-decoration:none">Saisir la vente</a>` : ""}${v.url ? `<a href="${esc(v.url)}" target="_blank" rel="noopener">Voir l'annonce</a>` : ""}</p>
     <div class="grille">
      <label>Étape${v.vente ? " (vendue : annule la vente pour la changer)" : ""}<select data-champ="etape"${v.vente ? " disabled" : ""}>${options(Gestion.ETAPES, v.etape)}</select></label>
      <label>Responsable<select data-champ="responsable">${options(Gestion.ASSOCIES, v.responsable, "Personne")}</select></label>
      ${champ("Prochaine action", "action", v.action, "text", 'maxlength="200" placeholder="Appeler le vendeur"')}
      ${champ("Pour le", "echeance", v.echeance, "date")}
      <label>Pays d'achat<select data-champ="pays">${options(Object.entries(PAYS), v.pays, "Autre ou inconnu")}</select></label>
      ${champ("Année", "annee", v.annee || "", "number", 'min="1900" max="2100" step="1" inputmode="numeric" placeholder="1991"')}
     </div>
     <h3>Bilan</h3><dl class="bilan" id="bilan">${bilanFiche(v)}</dl>
     ${papiersFiche(v)}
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
     <h3 id="vente-fiche">Vente</h3>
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
    if (!d.open) d.showModal(); else d.scrollTop = haut;
    if (!TOAST.hidden) d.appendChild(TOAST);
  }

  function ajouter(o, titre, main) {
    main = main || {};
    const v = Gestion.nettoyer({ id: uid(), titre: o ? o.titre : titre, modele: o ? o.modele : "", pays: o ? o.pays : "", source: o ? "annonce Vroum" : "saisie à la main", url: o ? o.url : main.url || "", annee: o ? o.annee : 0,
      etape: "reperee", responsable: etat.moi, estime: o ? { achat: o.prix_eur, cout: o.cout, revente: o.revente, travaux: o.travaux } : { achat: Math.max(parseFloat(main.prix) || 0, 0) }, cree: aujourdhui(), depuis: aujourdhui() });
    etat.voitures.push(v); sauver(v); ouverte = v.id; message = ""; rendreFond(); rendreFiche();
    toast(`« ${v.titre} » ajoutée au suivi, étape Repérée.`);
  }
  const offresListe = filtre => { const mots = filtre.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").split(/\s+/).filter(Boolean);
    const L = OFFRES.filter(o => { const t = `${o.titre} ${o.modele} ${o.pays}`.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); return mots.every(m => t.includes(m)); });
    return options(L.map(o => [o.id, `${o.titre} · ${eur(o.prix_eur)}`]), mots.length && L.length ? L[0].id : "", L.length ? `Choisir une annonce (${L.length})` : "Aucune annonce ne correspond"); };
  function ouvrirNouvelle() { $("#filtre-offres").value = ""; $("#choix").innerHTML = offresListe(""); $("#nouvelle").showModal(); if (!TOAST.hidden) $("#nouvelle").appendChild(TOAST); $("#filtre-offres").focus(); }

  document.addEventListener("click", ev => {
    const b = ev.target.closest("[data-act]"); if (!b) return;
    const act = b.dataset.act, v = trouver(ouverte);
    if (act === "ouvrir") { ouverte = b.dataset.id; rendreFiche(); }
    else if (act === "periode") { periode = +b.dataset.mois; document.querySelectorAll('[data-act="periode"]').forEach(x => x.setAttribute("aria-pressed", x === b)); rendreTresorerie(); }
    else if (act === "voir-etape") { const c = document.getElementById("etape-" + b.dataset.etape); if (c) { c.scrollIntoView({ behavior: calme() ? "auto" : "smooth", block: "center" }); c.classList.remove("eclair"); void c.offsetWidth; c.classList.add("eclair"); } }
    else if (act === "suivre-vedette") { const o = OFFRES.find(x => x.id === b.dataset.id); if (o) ajouter(o, ""); }
    else if (act === "nouvelle") ouvrirNouvelle();
    else if (act === "pp-statut") { etat.statut = b.dataset.val; sauver(); rendrePapiers(); if (v) rendreFiche(); }
    else if (act === "pp-origine") { vuePapiers.origine = b.dataset.val; rendrePapiers(); }
    else if (act === "voir-papiers") { const f = $("#fiche"); if (f.open) f.close(); }
    else if (act === "defaire") { if (TOAST.defaire) TOAST.defaire(); }
    else if (act === "effacer-filtres") { vue = Object.assign(vue, { q: "", qui: "", retard: false, actives: false }); garderVue(); rendreListe(); }
    else if (act === "toutes-taches") { tachesToutes = !tachesToutes; rendreListe(); }
    else if (act === "fait") { const w = trouver(b.dataset.id); if (w) annulable(`Fait : « ${w.action} ». Noté dans le journal.`, () => { w.journal.push({ date: aujourdhui(), auteur: etat.moi, texte: "Fait : " + w.action }); w.action = ""; w.echeance = ""; w.maj = new Date().toISOString(); }); }
    else if (act === "passer" && v) annulable(`« ${v.titre} » passe à l'étape ${NOM[b.dataset.etape]}.`, () => { v.etape = b.dataset.etape; v.depuis = aujourdhui(); v.maj = new Date().toISOString(); });
    else if (act === "oter-depense" && v) {
      const x = v.depenses.find(x => x.id === b.dataset.dep);
      annulable(`Dépense de ${eur(x ? x.montant : 0)} retirée.`, () => { v.depenses = v.depenses.filter(x => x.id !== b.dataset.dep); v.retires = [...(v.retires || []), b.dataset.dep]; v.maj = new Date().toISOString(); });
    }
    else if (act === "annuler-vente" && v) { v.vente = null; v.etape = "en-vente"; v.depuis = aujourdhui(); sauver(v); rendreFond(); rendreFiche(); }
    else if (act === "regler") { etat.reglements.push({ id: uid(), date: aujourdhui(), de: b.dataset.de, a: b.dataset.a, montant: parseFloat(b.dataset.montant) || 0 }); sauver(); rendreFond(); }
    else if (act === "oter-reglement") annulable("Versement annulé.", () => { etat.reglements = etat.reglements.filter(r => r.id !== b.dataset.reg); });
    else if (act === "supprimer" && v) {
      annulable(`« ${v.titre} » retirée du suivi, dépenses et journal compris.`, () => { etat.voitures = etat.voitures.filter(x => x.id !== v.id); etat.supprimees[v.id] = new Date().toISOString(); ouverte = null; $("#fiche").close(); });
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
    if (t.id === "qui" || t.id === "tri") { vue[t.id] = t.value; garderVue(); rendreListe(); return; }
    if (t.id === "moi") { etat.moi = t.value; sauver(); rendreSalut(); return; }
    if (t.id === "fichier" && t.files[0]) {
      t.files[0].text().then(txt => {
        const recu = JSON.parse(txt);
        if (!recu || recu.vroum_gestion !== 1 || !Array.isArray(recu.voitures)) throw new Error("pas un export");
        const r = Gestion.fusionner(etat, recu);
        etat.voitures = r.voitures; etat.supprimees = r.supprimees; etat.reglements = r.reglements; sauver();
        message = `Import terminé : ${Gestion.pluriel(r.ajoutees, "voiture ajoutée", "voitures ajoutées")}, ${Gestion.pluriel(r.mises_a_jour, "complétée")}, ${r.inchangees} déjà à jour${r.rejetees ? `, ${Gestion.pluriel(r.rejetees, "illisible")}` : ""}. Rien de ce que tu avais saisi n'a été retiré.`;
      erreur = false; }).catch(() => { erreur = true; message = "Ce fichier n'est pas un export Vroum lisible. Rien n'a été changé."; }).finally(() => { t.value = ""; rendreFond(); });
      return;
    }
    if (t.dataset.papier) { const w = trouver(ouverte); if (!w) return;
      w.papiers = Object.assign({}, w.papiers); if (t.checked) w.papiers[t.dataset.papier] = aujourdhui(); else delete w.papiers[t.dataset.papier];
      sauver(w); rendreFiche(); return; }
    const v = trouver(ouverte), nom = t.dataset.champ; if (!v || !nom) return;
    if (nom === "annee" || nom === "pays") { v[nom] = nom === "annee" ? Math.max(Math.round(parseFloat(t.value) || 0), 0) : t.value; sauver(v); rendreFiche(); return; }
    if (nom.startsWith("estime.")) v.estime[nom.slice(7)] = Math.max(parseFloat(t.value) || 0, 0);
    else { if (nom === "etape" && v.etape !== t.value) v.depuis = aujourdhui(); v[nom] = t.value; }
    sauver(v); rendreFond(); $("#bilan").innerHTML = bilanFiche(v);
  });
  document.addEventListener("submit", ev => {
    const f = ev.target, type = f.dataset.form; if (!type) return;
    ev.preventDefault();
    const D = Object.fromEntries(new FormData(f));
    if (type === "nouvelle") {
      const o = D.titre.trim() ? null : OFFRES.find(x => x.id === D.offre);
      if (!o && !D.titre.trim()) { toast("Choisis une annonce ou écris un titre."); ($("#choix").options.length > 1 ? $("#choix") : f.titre).focus(); return; }
      $("#nouvelle").close(); f.reset(); ajouter(o, D.titre.trim(), { prix: D.prix, url: /^https?:\/\//.test(D.url || "") ? D.url : "" }); return;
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
    toast(type === "depense" ? `Dépense ajoutée : ${eur(parseFloat(D.montant) || 0)} (${D.categorie}).${v.etape === "achetee" && D.categorie === "achat" ? " Voiture passée à Achetée." : ""}` : type === "vente" ? `Vente enregistrée : ${eur(parseFloat(D.prix) || 0)}.` : "Note ajoutée au journal.");
    if (type === "depense") { const m = $('#fiche [data-form="depense"] [name="montant"]'); if (m) m.focus({ preventScroll: true }); }
  });
  // Recherche, filtres, saisie rapide d'une annonce, raccourcis clavier.
  document.addEventListener("input", ev => {
    if (ev.target.id === "q") { vue.q = ev.target.value; rendreListe(); }
    else if (ev.target.id === "filtre-offres") $("#choix").innerHTML = offresListe(ev.target.value);
  });
  document.addEventListener("click", ev => { const b = ev.target.closest("[data-filtre]"); if (!b) return; vue[b.dataset.filtre] = !vue[b.dataset.filtre]; garderVue(); rendreListe(); });
  document.addEventListener("keydown", ev => {
    const t = ev.target, saisie = /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable;
    if (t.id === "q" && ev.key === "Escape" && t.value) { ev.preventDefault(); t.value = ""; vue.q = ""; rendreListe(); return; }
    if (t.id === "filtre-offres" && ev.key === "Enter") { ev.preventDefault(); t.form.requestSubmit(); return; }
    if (saisie || ev.ctrlKey || ev.metaKey || ev.altKey || document.querySelector("dialog[open]")) return;
    if (ev.key === "n" || ev.key === "N") { ev.preventDefault(); ouvrirNouvelle(); }
    else if (ev.key === "/") { ev.preventDefault(); $("#q").focus(); $("#q").scrollIntoView({ block: "center", behavior: calme() ? "auto" : "smooth" }); }
    else if (ev.key === "?") toast("Raccourcis : N suivre une voiture · / chercher · Échap fermer ou effacer la recherche.");
  });
  $("#fiche").addEventListener("close", () => { ouverte = null; document.body.appendChild(TOAST); });
  $("#nouvelle").addEventListener("close", () => document.body.appendChild(TOAST));
  rendreVedettes();
  rendreFond();
  rendrePapiers();
  // Lien « Suivre » de la page À appeler : gestion.html#suivre=<id de l'annonce> ouvre sa fiche (ajoutée si elle n'est pas suivie).
  function suivreDepuisLien() {
  const lienSuivre = decodeURIComponent((location.hash.match(/^#suivre=(.+)$/) || [])[1] || "");
  if (lienSuivre) {
    history.replaceState(null, "", location.pathname + location.search);
    const o = OFFRES.find(x => x.id === lienSuivre), deja = o && etat.voitures.find(v => v.url && v.url === o.url);
    if (deja) { ouverte = deja.id; rendreFiche(); toast(`« ${deja.titre} » est déjà suivie : voici sa fiche.`); }
    else if (o) ajouter(o, "");
    else toast("Cette annonce n'est plus dans le relevé.");
  }
  }
  suivreDepuisLien(); window.addEventListener("hashchange", suivreDepuisLien);
  // Sommaire collant : la rubrique à l'écran est soulignée.
  if ("IntersectionObserver" in window) {
    const liens = [...document.querySelectorAll(".sommaire a")];
    const io = new IntersectionObserver(E => { for (const e of E) if (e.isIntersecting) liens.forEach(a => a.classList.toggle("ici", a.getAttribute("href") === "#" + e.target.querySelector("[id^=r]").id)); }, { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll("main > section").forEach(x => io.observe(x));
    // Règles Apple (#128) : le bouton flottant « + » ne cache pas le salut, qui a déjà « Suivre une voiture ».
    const salut = $("#salut");
    if (salut) new IntersectionObserver(E => document.body.classList.toggle("salut-visible", E[0].isIntersecting)).observe(salut);
  }
})();
