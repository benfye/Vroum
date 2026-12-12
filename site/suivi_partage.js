/* Suivi partagé de Gestion (issue #173, point 4), pas encore branché dans la page.
   Actif seulement sur l'adresse protégée par Cloudflare Access (fonction /api/suivi) ; ailleurs, rien ne change
   et le suivi reste dans le navigateur. Usage prévu dans gestion_ui.js :
     const r = await SuiviPartage.synchroniser(etat, Gestion.fusionner);  // r.etat = suivi fusionné, r.message
*/
const SuiviPartage = (() => {
  const URL_API = "api/suivi";
  let base = ""; // `modifie` de la dernière version lue sur le serveur

  async function appeler(methode, corps) {
    const r = await fetch(URL_API, { method: methode, credentials: "same-origin", headers: corps ? { "content-type": "application/json" } : {}, body: corps ? JSON.stringify(corps) : undefined });
    let donnees = null;
    try { donnees = await r.json(); } catch (e) { /* page de connexion Access ou 404 : pas d'API ici */ }
    return { statut: r.status, donnees };
  }

  // Lit la version partagée, la fusionne dans `etat`, renvoie le résultat. 2 essais si l'autre écrit en même temps.
  async function synchroniser(etat, fusionner) {
    try {
      let lu = await appeler("GET");
      if (lu.statut !== 200 || !lu.donnees) return { etat, actif: false, message: "" };
      for (let essai = 0; essai < 3; essai++) {
        const distant = lu.donnees.contenu;
        const f = distant ? fusionner(etat, distant) : null;
        const fusion = f ? Object.assign({}, etat, { voitures: f.voitures, supprimees: f.supprimees, reglements: f.reglements }) : etat;
        base = lu.donnees.modifie || "";
        const ecrit = await appeler("PUT", { contenu: fusion, base });
        if (ecrit.statut === 200) { base = ecrit.donnees.modifie; return { etat: fusion, actif: true, message: "Suivi partagé à jour." }; }
        if (ecrit.statut !== 409) return { etat: fusion, actif: true, message: "Suivi partagé : envoi refusé (" + ecrit.statut + ")." };
        lu = ecrit; // 409 : la réponse porte la version actuelle, on refusionne
        etat = fusion;
      }
      return { etat, actif: true, message: "Suivi partagé : trop d'écritures en même temps, réessaie." };
    } catch (e) {
      return { etat, actif: false, message: "" };
    }
  }
  return { synchroniser };
})();
if (typeof module !== "undefined") module.exports = SuiviPartage;
