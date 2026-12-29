#!/bin/sh
# Bouwt LAB160-Workout.apk op Ubuntu/Debian. Vooraf: apt install aapt apksigner zipalign dalvik-exchange libandroid-23-java android-framework-res openjdk-21-jdk-headless
set -e
# sleutel.jks staat niet in de repo (openbaar!). Zet je eigen sleutel in deze map.
cd "$(dirname "$0")"
J=$(dpkg -L libandroid-23-java | grep 'android.jar$' | head -1)
R=/usr/share/android-framework-res/framework-res.apk # kent de manifestinstellingen van nieuwere Android-versies
rm -rf out; mkdir -p out/classes
javac -nowarn -source 8 -target 8 -encoding UTF-8 -bootclasspath "$J" -d out/classes $(find src -name '*.java')
dalvik-exchange --dex --output=out/classes.dex out/classes
aapt package -f -0 mp4 -M AndroidManifest.xml -S res -A assets -I "$R" -F out/a.apk
(cd out && aapt add a.apk classes.dex >/dev/null)
zipalign -f 4 out/a.apk out/b.apk
apksigner sign --ks sleutel.jks --ks-pass "pass:${KS_PASS:?zet KS_PASS op het wachtwoord van de sleutel}" --out LAB160-Workout.apk out/b.apk
rm -rf out LAB160-Workout.apk.idsig
