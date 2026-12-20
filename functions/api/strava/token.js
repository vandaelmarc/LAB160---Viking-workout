import { json, sameOrigin, tokenCall } from "./_util.js";
export async function onRequestPost({ request, env }) {
  if (!sameOrigin(request)) return json({ error: "forbidden" }, 403);
  const { code } = await request.json().catch(() => ({}));
  if (!code || typeof code !== "string") return json({ error: "code ontbreekt" }, 400);
  return tokenCall(env, { code, grant_type: "authorization_code" });
}
