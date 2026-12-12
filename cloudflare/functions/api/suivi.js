/* Suivi de Gestion partagé (issue #173, point 4). Fonction Cloudflare Pages, base D1 liée sous le nom SUIVI.
   Joignable seulement derrière Cloudflare Access : sans l'en-tête d'identité qu'Access ajoute, tout est refusé.
   GET  /api/suivi  -> {contenu, modifie, par} (contenu null si rien n'est encore enregistré)
   PUT  /api/suivi  corps {contenu, base} -> enregistre. `base` = `modifie` lu juste avant : si quelqu'un a écrit
        entre-temps, réponse 409 avec la version actuelle ; le navigateur fusionne (Gestion.fusionner) et renvoie. */
const NOM = "gestion";
const TAILLE_MAX = 2_000_000; // octets : le suivi de deux associés tient très largement dedans
const GARDER = 50;            // versions gardées dans l'historique

const json = (corps, statut = 200) =>
  new Response(JSON.stringify(corps), { status: statut, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

function qui(request) {
  return (request.headers.get("cf-access-authenticated-user-email") || "").trim().toLowerCase();
}

async function lire(db) {
  return (await db.prepare("SELECT contenu, modifie, par FROM documents WHERE nom = ?").bind(NOM).first()) || null;
}

export async function onRequest({ request, env }) {
  const par = qui(request);
  if (!par) return json({ erreur: "Accès réservé : passer par la connexion Cloudflare Access." }, 401);
  if (!env.SUIVI) return json({ erreur: "Base D1 non liée (nom attendu : SUIVI)." }, 503);
  const db = env.SUIVI;

  if (request.method === "GET") {
    const l = await lire(db);
    return json(l ? { contenu: JSON.parse(l.contenu), modifie: l.modifie, par: l.par } : { contenu: null, modifie: "", par: "" });
  }
  if (request.method !== "PUT") return json({ erreur: "Méthode non prise en charge." }, 405);

  const texte = await request.text();
  if (new TextEncoder().encode(texte).length > TAILLE_MAX) return json({ erreur: "Suivi trop gros." }, 413);
  let corps;
  try { corps = JSON.parse(texte); } catch (e) { return json({ erreur: "JSON illisible." }, 400); }
  const contenu = corps && corps.contenu;
  if (!contenu || typeof contenu !== "object" || !Array.isArray(contenu.voitures)) return json({ erreur: "Suivi attendu : {contenu: {voitures: [...]}}." }, 400);

  // Écriture conditionnelle (atomique) : n'aboutit que si personne n'a écrit depuis `base`.
  const base = typeof corps.base === "string" ? corps.base : "";
  const modifie = new Date().toISOString() + "~" + Math.random().toString(36).slice(2, 8); // unique même dans la même milliseconde
  const s = JSON.stringify(contenu);
  const ecrit = base
    ? await db.prepare("UPDATE documents SET contenu = ?2, modifie = ?3, par = ?4 WHERE nom = ?1 AND modifie = ?5").bind(NOM, s, modifie, par, base).run()
    : await db.prepare("INSERT INTO documents (nom, contenu, modifie, par) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(nom) DO NOTHING").bind(NOM, s, modifie, par).run();
  if (!ecrit.meta || ecrit.meta.changes !== 1) {
    const actuel = await lire(db);
    return json({ erreur: "Modifié entre-temps : fusionner puis renvoyer.", contenu: actuel ? JSON.parse(actuel.contenu) : null, modifie: actuel ? actuel.modifie : "", par: actuel ? actuel.par : "" }, 409);
  }
  await db.batch([
    db.prepare("INSERT INTO historique (nom, contenu, modifie, par) VALUES (?1, ?2, ?3, ?4)").bind(NOM, s, modifie, par),
    db.prepare("DELETE FROM historique WHERE nom = ?1 AND id NOT IN (SELECT id FROM historique WHERE nom = ?1 ORDER BY id DESC LIMIT ?2)").bind(NOM, GARDER),
  ]);
  return json({ modifie, par });
}
