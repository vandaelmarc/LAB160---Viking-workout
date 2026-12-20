// Gedeelde hulpfuncties voor de Strava-routes (Cloudflare Pages Functions).
export const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

// Alleen verzoeken van de eigen site toelaten.
export function sameOrigin(request) {
  const o = request.headers.get("Origin");
  return !o || o === new URL(request.url).origin;
}

export async function tokenCall(env, params) {
  if (!env.STRAVA_CLIENT_SECRET) return json({ error: "STRAVA_CLIENT_SECRET ontbreekt in Cloudflare" }, 500);
  const body = new URLSearchParams({
    client_id: env.STRAVA_CLIENT_ID || "309915",
    client_secret: env.STRAVA_CLIENT_SECRET,
    ...params,
  });
  const r = await fetch("https://www.strava.com/oauth/token", { method: "POST", body });
  const j = await r.json();
  // Geef enkel terug wat de app nodig heeft.
  if (!r.ok || !j.access_token) return json({ error: j.message || "Strava weigerde de aanvraag" }, r.status || 400);
  return json({
    access_token: j.access_token,
    refresh_token: j.refresh_token,
    expires_at: j.expires_at,
    athlete: j.athlete ? { firstname: j.athlete.firstname, lastname: j.athlete.lastname } : undefined,
  });
}
