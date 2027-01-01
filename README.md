# LAB160 Viking Workout

Eigen workout-app voor in de browser of als app op tv en tablet (`tv-app/`). Claire, een zelfgemaakte SVG-avatar, doet de oefeningen voor. Hartslag via Bluetooth, export naar Strava.

Live: https://lab160-workout.pages.dev

## Opbouw

- `public/index.html`: de hele app (één bestand). Foto's in `public/img/`, stemclips in `public/audio/<taal>/`, filmpjes voor de tv-app in `public/tv/`.
- `functions/api/strava/`: vier kleine Cloudflare Pages Functions voor de Strava-koppeling. Het Client Secret staat alleen daar.
- `tv-app/`: APK voor Google TV (zie `tv-app/README.md`).
- `tests/`: controles, draai `python3 tests/test.py` voor elke commit.
- `voice/`: script en generator (`make.mjs`) voor de ElevenLabs-stemclips van Claire. De API-sleutel staat in `.env` (staat in `.gitignore`, nooit committen).

## Online zetten (Cloudflare Pages)

1. Cloudflare, Pages, **Connect to Git**, kies deze repo. Projectnaam `lab160-workout`, build command leeg, output directory `public`.
2. Settings, Variables and Secrets: secret `STRAVA_CLIENT_SECRET`. Daarna opnieuw deployen.
3. Strava, My API Application: Website `https://lab160-workout.pages.dev`, callback-domein `lab160-workout.pages.dev`. Het Client ID (309915) is openbaar.

## Gebruik

- **Kies je workout:** duur (10 tot 60 min), niveau (rustig, gemiddeld, stevig, waanzin), programma (hele lichaam, benen, armen, buik en core, cardio), materiaal (halters, kettlebell, elastiek) en soort (intervallen of Zone 2 met hartslag).
- **Aanpassen:** staand, op een stoel of in een rolstoel, met beide armen of een arm, met beide benen of een been (enkel op de stoel, dat is veiliger), en een rustig tempo met langere rust (30 s werk, 45 s rust, geen sprongen, geen vloeroefeningen). De oefeningen, Claire, de foto's, de filmpjes en het einde volgen die keuze.
- **Start workout** gaat meteen naar volledig scherm. Op iPhone is dat een eigen schermvullende weergave met knoppen onderaan.
- **Ronde knoppen naast de startknop:** hartslag koppelen (groen met je hartslag, rood als ze wegvalt), Strava koppelen (vinkje als het gekoppeld is) en geluid. Bij geluid zet je aankondigingen, techniektips, grapjes en pieptonen apart aan of uit. Standaard staat alles aan, je keuze wordt onthouden.
- **Oefeningen (rechtsboven):** de bibliotheek met filters, animatie en uitleg.
- Toetsen: spatie pauze, pijlen vooruit en terug, M geluid, F volledig scherm, V grapjes.
- Op tv: met de pijltjes kies je een knop, OK drukt erop. Terug pauzeert, nog eens Terug stopt de workout.
- Na afloop: FIT-bestand of upload naar Strava (alleen voor jezelf zolang de Strava-app in Single Player Mode staat).
- Hartslag koppelen werkt in Chrome of Edge (Web Bluetooth), bijvoorbeeld met HeartCast voor een Apple Watch.

Talen: NL, EN, FR, DE. Alle teksten staan in `public/index.html` (`TEXT`, `UI`, `INFO` e.a.).

## Zittend en met een arm of been

Zittende oefeningen heten `z...`. Een versie krijgt een achtervoegsel: `-rol` (rolstoel), `-arm` (een arm), `-been` (een been), bijvoorbeeld `zbox-rol-arm`. Claire is getekend met rechts; kies je links, dan spiegelt de app haar, de foto en het filmpje. `vr()` kiest de versie die past, `PSIT` zijn de programma's voor wie zit.

## Strava-oefentypes

Sets gaan naar Strava met een `exercise_type`; die moet exact een bekende naam zijn, anders toont Strava "Unknown". Zonder `?typetest=1` gebeurt er niets extra. Met `?typetest=1` verschijnt een testknop die één activiteit met kandidaat-namen uploadt, zodat je ze daarna kunt uitlezen.

De lijst met alle namen staat op https://developers.strava.com/docs/uploads/ (Supported Exercises). Strava heeft geen type voor boksen, hielen naar bil of russian twist staand: de eerste twee gaan mee als `CARDIO_GENERIC`, de laatste als `RUSSIAN_TWIST`.

## Nog te doen

- Meer programma's (rug en houding, stretch) en eigen programma's.
- Controleren op echte hardware: tablet, tv en iPhone.
