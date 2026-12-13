/* Mouvement (#185) : quatre micro-animations du tableau de bord, même dessin, seul le mouvement change.
   - Ressorts : boutons et cartes reviennent en place avec un léger rebond (courbe calculée par ressort()).
   - Indicateur qui glisse : la pastille « 6 mois / 12 mois » et le trait du sommaire passent d'un choix à l'autre.
   - Chiffres qui comptent : à la première vue, de 0 à la valeur ; quand un chiffre change (dépense, vente), de l'ancienne à la nouvelle.
   - Fiche qui s'ouvre depuis la voiture touchée, sans déformer son contenu.
   Rien ne bouge si l'appareil a demandé moins d'animation. Calculs purs testés par tests/mouvement_test.js. */
const Mouvement = (() => {
  // Nombre affiché seul avec son signe et son unité : « +2 300 € », « −1 300 € », « 30 jours », « 12 ». Pas « 205 GTI » ni une année.
  const MOTIF = /^(\s*[+\-\u2212]?\s*)(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(,\d+)?(\s*(?:€|%|jours?|j|\/100)?\s*)$/;
  function lireNombre(texte) {
    const m = MOTIF.exec(texte || "");
    if (!m) return null;
    const sep = (m[2].match(/[ \u00a0\u202f]/) || ["\u00a0"])[0], entier = m[2].replace(/\D/g, "");
    if (/^\d{4}$/.test(m[2]) && +entier >= 1900 && +entier <= 2100) return null;   // une année, pas un montant
    const dec = m[3] ? m[3].length - 1 : 0, moins = /[\-\u2212]/.test(m[1]);
    const valeur = (moins ? -1 : 1) * parseFloat(entier + (m[3] ? "." + m[3].slice(1) : ""));
    return { avant: m[1], valeur, dec, sep, apres: m[4], signe: moins ? (m[1].includes("-") ? "-" : "\u2212") : "" };
  }
  // Écrit une valeur intermédiaire dans le même habit que l'original (séparateur, décimales, signe, unité).
  function ecrireNombre(p, v) {
    const neg = v < 0, a = Math.abs(v), fixe = a.toFixed(p.dec), [e, d] = fixe.split(".");
    const groupes = e.replace(/\B(?=(\d{3})+(?!\d))/g, p.sep);
    const signe = neg ? (p.signe || "\u2212") : (p.avant.includes("+") ? "+" : "");
    const avant = /[+\-\u2212]/.test(p.avant) ? p.avant.replace(/[+\-\u2212]/, signe) : signe + p.avant;
    return avant + groupes + (d ? "," + d : "") + p.apres;
  }
  // Valeur au temps k (0 à 1), freinée à la fin ; arrondie au nombre de décimales affiché.
  function entre(de, a, k, dec) {
    const t = Math.min(1, Math.max(0, k)), f = 1 - Math.pow(1 - t, 3), x = de + (a - de) * f;
    return t >= 1 ? a : +x.toFixed(dec || 0);
  }
  // Ressort amorti (masse 1) échantillonné en courbe CSS linear() ; durée jusqu'au repos (écart < 0,1 %).
  function ressort(raideur, amorti, points) {
    const w = Math.sqrt(raideur), z = amorti / (2 * w), n = points || 40;
    const x = t => z < 1 ? 1 - Math.exp(-z * w * t) * (Math.cos(w * Math.sqrt(1 - z * z) * t) + z / Math.sqrt(1 - z * z) * Math.sin(w * Math.sqrt(1 - z * z) * t))
      : 1 - Math.exp(-w * t) * (1 + w * t);
    let fin = z < 1 ? Math.log(1000) / (z * w) : 0.1;   // sous-amorti : l'enveloppe des oscillations passe sous 0,1 %
    if (z >= 1) while (fin < 4 && 1 - x(fin) > 0.001) fin += 0.01;
    fin = Math.min(fin, 4);
    const valeurs = Array.from({ length: n + 1 }, (_, i) => i === n ? 1 : +x(fin * i / n).toFixed(4));
    return { valeurs, duree: Math.round(fin * 1000), css: "linear(" + valeurs.join(", ") + ")" };
  }
  // Fiche qui sort de la carte : décalage du centre et rognage (inset) pour partir de la taille de la carte, sans l'écraser.
  function depuis(src, cible) {
    const r = Math.max(0, (cible.height - src.height) / 2), c = Math.max(0, (cible.width - src.width) / 2);
    return { dx: src.left + src.width / 2 - (cible.left + cible.width / 2), dy: src.top + src.height / 2 - (cible.top + cible.height / 2), haut: r, bas: r, cote: c };
  }

  function demarrer() {
    const mm = q => window.matchMedia && matchMedia(q).matches;
    if (mm("(prefers-reduced-motion: reduce)")) return;
    const racine = document.documentElement;
    racine.classList.add("mouvement");
    const R = ressort(170, 14), lin = window.CSS && CSS.supports && CSS.supports("transition-timing-function", "linear(0, 1)");
    const courbe = lin ? R.css : "cubic-bezier(.34,1.56,.64,1)";
    if (lin) racine.style.setProperty("--ressort", R.css);
    racine.style.setProperty("--ressort-duree", R.duree + "ms");

    // --- Indicateur qui glisse
    const GLISSEURS = [[".segments", "button", "[aria-pressed=true]"], [".sommaire", "a", ".ici"]];
    function poser(box) {
      const [, item, actif] = GLISSEURS.find(([s]) => box.matches(s)), on = box.querySelector(":scope > " + item + actif), g = box.querySelector(":scope > .glisse");
      if (!on) { g.style.opacity = 0; return; }
      const cache = g.style.opacity === "0";   // il réapparaît : se poser sans glisser depuis le bord
      if (cache) g.classList.remove("pret");
      g.style.opacity = 1;
      g.style.setProperty("--gx", on.offsetLeft + "px"); g.style.setProperty("--gy", on.offsetTop + "px");
      g.style.setProperty("--gw", on.offsetWidth + "px"); g.style.setProperty("--gh", on.offsetHeight + "px");
      if (cache) { void g.offsetWidth; g.classList.add("pret"); }
    }
    function equiper(box) {
      if (box.querySelector(":scope > .glisse")) return;
      const g = document.createElement("i"); g.className = "glisse"; g.setAttribute("aria-hidden", "true"); box.prepend(g);
      poser(box); requestAnimationFrame(() => requestAnimationFrame(() => g.classList.add("pret")));   // pas de glissade à l'arrivée
      new MutationObserver(() => poser(box)).observe(box, { subtree: true, attributes: true, attributeFilter: ["aria-pressed", "class"] });
      if (window.ResizeObserver) new ResizeObserver(() => poser(box)).observe(box);
    }

    // --- Chiffres qui comptent
    const CHIFFRES = "[data-compte], #meilleure .gros, .anneau .centre b, .bilan dd";   // pas #acheteur .gros : un modèle (« 911 »)
    const vus = new Map(), enCours = new WeakMap();
    const texteDe = el => el.firstChild && el.firstChild.nodeType === 3 ? el.firstChild : null;
    function cle(el) {
      const ids = []; for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) if (p.id) ids.unshift(p.id + (p.dataset.voiture ? ":" + p.dataset.voiture : ""));
      const voisin = s => s && s.textContent.trim() ? s.textContent.trim().slice(0, 40) : "";
      return ids.join(">") + "|" + (el.matches(".gros") ? "gros" : voisin(el.previousElementSibling) || voisin(el.nextElementSibling));
    }
    function compter(el) {
      const t = texteDe(el), p = t && lireNombre(t.data);
      if (!p) return;
      const k = cle(el), de = vus.has(k) ? vus.get(k) : 0, fin = t.data;
      vus.set(k, p.valeur);
      if (de === p.valeur) return;
      const t0 = performance.now(), duree = 700, jeton = {};
      enCours.set(el, jeton);
      const pas = now => {
        if (enCours.get(el) !== jeton) return;
        const kk = (now - t0) / duree;
        t.data = kk >= 1 ? fin : ecrireNombre(p, entre(de, p.valeur, kk, p.dec));
        if (kk < 1) requestAnimationFrame(pas);
      };
      requestAnimationFrame(pas);
    }
    const io = "IntersectionObserver" in window ? new IntersectionObserver(E => { for (const e of E) if (e.isIntersecting) { io.unobserve(e.target); compter(e.target); } }) : null;
    const guetter = el => io ? io.observe(el) : compter(el);

    // --- Fiche qui s'ouvre depuis la carte touchée
    let source = null;
    document.addEventListener("click", ev => {
      const c = ev.target.closest && ev.target.closest(".voiture, .taches button, .carte, .tuile, a.rapide, button.rapide");
      source = c ? { rect: c.getBoundingClientRect(), quand: performance.now() } : null;
    }, true);
    function deployer(d) {
      for (const k of [...vus.keys()]) if (k.startsWith(d.id + ">") || k.startsWith(d.id + ":") || k.startsWith(d.id + "|")) vus.delete(k);   // une autre voiture : chiffres repartent de 0
      if (!source || performance.now() - source.quand > 800 || !d.animate) return;
      const s = source.rect; source = null;
      d.classList.add("depuis");   // avant de mesurer (sinon l'animation CSS « page » décale la fiche) ; reste jusqu'à la fermeture
      const g = depuis(s, d.getBoundingClientRect());
      d.animate([
        { transform: `translate(${g.dx}px, ${g.dy}px)`, clipPath: `inset(${g.haut}px ${g.cote}px ${g.bas}px)`, opacity: .6 },
        { transform: "none", clipPath: "inset(-16px)", opacity: 1 }], { duration: Math.min(R.duree, 650), easing: courbe });
    }

    // --- Tout ce qui apparaît (rendus de gestion_ui.js) passe par ici
    const balayer = n => {
      if (n.nodeType !== 1) return;
      for (const [s] of GLISSEURS) { if (n.matches(s)) equiper(n); n.querySelectorAll(s).forEach(equiper); }
      if (n.matches(CHIFFRES)) guetter(n);
      n.querySelectorAll(CHIFFRES).forEach(guetter);
    };
    balayer(document.body);
    new MutationObserver(M => {
      for (const m of M) if (m.type === "attributes" && m.target.tagName === "DIALOG") { if (m.target.open) deployer(m.target); else m.target.classList.remove("depuis"); }
      for (const m of M) if (m.type === "childList") m.addedNodes.forEach(balayer);
    }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["open"] });
  }

  return { lireNombre, ecrireNombre, entre, ressort, depuis, demarrer };
})();
if (typeof module !== "undefined") module.exports = Mouvement; else Mouvement.demarrer();
