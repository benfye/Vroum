/* Menu repliable sur téléphone (audit du 11/12/2026, point 10), commun aux pages du site.
   Le script ajoute un bouton « Menu » et la classe repli : sans script, les onglets restent tous visibles. */
(() => {
  const n = document.querySelector("nav.onglets");
  if (!n) return;
  const b = document.createElement("button");
  b.type = "button"; b.className = "menu-b"; b.textContent = "Menu"; b.setAttribute("aria-expanded", "false");
  const fermer = () => { n.classList.remove("ouvert"); b.setAttribute("aria-expanded", "false"); };
  b.addEventListener("click", e => { e.stopPropagation(); b.setAttribute("aria-expanded", n.classList.toggle("ouvert")); });
  n.addEventListener("click", e => { if (e.target.closest("a,[role=tab]")) fermer(); });
  n.appendChild(b); n.classList.add("repli");
})();
