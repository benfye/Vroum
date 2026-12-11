/* Préférences de recherche dans le navigateur (issue #111).
 * Même règle que vroum_lib/preferences.py `ecarts` : testée contre elle par tests/test_preferences.py.
 * Le réglage enregistré (data/preferences.json) arrive dans la page ; le navigateur garde la version de fye
 * dans localStorage tant qu'il ne revient pas au réglage enregistré. */
(function (racine) {
  "use strict";
  const CLE = "vroum.preferences";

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

  // Pour l'enregistrement : le fichier data/preferences.json tel que la collecte le lit.
  function fichier(p) {
    return JSON.stringify({ budget_max_eur: p.budget_max_eur, annee_min: p.annee_min, annee_max: p.annee_max,
      pays: p.pays, modeles: p.modeles, km_max: p.km_max, marge_min_eur: p.marge_min_eur }, null, 2) + "\n";
  }

  function installer(doc, enregistre, possibles, edition) {
    const f = doc.getElementById("prefs");
    if (!f) return;
    const champ = n => f.elements[n];
    let p = enregistre;
    try { const l = JSON.parse(racine.localStorage.getItem(CLE)); if (l && l.pays) p = Object.assign({}, enregistre, l); } catch (e) { /* réglage local illisible : on prend l'enregistré */ }

    function remplir(v) {
      ["budget_max_eur", "annee_min", "annee_max", "km_max", "marge_min_eur"].forEach(n => { champ(n).value = v[n] == null ? "" : v[n]; });
      f.querySelectorAll("input[name=pays]").forEach(c => { c.checked = v.pays.indexOf(c.value) >= 0; });
      Array.from(champ("modeles").options).forEach(o => { o.selected = v.modeles.indexOf(o.value) >= 0; });
    }
    function lire() {
      const v = {
        budget_max_eur: nombre(champ("budget_max_eur").value) || enregistre.budget_max_eur,
        annee_min: nombre(champ("annee_min").value) || enregistre.annee_min,
        annee_max: nombre(champ("annee_max").value) || enregistre.annee_max,
        km_max: nombre(champ("km_max").value), marge_min_eur: nombre(champ("marge_min_eur").value),
        pays: Array.from(f.querySelectorAll("input[name=pays]:checked")).map(c => c.value),
        modeles: Array.from(champ("modeles").selectedOptions).map(o => o.value),
      };
      if (!v.pays.length) v.pays = enregistre.pays.slice();
      return v;
    }
    function appliquer(v) {
      let vus = 0, total = 0;
      doc.querySelectorAll("[data-prefs]").forEach(el => {
        const a = JSON.parse(el.getAttribute("data-prefs"));
        const cache = ecarts(a, v, possibles).length > 0;
        el.hidden = cache;
        if (el.tagName === "ARTICLE") { total++; if (!cache) vus++; }
      });
      const mod = fichier(v) !== fichier(enregistre);
      doc.getElementById("prefs-bilan").textContent = vus + " annonce" + (vus > 1 ? "s" : "") + " à appeler affichée" + (vus > 1 ? "s" : "") +
        " sur " + total + (mod ? ". Réglage changé dans ce navigateur, pas encore pour la collecte." : ". Réglage enregistré.");
      doc.getElementById("prefs-fichier").value = fichier(v);
    }
    remplir(p);
    appliquer(p);
    f.addEventListener("input", () => { const v = lire(); racine.localStorage.setItem(CLE, JSON.stringify(v)); appliquer(v); });
    f.addEventListener("submit", ev => ev.preventDefault());
    doc.getElementById("prefs-retour").addEventListener("click", () => {
      racine.localStorage.removeItem(CLE); remplir(enregistre); appliquer(enregistre);
    });
    doc.getElementById("prefs-enregistrer").addEventListener("click", () => {
      const texte = doc.getElementById("prefs-fichier");
      texte.select();
      const fin = () => racine.open(edition, "_blank", "noopener");
      if (racine.navigator.clipboard) racine.navigator.clipboard.writeText(texte.value).then(fin, fin); else { doc.execCommand("copy"); fin(); }
    });
  }

  const Prefs = { ecarts: ecarts, fichier: fichier, installer: installer, nombre: nombre };
  if (typeof module !== "undefined" && module.exports) module.exports = Prefs; else racine.Prefs = Prefs;
})(typeof window !== "undefined" ? window : this);
