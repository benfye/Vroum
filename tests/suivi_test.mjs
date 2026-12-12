// Fonction /api/suivi (cloudflare/functions/api/suivi.js) avec une fausse base D1 en mémoire.
// Lancé par tests/test_cloudflare.py (node tests/suivi_test.mjs).
import assert from "node:assert/strict";
import { onRequest } from "../cloudflare/functions/api/suivi.js";
import { createRequire } from "node:module";
const SuiviPartage = createRequire(import.meta.url)("../site/suivi_partage.js");

function fausseD1() {
  const docs = new Map(), hist = [];
  const stmt = (sql) => ({
    args: [], bind(...a) { this.args = a; return this; },
    async first() { assert.match(sql, /^SELECT/); return docs.get(this.args[0]) || null; },
    async run() {
      const [nom, contenu, modifie, par, base] = this.args;
      let changes = 0;
      if (sql.startsWith("INSERT INTO documents")) { if (!docs.has(nom)) { docs.set(nom, { contenu, modifie, par }); changes = 1; } }
      else if (sql.startsWith("UPDATE documents")) { const d = docs.get(nom); if (d && d.modifie === base) { docs.set(nom, { contenu, modifie, par }); changes = 1; } }
      else if (sql.startsWith("INSERT INTO historique")) { hist.push({ nom, contenu, modifie, par }); changes = 1; }
      else if (sql.startsWith("DELETE FROM historique")) while (hist.length > this.args[1]) { hist.shift(); changes++; }
      return { meta: { changes } };
    },
  });
  return { docs, hist, prepare: stmt, async batch(L) { for (const s of L) await s.run(); } };
}
const req = (methode, corps, courriel = "jerem@exemple.fr") => new Request("https://vroum.pages.dev/api/suivi", {
  method: methode, headers: courriel ? { "cf-access-authenticated-user-email": courriel } : {}, body: corps ? JSON.stringify(corps) : undefined });

const env = { SUIVI: fausseD1() };
// Sans identité Access : refusé.
assert.equal((await onRequest({ request: req("GET", null, ""), env })).status, 401);
// Base vide.
let r = await (await onRequest({ request: req("GET"), env })).json();
assert.equal(r.contenu, null);
// Premier envoi.
let e = await onRequest({ request: req("PUT", { contenu: { voitures: [{ id: "a" }] }, base: "" }), env });
assert.equal(e.status, 200);
const v1 = (await e.json()).modifie;
// Envoi sur une version périmée : 409 avec la version actuelle.
e = await onRequest({ request: req("PUT", { contenu: { voitures: [] }, base: "" }, "fye@exemple.fr"), env });
assert.equal(e.status, 409);
assert.deepEqual((await e.json()).contenu.voitures, [{ id: "a" }]);
// Deux envois simultanés sur la même version : un seul passe.
const [p1, p2] = await Promise.all([1, 2].map(i => onRequest({ request: req("PUT", { contenu: { voitures: [{ id: "a" }, { id: "x" + i }] }, base: v1 }), env })));
assert.deepEqual([p1.status, p2.status].sort(), [200, 409]);
const v2 = (await (p1.status === 200 ? p1 : p2).json()).modifie;
// Envoi à jour.
e = await onRequest({ request: req("PUT", { contenu: { voitures: [{ id: "a" }, { id: "b" }] }, base: v2 }, "FYE@exemple.fr"), env });
assert.equal(e.status, 200);
r = await (await onRequest({ request: req("GET"), env })).json();
assert.equal(r.contenu.voitures.length, 2);
assert.equal(r.par, "fye@exemple.fr");
assert.equal(env.SUIVI.hist.length, 3);
// Corps invalide, méthode inconnue, base non liée.
assert.equal((await onRequest({ request: req("PUT", { contenu: { x: 1 } }), env })).status, 400);
assert.equal((await onRequest({ request: req("DELETE"), env })).status, 405);
assert.equal((await onRequest({ request: req("GET"), env: {} })).status, 503);

// Côté navigateur : synchroniser() fusionne la version distante puis l'envoie ; sans API, ne change rien.
const fusionner = (l, d) => { const M = new Map([...l.voitures, ...d.voitures].map(v => [v.id, v])); return { voitures: [...M.values()], supprimees: {}, reglements: [] }; };
globalThis.fetch = async (url, o) => onRequest({ request: req(o.method, o.body ? JSON.parse(o.body) : null), env });
const s = await SuiviPartage.synchroniser({ voitures: [{ id: "c" }], supprimees: {}, reglements: [] }, fusionner);
assert.equal(s.actif, true);
assert.deepEqual(s.etat.voitures.map(v => v.id).sort(), ["a", "b", "c"]);
assert.equal(JSON.parse(env.SUIVI.docs.get("gestion").contenu).voitures.length, 3);
globalThis.fetch = async () => new Response("<html>connexion</html>", { status: 302 });
const hors = await SuiviPartage.synchroniser({ voitures: [{ id: "z" }] }, fusionner);
assert.equal(hors.actif, false);
assert.deepEqual(hors.etat.voitures, [{ id: "z" }]);
console.log("suivi : OK");
