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

Start workout kiest 10, 20 of 30 minuten. Spatie = pauze, pijl rechts = overslaan, pijl links = terug, M = geluid, F = volledig scherm. Na afloop: FIT-bestand downloaden of rechtstreeks naar Strava uploaden (alleen voor jezelf zolang de Strava-app in Single Player Mode staat). Hartslag koppelen werkt in Chrome op computer of Android.
