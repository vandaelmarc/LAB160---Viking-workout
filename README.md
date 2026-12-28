# LAB160 Viking Workout

Eigen workout-app om naar een groot scherm te casten (Chrome, "cast tab"). Claire, een zelfgemaakte SVG-avatar, doet de oefeningen voor. Hartslag via Bluetooth, export naar Strava.

Live: https://lab160-workout.pages.dev

## Opbouw

- `public/index.html`: de hele app (één bestand). Foto's in `public/img/`, stemclips in `public/audio/<taal>/`, filmpjes voor de tv-app in `public/tv/`.
- `functions/api/strava/`: vier kleine Cloudflare Pages Functions voor de Strava-koppeling. Het Client Secret staat alleen daar.
- `tv-app/`: APK voor Google TV (zie `tv-app/README.md`).
- `tests/`: controles, draai `python3 tests/test.py` voor elke commit. Afspraken staan in `CLAUDE.md`.
- `voice/`: script en generator (`make.mjs`) voor de ElevenLabs-stemclips van Claire. De API-sleutel staat in `.env` (staat in `.gitignore`, nooit committen).

## Online zetten (Cloudflare Pages)

1. Cloudflare, Pages, **Connect to Git**, kies deze repo. Projectnaam `lab160-workout`, build command leeg, output directory `public`.
2. Settings, Variables and Secrets: secret `STRAVA_CLIENT_SECRET`. Daarna opnieuw deployen.
3. Strava, My API Application: Website `https://lab160-workout.pages.dev`, callback-domein `lab160-workout.pages.dev`. Het Client ID (309915) is openbaar.

## Gebruik

- **Kies je workout:** duur (10 tot 60 min), niveau (rustig, gemiddeld, stevig, waanzin), programma (hele lichaam, benen, armen, buik en core, cardio), materiaal (halters, kettlebell, elastiek) en soort (intervallen of Zone 2 met hartslag).
- **Start op groot scherm** gaat meteen naar volledig scherm. Op iPhone is dat een eigen schermvullende weergave met knoppen onderaan.
- **Oefeningen bekijken** opent de bibliotheek: filters, miniaturen, animatie en uitleg per oefening.
- Toetsen: spatie pauze, pijlen vooruit en terug, M geluid, F volledig scherm, V verteller.
- Na afloop: FIT-bestand of upload naar Strava (alleen voor jezelf zolang de Strava-app in Single Player Mode staat).
- Hartslag koppelen werkt in Chrome of Edge (Web Bluetooth), bijvoorbeeld met HeartCast voor een Apple Watch.

Talen: NL, EN, FR, DE. Alle teksten staan in `public/index.html` (`TEXT`, `UI`, `INFO` e.a.).

## Strava-oefentypes

Sets gaan naar Strava met een `exercise_type`; die moet exact een bekende naam zijn, anders toont Strava "Unknown". Zonder `?typetest=1` gebeurt er niets extra. Met `?typetest=1` verschijnt een testknop die één activiteit met kandidaat-namen uploadt, zodat je ze daarna kunt uitlezen.

Herkend: Air Squat, Jumping Jacks, High Knees, Reverse Lunge, Side Lunge, Donkey Kicks, Elbow to Knee, Standing Calf Raise, Kettlebell Swing, Goblet Squat, Sumo Squat, Curtsy Lunge, Arm Circles, Good Morning, Mountain Climber, Burpee, Plank Hold, Plank Shoulder Tap, Diamond Push Up, Oblique Crunch, Russian Twist.

## Nog te doen

- Meer programma's (rug en houding, stretch) en eigen programma's.
- Controleren op echte hardware: tablet, tv en iPhone.
