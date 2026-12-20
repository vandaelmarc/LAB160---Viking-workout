# Stem van Claire

Claire (LAB160) spreekt met de ElevenLabs-stem **Ruth - Warm and Dynamic Narrator**, in het account bewaard als "Claire (Ruth) - LAB160".

- Voice-ID: `YUdpWWny7k5yb4QCeweX`
- Model: `eleven_v3` (expressief: lachen, fluiten, fluisteren via tags zoals `[laughs]`)
- Talen: NL, EN, FR, DE

## Clips maken

1. Zet `ELEVENLABS_API_KEY=...` in `.env` in de hoofdmap (staat in `.gitignore`, nooit committen).
2. Pas de teksten aan in `voice/script.json`. Namen van oefeningen komen automatisch uit `public/index.html`.
3. `node voice/make.mjs` (achter een proxy: `NODE_USE_ENV_PROXY=1 node voice/make.mjs`). Enkel nieuwe of gewijzigde zinnen worden opnieuw gemaakt (`voice/cache.json`). `--dry` telt alleen, `--lang nl` doet één taal.

De clips komen in `public/audio/<taal>/`, met `public/audio/manifest.json` als inhoudstafel voor de app.

## In de app

- Aankondigingen (start, rust, halverwege, tien seconden, zone 2, einde) gebruiken altijd Claire, met elke run een andere verwoording.
- Niveau **Waanzin** (60 s werk, 0 s rust): Claire wordt drillsergeant (groepen `sg_*` in `script.json`) en roept tijdens elke oefening, ook als de verteller uit staat.
- De **verteller** (knop "Verteller", sneltoets V, standaard uit) voegt grapjes, fluiten, Viking-chants en tips over de vaakst gemaakte fouten toe op willekeurige momenten, plus aanmoedigingen (`cheer`) tijdens de oefeningen en soms in de rust. Elke run een andere volgorde, geen grap twee keer per run.
