/* Relief (#120) : interactions 3D dans la D.A. magazine, communes à Gestion et À appeler.
   - Inclinaison : une carte suit le pointeur (5° au plus), son ombre noire glisse à l'opposé, un reflet passe dessus,
     comme une page de magazine qu'on soulève.
   - Photo en parallaxe dans sa carte, chiffre vedette et note qui ressortent, fiches qui s'ouvrent comme une page (CSS).
   Seulement avec une souris (pas au doigt) et si l'appareil n'a pas demandé moins d'animation ; sinon rien ne bouge. */
(() => {
  const mm = q => window.matchMedia && matchMedia(q).matches;
  if (mm("(prefers-reduced-motion: reduce)")) return;
  document.documentElement.classList.add("relief");
  const SEL = ".carte, .tuile, .voiture, .etape, .rapide";
  const MAX = 5;
  if (mm("(hover: hover) and (pointer: fine)")) {
    let cible = null, image = 0;
    const poser = (el, x, y) => {
      const r = el.getBoundingClientRect(), px = (x - r.left) / r.width - .5, py = (y - r.top) / r.height - .5;
      const k = Math.min(1, 360 / Math.max(r.width, r.height)) * MAX;   // les grandes cartes s'inclinent moins
      el.style.setProperty("--ry", (px * 2 * k).toFixed(2) + "deg");
      el.style.setProperty("--rx", (-py * 2 * k).toFixed(2) + "deg");
      el.style.setProperty("--gx", ((px + .5) * 100).toFixed(1) + "%");
      el.style.setProperty("--gy", ((py + .5) * 100).toFixed(1) + "%");
      el.style.setProperty("--px", (-px * 10).toFixed(1) + "px");
      el.style.setProperty("--py", (-py * 10).toFixed(1) + "px");
      el.style.setProperty("--sx", (6 - px * 8).toFixed(1) + "px");   // l'ombre glisse du côté opposé au pointeur
      el.style.setProperty("--sy", (6 - py * 8).toFixed(1) + "px");
    };
    const lacher = el => { if (!el) return; el.classList.remove("souleve"); ["--rx", "--ry", "--px", "--py", "--sx", "--sy"].forEach(p => el.style.removeProperty(p)); };
    document.addEventListener("pointermove", ev => {
      if (ev.pointerType !== "mouse") return;
      const c = ev.target.closest ? ev.target.closest(SEL) : null;   // la plus proche : une voiture plutôt que son étape
      if (c !== cible) { lacher(cible); cible = c; if (c) c.classList.add("souleve"); }
      if (!c) return;
      cancelAnimationFrame(image); image = requestAnimationFrame(() => poser(c, ev.clientX, ev.clientY));
    }, { passive: true });
    document.addEventListener("pointerleave", () => { lacher(cible); cible = null; });
    window.addEventListener("blur", () => { lacher(cible); cible = null; });
  }
})();
