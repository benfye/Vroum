/* Barre « Chercher et trier » de la page À appeler (issues #111 et suivantes).
 * Tout reste dans ce navigateur (localStorage) : rien n'est envoyé ni enregistré ailleurs.
 * `ecarts` applique la même règle que vroum_lib/preferences.py, testée contre elle par tests/test_preferences.py. */
(function (racine) {
  "use strict";
  const CLE = "vroum.appeler.filtres";
  const SUIVI = "vroum-gestion-v1";
  const NOM = { reperee: "Repérée", contactee: "Contactée", vue: "Vue", achetee: "Achetée", transport: "En transport", papiers: "En papiers",
    travaux: "En travaux", "en-vente": "En vente", vendue: "Vendue", abandonnee: "Abandonnée" };

  function ecarts(a, p, possibles) {
    const r = [];
    if (a.prix_eur != null && a.prix_eur > p.budget_max_eur) r.push("prix");
    if (a.annee && !(p.annee_min <= a.annee && a.annee <= p.annee_max)) r.push("annee");
    if (a.pays in possibles && p.pays.indexOf(a.pays) < 0) r.push("pays");
    if (p.modeles.length && a.modele_id && p.modeles.indexOf(a.modele_id) < 0) r.push("modele");
    if (a.km && p.km_max != null && a.km > p.km_max) r.push("km");
    if (a.marge != null && p.marge_min_eur != null && a.marge < p.marge_min_eur) r.push("marge");
    return r;
  }

  function nombre(v) {
    if (v === "" || v == null) return null;
    const n = Math.round(Number(String(v).replace(/[\s  ]/g, "").replace(",", ".")));
    return Number.isFinite(n) ? n : null;
  }

  const plat = s => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const pl = (k, un, plusieurs) => `${k} ${k >= 2 ? plusieurs : un}`;

  function installer(doc, base, possibles) {
    const $ = id => doc.getElementById(id);
    const q = $("q");
    if (!q) return;
    const items = Array.from(doc.querySelectorAll("[data-prefs]"));
    items.forEach((el, i) => { el.dataset.rang = i; });

    // Repère « déjà suivie » : lit le suivi de Gestion gardé dans ce navigateur.
    const suivies = new Map();
    try { for (const v of (JSON.parse(racine.localStorage.getItem(SUIVI) || "{}").voitures || [])) if (v.url) suivies.set(v.url, v.etape); } catch (e) { /* pas de suivi */ }
    for (const el of items) {
      const etape = suivies.get(el.dataset.url);
      if (!el.dataset.url || etape === undefined) continue;
      el.dataset.suivie = "1";
      const d = el.querySelector(".deja"), s = el.querySelector(".suivre");
      if (d) { d.hidden = false; d.textContent = "Déjà suivie · " + (NOM[etape] || etape); }
      if (s) s.textContent = "Ouvrir sa fiche";
    }

    const champs = { budget: $("f-budget"), pays: $("f-pays"), tri: $("f-tri"), anMin: $("f-annee-min"), anMax: $("f-annee-max"),
      km: $("f-km"), marge: $("f-marge"), suivies: $("f-suivies") };
    function lire() {
      return { q: q.value, budget: champs.budget.value, pays: champs.pays.value, tri: champs.tri.value, anMin: champs.anMin.value,
        anMax: champs.anMax.value, km: champs.km.value, marge: champs.marge.value, suivies: champs.suivies.checked };
    }
    function remplir(v) {
      q.value = v.q || "";
      for (const k of ["budget", "pays", "tri", "anMin", "anMax", "km", "marge"]) {
        if (v[k] == null) continue;
        champs[k].value = v[k];
        if (champs[k].tagName === "SELECT" && champs[k].selectedIndex < 0) champs[k].selectedIndex = 0;  // option disparue
      }
      champs.suivies.checked = !!v.suivies;
    }
    try { remplir(JSON.parse(racine.localStorage.getItem(CLE)) || {}); } catch (e) { /* réglage illisible : valeurs de départ */ }

    function appliquer() {
      const v = lire();
      try { racine.localStorage.setItem(CLE, JSON.stringify(v)); } catch (e) { /* navigation privée */ }
      const p = { budget_max_eur: nombre(v.budget) || base.budget_max_eur, annee_min: nombre(v.anMin) || base.annee_min,
        annee_max: nombre(v.anMax) || base.annee_max, km_max: nombre(v.km), marge_min_eur: nombre(v.marge),
        pays: Object.keys(possibles), modeles: [] };
      const mots = plat(v.q).split(/\s+/).filter(Boolean);
      let vus = 0, total = 0;
      for (const el of items) {
        const a = JSON.parse(el.dataset.prefs);
        const cache = ecarts(a, p, possibles).length > 0 || (v.pays && a.pays !== v.pays) ||
          !mots.every(m => plat(el.dataset.texte).includes(m)) || (v.suivies && el.dataset.suivie === "1");
        el.hidden = !!cache;
        if (el.tagName === "ARTICLE") { total++; if (!cache) vus++; }
      }
      // Tri dans chaque liste de cartes ; « priorité » rend l'ordre de la page.
      const cle = { marge: el => -JSON.parse(el.dataset.prefs).marge, prix: el => JSON.parse(el.dataset.prefs).prix_eur }[v.tri];
      doc.querySelectorAll(".liste").forEach(liste => {
        const cartes = Array.from(liste.children).filter(el => el.dataset.prefs);
        cartes.sort((x, y) => (cle ? cle(x) - cle(y) : 0) || x.dataset.rang - y.dataset.rang).forEach(el => liste.appendChild(el));
      });
      const plus = [v.anMin, v.anMax, v.km, v.marge].filter(x => x !== "").length + (v.suivies ? 1 : 0);
      $("f-actifs").textContent = plus ? String(plus) : "";
      const actif = mots.length || v.pays || plus || champs.budget.selectedIndex > 0;
      $("compte").textContent = (actif ? `${vus} sur ${pl(total, "fiche", "fiches")}` : pl(total, "fiche détaillée", "fiches détaillées")) +
        (suivies.size ? " · " + pl(items.filter(el => el.dataset.suivie && el.tagName === "ARTICLE").length, "déjà suivie", "déjà suivies") : "");
      $("vide-filtre").hidden = !actif || vus > 0;
    }
    function effacer() {
      q.value = ""; champs.budget.selectedIndex = 0; champs.pays.value = ""; champs.tri.value = "";
      for (const k of ["anMin", "anMax", "km", "marge"]) champs[k].value = "";
      champs.suivies.checked = false;
      appliquer();
    }
    doc.querySelector(".filtres").addEventListener("input", appliquer);
    doc.querySelector(".filtres").addEventListener("change", appliquer);
    $("f-raz").addEventListener("click", effacer);
    $("tout-afficher").addEventListener("click", effacer);
    q.addEventListener("keydown", ev => { if (ev.key === "Escape" && q.value) { q.value = ""; appliquer(); } });
    doc.addEventListener("keydown", ev => { if (ev.key === "/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) { ev.preventDefault(); q.focus(); } });
    appliquer();
    if ($("f-actifs").textContent) $("f-plus").open = true;  // filtres repliés en cours : on les montre
  }

  const Prefs = { ecarts: ecarts, installer: installer, nombre: nombre };
  if (typeof module !== "undefined" && module.exports) module.exports = Prefs; else racine.Prefs = Prefs;
})(typeof window !== "undefined" ? window : this);
