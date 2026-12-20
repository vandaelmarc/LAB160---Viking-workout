import { json, sameOrigin } from "./_util.js";
export async function onRequestGet({ request }) {
  if (!sameOrigin(request)) return json({ error: "forbidden" }, 403);
  const auth = request.headers.get("Authorization") || "";
  const id = new URL(request.url).searchParams.get("id") || "";
  if (!auth.startsWith("Bearer ") || !/^\d+$/.test(id)) return json({ error: "ongeldig verzoek" }, 400);
  const r = await fetch("https://www.strava.com/api/v3/uploads/" + id, { headers: { Authorization: auth } });
  return new Response(await r.text(), { status: r.status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
}
