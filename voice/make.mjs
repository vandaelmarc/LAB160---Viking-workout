// Maakt alle stemclips van Claire (stem Ruth) met ElevenLabs.
// Gebruik: NODE_USE_ENV_PROXY=1 node voice/make.mjs (achter een proxy) of node voice/make.mjs
//                    (alles wat ontbreekt of gewijzigd is)
//          node voice/make.mjs --lang nl  (alleen één taal)
//          node voice/make.mjs --dry      (enkel tellen, niets aanmaken)
//          node voice/make.mjs --max 1300 (stop voor dit aantal tekens, namen van oefeningen gaan voor)
// De API-sleutel komt uit .env (ELEVENLABS_API_KEY) en wordt nooit getoond.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const VOICE_ID = "YUdpWWny7k5yb4QCeweX"; // Ruth - Warm and Dynamic Narrator
const MODEL = "eleven_v3";
const LANGS = ["nl", "en", "fr", "de"];
const OUT = path.join(ROOT, "public", "audio");
const CACHE = path.join(ROOT, "voice", "cache.json");

function loadEnv() {
  if (process.env.ELEVENLABS_API_KEY) return;
  const f = path.join(ROOT, ".env");
  if (!fs.existsSync(f)) return;
  for (const line of fs.readFileSync(f, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, "");
  }
}

// Namen van de oefeningen uit de app halen, met "(halters)" omgezet naar spreektaal.
function exerciseNames() {
  const s = fs.readFileSync(path.join(ROOT, "public", "index.html"), "utf8");
  const grab = (n) => {
    const i = s.indexOf("const " + n + "=");
    let d = 0;
    const j = s.indexOf("{", i);
    for (let k = j; k < s.length; k++) {
      if (s[k] === "{") d++;
      else if (s[k] === "}" && !--d) return Function("return (" + s.slice(j, k + 1) + ")")();
    }
  };
  const T = grab("TEXT"), N = grab("NAMES"), M = grab("NEWN"), M2 = grab("NN2") || {}, M3 = grab("NN3") || {}, M4 = grab("NN4") || {}, M5 = grab("NN5") || {};
  const tool = {
    nl: { halters: "met halters", kettlebell: "met kettlebell", elastiek: "met elastiek" },
    en: { dumbbells: "with dumbbells", kettlebell: "with a kettlebell", band: "with a band" },
    fr: { "haltères": "aux haltères", kettlebell: "au kettlebell", "élastique": "avec élastique" },
    de: { Kurzhanteln: "mit Kurzhanteln", Kettlebell: "mit Kettlebell", Band: "mit Band" },
  };
  const out = {};
  for (const l of LANGS) {
    const ex = Object.assign({}, T[l].ex, N[l], M[l], M2[l], M3[l], M4[l], M5[l]);
    out[l] = {};
    for (const k in ex) out[l][k] = ex[k].replace(/\s*\(([^)]+)\)/, (m, t) => " " + (tool[l][t] || t)) + ".";
  }
  return out;
}

function clipList() {
  const S = JSON.parse(fs.readFileSync(path.join(ROOT, "voice", "script.json"), "utf8"));
  const names = exerciseNames();
  const clips = [], manifest = { voice: "Ruth", voice_id: VOICE_ID, model: MODEL, langs: {} };
  for (const l of LANGS) {
    const m = (manifest.langs[l] = { name: {}, tips: {} });
    const add = (file, text) => clips.push({ lang: l, file, text });
    for (const k in names[l]) { add(`name_${k}.mp3`, names[l][k]); m.name[k] = `name_${k}.mp3`; }
    for (const k in S[l].tips) { add(`tip_${k}.mp3`, S[l].tips[k]); m.tips[k] = `tip_${k}.mp3`; }
    m.tips2 = {};
    for (const k in S[l].tips2 || {}) { add(`tip2_${k}.mp3`, S[l].tips2[k]); m.tips2[k] = `tip2_${k}.mp3`; }
    for (const g of Object.keys(S[l]).filter((k) => Array.isArray(S[l][k]))) {
      m[g] = S[l][g].map((t, i) => { const f = `${g}_${i + 1}.mp3`; add(f, t); return f; });
    }
  }
  return { clips, manifest };
}

