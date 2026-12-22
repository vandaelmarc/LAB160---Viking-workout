# LAB160 Viking Workout

Eigen workout-app om naar een groot scherm te casten (Chrome, "cast tab"), met Viking Claire als avatar, hartslag via Bluetooth en export naar Strava.

- `public/` is de site (één `index.html`, beelden in `public/img/`, icoon in `public/assets/`).
- `functions/api/strava/` zijn vier kleine Cloudflare Pages Functions voor de Strava-koppeling. Het Client Secret staat alleen daar, nooit in de pagina.

## Online zetten op Cloudflare Pages

1. Cloudflare, Workers & Pages, Create, Pages, **Connect to Git**, kies deze repo.
2. Projectnaam: `lab160-workout` (dan wordt het adres `https://lab160-workout.pages.dev`).
3. Build command: leeg laten. Build output directory: `public`. Opslaan en deployen.
4. Project, Settings, Variables and Secrets, voeg toe en kies **Secret** (encrypted): `STRAVA_CLIENT_SECRET` = het Client Secret van je Strava-app. Deploy daarna opnieuw (Deployments, Retry).
5. Strava, Settings, My API Application: Website `https://lab160-workout.pages.dev`, Authorization Callback Domain `lab160-workout.pages.dev`.

Het Client ID (309915) is openbaar en staat in `public/index.html`. Heb je een andere projectnaam gekozen, pas dan het callback-domein bij Strava aan.

## Gebruik

1. **Kies je workout** op de startpagina: duur (10, 20 of 30 min), niveau (rustig, gemiddeld, stevig) en soort training (intervallen of Zone 2).
   - Rustig: 30 s werk, 30 s rust, zonder sprongen (9 oefeningen). Gemiddeld: 40/20. Stevig: 45/15 met sneller tempo.
   - Zone 2: lichte oefeningen, 50 s werk en 10 s rust, trager tempo. Met een gekoppelde hartslagmeter zegt de app "iets rustiger" of "iets sneller" zodra je buiten 60 tot 70% van je maximale hartslag komt.
2. **Start workout** of **Start op groot scherm** (meteen volledig scherm, handig om te casten: Chrome, menu, Opslaan, delen en casten, Casten).
3. In het scherm: grote timerbalk onderaan met digitale timer, hartslag linksonder, uitleg (beeld, spieren, veelgemaakte fouten) rechts.
4. Toetsen: spatie = pauze, pijl rechts = overslaan, pijl links = terug, M = geluid, F = volledig scherm.
5. Na afloop: FIT-bestand downloaden of naar Strava uploaden (alleen voor jezelf zolang de Strava-app in Single Player Mode staat). De oefeningen met herhalingen en je hartslag gaan mee; je ziet ze in de Strava-app. Schaduwboksen heeft geen Strava-oefening en telt enkel in tijd en hartslag mee.

Hartslag koppelen werkt in Chrome of Edge op computer of Android (Web Bluetooth), bijvoorbeeld met een Apple Watch via een relay-app zoals HeartCast.

## Materiaal

Op de startpagina kies je wat je hebt (halters, kettlebell, elastiek). De app voegt er 10 extra oefeningen mee toe aan de training; zonder keuze blijft het lichaamsgewicht. In de animatie tekent Claire het materiaal mee.

## Programma's

Kies hele lichaam, benen, armen en schouders, buik en core of cardio. De app combineert het programma met je niveau, je duur en het materiaal dat je hebt.

## Talen

NL, EN, FR en DE. Alle teksten staan in `public/index.html` (objecten `TEXT`, `UI`, `WT`, `HT`, `ST`, `PANEL`, `INFO`).

## Nog te doen

- Meer programma's (bijvoorbeeld rug en houding, stretch) en eigen programma's samenstellen.
- Foto's (uitlegvak) voor de 10 nieuwste oefeningen genereren.
- Controleren of Strava alle nieuwe oefennamen herkent (halters, kettlebell, elastiek); onbekende namen tonen daar als 'Unknown'.
- Eigen stem van Claire in plaats van de spraaksynthese van de browser.
