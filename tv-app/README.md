# LAB160 Workout voor tv (Android TV / Google TV)

Kleine APK die https://lab160-workout.pages.dev opent op de tv, met bediening via de afstandsbediening.

- `src/` de app zelf: een WebView die de toetsen doorgeeft, en de hartslag via Bluetooth (`HeartRate.java`)
- `assets/tv.js` tv-indeling, bediening en het afspelen van de filmpjes
- `assets/n/` filmpjes van Claire, `assets/w/` dezelfde met Vikinghelm (niveau Waanzin)
- `render/` maakt de filmpjes uit de animaties in `public/index.html`
- `build.sh` bouwt `LAB160-Workout.apk`

## Wanneer moet er een nieuwe APK komen?

Teksten, stem en programma's komen vanzelf mee met de website. Een nieuwe APK is nodig als:

- Claire anders beweegt of eruitziet: eerst de filmpjes opnieuw maken
- er een oefening bijkomt: die werkt meteen, maar wordt trager live getekend tot er een filmpje is
- het webadres of de knoppen (id's) in `public/index.html` wijzigen: pas dan ook `Main.java` of `tv.js` aan

Verhoog bij elke nieuwe versie `versionCode` en `versionName` in `AndroidManifest.xml`.

## Filmpjes maken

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
