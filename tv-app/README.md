# LAB160 Workout voor tv (Android TV / Google TV)

Kleine APK die https://lab160-workout.pages.dev opent op de tv, met bediening via de afstandsbediening.

- `src/` de app zelf: een WebView die de toetsen doorgeeft, en de hartslag via Bluetooth (`HeartRate.java`)
- `assets/tv.js` tv-indeling, bediening en het afspelen van de filmpjes
- de filmpjes van Claire staan op de website: `public/tv/n/` gewoon, `public/tv/w/` met Vikinghelm (niveau Waanzin)
- `render/` maakt de filmpjes uit de animaties in `public/index.html`
- `build.sh` bouwt `LAB160-Workout.apk`

## Wanneer moet er een nieuwe APK komen?

Teksten, stem, programma's en de filmpjes van Claire komen vanzelf mee met de website. Een nieuwe APK is nodig als:

- het webadres of de knoppen (id's) in `public/index.html` wijzigen: pas dan ook `Main.java` of `tv.js` aan

Verhoog bij elke nieuwe versie `versionCode` en `versionName` in `AndroidManifest.xml`.

## Filmpjes maken

Na elke wijziging aan de animaties of bij een nieuwe oefening: filmpjes opnieuw maken en pushen. Zonder filmpje tekent de app live, wat trager is op de tv.

Nodig: Python met Playwright (Chromium) en ffmpeg.

    python3 tv-app/render/run.py 0          # gewone Claire, alles
    python3 tv-app/render/run.py 1          # met Vikinghelm, alles
    python3 tv-app/render/run.py 0 squat    # enkel een oefening

## Bouwen (Ubuntu/Debian)

De sleutel `sleutel.jks` staat bewust niet in deze openbare repo. Zet hem in `tv-app/` en geef het wachtwoord mee:

    KS_PASS=... tv-app/build.sh

Bewaar de sleutel goed: zonder dezelfde sleutel kan een geïnstalleerde app niet bijgewerkt worden.

## Hartslag

De WebView kent geen Web Bluetooth. `HeartRate.java` praat daarom zelf met een standaard hartslagmeter (borstband of HeartCast) en geeft de waarden door aan `tv.js`. Android 11 vraagt daarvoor de locatietoestemming; de app gebruikt de locatie niet.
