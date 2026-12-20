import { json, sameOrigin, tokenCall } from "./_util.js";
export async function onRequestPost({ request, env }) {
  if (!sameOrigin(request)) return json({ error: "forbidden" }, 403);
  const { refresh_token } = await request.json().catch(() => ({}));
  if (!refresh_token || typeof refresh_token !== "string") return json({ error: "refresh_token ontbreekt" }, 400);
  return tokenCall(env, { refresh_token, grant_type: "refresh_token" });
}
