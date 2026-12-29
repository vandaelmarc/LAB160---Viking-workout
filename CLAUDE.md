# Afspraken voor wie aan deze repo werkt (ook elke Claude-chat)

## Werkwijze
1. Haal eerst de laatste versie op (`git pull`) en lees `git log -15`. Er kan in een andere chat gewerkt zijn.
2. Werk rechtstreeks in deze repo, nooit verder op een kopie erbuiten.
3. Draai `python3 tests/test.py` voor je een commit voorstelt.
4. **Commit in de map op de iMac van Marc, maar push nooit zelf.** Marc kijkt de commits na in GitHub Desktop (History) en klikt daar op Push origin. Geef in de chat de teksten van de commits mee, zodat hij ze kan laten aanpassen.
5. Een push naar `main` staat binnen een minuut live op https://lab160-workout.pages.dev, ook op de tv.
6. Push geweigerd? Nooit forceren: eerst ophalen, dan de wijziging er opnieuw op zetten.
7. Commits op naam van Marc Vandael, zonder vermelding van Claude.

## Waar staat wat
- `public/index.html`: de hele app, zonder bouwstap. `EX` beweging, `INFO` uitleg, `TEXT`/`UI` teksten, `PROG` programma's, `PER` duur van een herhaling, `SMAP` Strava-namen.
- `public/img/<id>.jpg` uitlegfoto, `public/audio/` stemclips, `public/tv/` filmpjes voor de tv.
- `functions/api/strava/` Strava-koppeling, `voice/` stemclips maken, `tv-app/` de APK, `tests/` controles.

## Vaste regels
- Elke tekst in vier talen: NL, EN, FR, DE.
- Geheimen nooit in de repo of in een chat: het Strava Client Secret staat in Cloudflare, de ElevenLabs-sleutel in `.env` op de iMac van Marc, de ondertekensleutel van de APK bewaart Marc zelf. De repo is openbaar.
- Nieuwe stemclips: `node voice/make.mjs` op de iMac. Kijk eerst met `--dry` hoeveel tekens het kost, het tegoed is beperkt.
- Beweging, uiterlijk of duur gewijzigd? Maak de tv-filmpjes opnieuw met `tv-app/render/run.py` (enkel de gewijzigde oefeningen), anders toont de tv nog de oude beweging.
- Geen merklogo's of herkenbare merken op foto's.
- Uitleg moet veilig zijn: elastiek nooit aan een deurklink.

## Beslist door Marc, niet terugdraaien
- Claire: eigen SVG-figuur onder 45 graden, getrainde spieren rood. Romp met volume, maar vlak van voren: geen borsten. Vingers dicht bij elkaar en sober.
- Geen gymachtergrond, een rustig licht vlak.
- Icoonknoppen (vorige, pauze, volgende, geluid, stop) staan tijdens de workout altijd in beeld, onder de uitleg: venster, volledig scherm, telefoon en tv.
- Geluid kies je bij de instellingen: alles, met tips (standaard: techniektip bij de eerste keer van elke oefening), aankondigingen, enkel pieptonen, gedempt.
- Einde van de workout: telkens een ander vreugdedansje (`DANCES`), of gedempt met plakband op de mond een andere boze aftocht (`EXITS`) die buiten beeld eindigt. Komisch mag. Elk heeft een tv-filmpje: `dance`, `dance2`, ..., `bye`, `bye2`, ... (Op de tv is de plakband enkel in het slotfilmpje te zien.)
- Bij vloeroefeningen en lunges schuiven steunende handen en voeten niet over de grond.
- Burpee 4,8 s met echte sprong. Hielen naar bil is joggen, 0,7 s voor twee passen. Skater en front kick zijn weg.
- Naast de keuzes staat een uitgeknipte foto van Claire voor een klok (`shotUi`, lagen in `public/img/start/`): duur is het gevulde deel en het zweet, niveau de kleur en bij Waanzin de helm, programma de houding, aangevinkt materiaal heeft ze vast of ligt klaar. Op een telefoon verborgen, daar is geen plaats.
- Beginscherm: alles in beeld zonder scrollen, een startknop, hetzelfde op tv en web. Hartslag, Strava en de oefeningenbibliotheek zitten achter het tandwiel, elk scherm met een gelijke terugknop bovenaan.
- Voorlopig geen AI-video: de SVG blijft de basis, ook voor de tv-filmpjes.
