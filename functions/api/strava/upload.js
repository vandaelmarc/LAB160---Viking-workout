import { json, sameOrigin } from "./_util.js";
// Stuurt het FIT-bestand door naar Strava. De toegangstoken komt van de browser en wordt niet bewaard.
export async function onRequestPost({ request }) {
  if (!sameOrigin(request)) return json({ error: "forbidden" }, 403);
  const auth = request.headers.get("Authorization") || "";
  if (!auth.startsWith("Bearer ")) return json({ error: "geen token" }, 401);
  const fd = await request.formData().catch(() => null);
  const file = fd && fd.get("file");
  if (!file || typeof file === "string") return json({ error: "bestand ontbreekt" }, 400);
  if (file.size > 5 * 1024 * 1024) return json({ error: "bestand te groot" }, 413);
  const out = new FormData();
  const type = fd.get("data_type") === "json" ? "json" : "fit";
  out.set("file", file, "workout." + type);
  out.set("data_type", type);
  const sport = fd.get("sport_type");
  if (type === "json" && ["Workout", "WeightTraining", "HighIntensityIntervalTraining", "Crossfit"].includes(sport)) out.set("sport_type", sport);
  for (const k of ["name", "description", "external_id"]) {
    const v = fd.get(k);
    if (typeof v === "string") out.set(k, v.slice(0, 500));
  }
  const r = await fetch("https://www.strava.com/api/v3/uploads", { method: "POST", headers: { Authorization: auth }, body: out });
  return new Response(await r.text(), { status: r.status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
}