async function tts(text, lang) {
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}?output_format=mp3_44100_128`, {
    method: "POST",
    headers: { "xi-api-key": process.env.ELEVENLABS_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ text, model_id: MODEL, language_code: lang }),
  });
  if (!r.ok) throw new Error(`HTTP ${r.status}: ${(await r.text()).slice(0, 300)}`);
  return Buffer.from(await r.arrayBuffer());
}

const args = process.argv.slice(2);
const only = args.includes("--lang") ? args[args.indexOf("--lang") + 1] : null;
const dry = args.includes("--dry");
loadEnv();
const { clips, manifest } = clipList();
const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, "utf8")) : {};
let todo = clips.filter((c) => {
  if (only && c.lang !== only) return false;
  const h = crypto.createHash("sha1").update(VOICE_ID + MODEL + c.text).digest("hex");
  c.hash = h;
  const key = `${c.lang}/${c.file}`;
  return cache[key] !== h || !fs.existsSync(path.join(OUT, c.lang, c.file));
});
const max = args.includes("--max") ? +args[args.indexOf("--max") + 1] : Infinity;
{
  let n = 0;
  todo.sort((a, b) => b.file.startsWith("name_") - a.file.startsWith("name_"));
  todo = todo.filter((c) => n + c.text.length <= max && (n += c.text.length));
}
const chars = todo.reduce((a, c) => a + c.text.length, 0);
console.log(`${clips.length} clips in totaal, ${todo.length} te maken (${chars} tekens).`);
if (dry) process.exit(0);
if (!process.env.ELEVENLABS_API_KEY) { console.error("ELEVENLABS_API_KEY ontbreekt (zet hem in .env)."); process.exit(1); }

let done = 0, failed = 0;
const queue = [...todo];
async function worker() {
  while (queue.length) {
    const c = queue.shift();
    for (let attempt = 1; attempt <= 3; attempt++) {
      try {
        const buf = await tts(c.text, c.lang);
        fs.mkdirSync(path.join(OUT, c.lang), { recursive: true });
        fs.writeFileSync(path.join(OUT, c.lang, c.file), buf);
        cache[`${c.lang}/${c.file}`] = c.hash;
        done++;
        break;
      } catch (e) {
        if (/quota_exceeded|insufficient/i.test(e.message)) {
          if (queue.length) console.error("Tegoed op, gestopt. " + e.message);
          queue.length = 0; failed++; break;
        }
        if (attempt === 3) { failed++; console.error(`Mislukt: ${c.lang}/${c.file}: ${e.message}`); }
        else await new Promise((r) => setTimeout(r, 2000 * attempt));
      }
    }
    if ((done + failed) % 20 === 0) fs.writeFileSync(CACHE, JSON.stringify(cache, null, 1));
  }
}
await Promise.all([worker(), worker(), worker()]);
fs.writeFileSync(CACHE, JSON.stringify(cache, null, 1));
fs.mkdirSync(OUT, { recursive: true });
// enkel clips die echt bestaan in de inhoudstafel, anders blijft de app stil in plaats van de stem van het toestel te nemen
for (const l of LANGS) for (const [g, v] of Object.entries(manifest.langs[l])) {
  const has = (f) => fs.existsSync(path.join(OUT, l, f));
  manifest.langs[l][g] = Array.isArray(v) ? v.filter(has) : Object.fromEntries(Object.entries(v).filter(([, f]) => has(f)));
}
fs.writeFileSync(path.join(OUT, "manifest.json"), JSON.stringify(manifest, null, 1));
console.log(`Klaar: ${done} gemaakt, ${failed} mislukt.`);
