# LAB160 Workout als app (Android TV, Google TV, tablet)

Kleine APK die https://lab160-workout.pages.dev opent. Op tv met bediening via de afstandsbediening, op een tablet of telefoon met aanraken.

Downloaden: https://github.com/vandaelmarc/LAB160---Viking-workout/releases/latest. Android vraagt een keer toestemming om apps uit deze bron te installeren.

- `src/` de app zelf: een WebView die de toetsen doorgeeft, en de hartslag via Bluetooth (`HeartRate.java`)
- `Updater.java` houdt de app zelf bij via de Releases op GitHub
- `assets/tv.js` tv-indeling, bediening en het afspelen van de filmpjes
- `assets/touch.js` terugknop en pauzeren op een tablet, `assets/hr.js` hartslag op alle toestellen
- de filmpjes van Claire staan op de website: `public/tv/n/` gewoon, `public/tv/w/` met Vikinghelm (niveau Waanzin)
- `render/` maakt de filmpjes uit de animaties in `public/index.html`
- `build.sh` bouwt `LAB160-Workout.apk`

## Wanneer moet er een nieuwe APK komen?

Teksten, stem, programma's en de filmpjes van Claire komen vanzelf mee met de website. Een nieuwe APK is nodig als:

- het webadres of de knoppen (id's) in `public/index.html` wijzigen: pas dan ook `Main.java` of `tv.js` aan

Verhoog bij elke nieuwe versie `versionCode` en `versionName` in `AndroidManifest.xml`.

Android waarschuwt bij het installeren als `targetSdkVersion` meer dan twee versies achterloopt op het toestel. Die staat nu op 36 (Android 16): kijk dit elk jaar na.

## Filmpjes maken

Na elke wijziging aan de animaties of bij een nieuwe oefening: filmpjes opnieuw maken en pushen. Zonder filmpje tekent de app live, wat trager is op de tv.

Nodig: Python met Playwright (Chromium) en ffmpeg.

    python3 tv-app/render/run.py 0          # gewone Claire, alles
    python3 tv-app/render/run.py 1          # met Vikinghelm, alles
    python3 tv-app/render/run.py 0 squat    # enkel een oefening

## Uitbrengen op GitHub

Verhoog `versionCode` en `versionName` en push: GitHub bouwt en ondertekent de APK zelf en zet hem bij Releases (te volgen bij **Actions**, **APK uitbrengen**). Bestaat de versie al, dan gebeurt er niets.

Vanaf versie 1.6 halen de geïnstalleerde apps een nieuwe versie zelf op (bij het openen, hoogstens om de zes uur):

- Android 12 en hoger: de update gaat stil op de achtergrond, kort nadat je de app verlaat. Nooit tijdens een workout.
- Oudere toestellen, of als Android toch een bevestiging wil: op het beginscherm staat een gele knop **Bijwerken**. De eerste keer vraagt Android of de app andere apps mag installeren.

De updates werken enkel zolang elke versie met dezelfde sleutel ondertekend is.

Eenmalig nodig, bij Settings, Secrets and variables, Actions:

- `APK_SLEUTEL`: inhoud van `sleutel.jks` als base64 (op de Mac: `base64 -i sleutel.jks | pbcopy`)
- `APK_WACHTWOORD`: het wachtwoord van de sleutel

## Zelf bouwen (Ubuntu/Debian)

De sleutel `sleutel.jks` staat bewust niet in deze openbare repo. Zet hem in `tv-app/` en geef het wachtwoord mee:

    KS_PASS=... tv-app/build.sh

Bewaar de sleutel goed: zonder dezelfde sleutel kan een geïnstalleerde app niet bijgewerkt worden.

## Hartslag

De WebView kent geen Web Bluetooth. `HeartRate.java` praat daarom zelf met een standaard hartslagmeter (borstband of HeartCast) en geeft de waarden door aan `tv.js`. Android 11 en ouder vraagt daarvoor de locatietoestemming (de app gebruikt de locatie niet), Android 12 en hoger enkel "Apparaten in de buurt".
