# Wiescheid in Miniatur

## Cinema mit zeitlicher Stabilisierung

Öffne **Wiescheid-Film.app** im Projektordner. Der Starter öffnet Wiescheid-Film.blend in Blender 5.3 und lädt das Panel für diese Sitzung. Bei direkt geöffneter .blend kannst du es über **Scripting → Wiescheid Film.py → Run Script** laden. Die globale Skriptfreigabe bleibt aus.

Öffne rechts **Output Properties → Wiescheid / Film**. Verwende die drei Tasten in der Zeile **Cinema** und darunter **Render this stage**. **Test 300–323** setzt alle drei Szenen auf die geprüfte Sekunde am Weihnachtshaus. **Full film** setzt sie auf 1–1152 (48 Sekunden bei 24 fps). Die Testbilder sind schon fertig. Über **Cinema → Edit** kannst du sie mit der Leertaste abspielen.

1. **Cycles** rendert 1920 × 1080 mit 64 Samples, mindestens 16 Samples und Noise Threshold 0,01. Motion Blur bleibt aus. Vector, Z und Denoising Data sind an. Das Bild wird in Cycles mit OpenImageDenoise entrauscht. Unter Film/Cinema/EXR-motion bleiben bereits gerenderte Frames erhalten. Die Testframes 300–323 wurden aus EXR-test übernommen. Wenn du das Modell oder die Beleuchtung änderst, archiviere veraltete EXRs vor dem neuen Render.
2. **Grade** liest die neue EXR-Sequenz und prüft die benötigten Pässe. **Render this stage** rendert den aktuellen Nodebaum im Hintergrund in 16-Bit-RGB ohne Filmkorn. Danach verarbeitet ein lokaler Python-Prozess die Folge mit den Bewegungsvektoren und der Tiefe aus den EXRs. Lass den Mac bis zur Anzeige **Ready for Edit** wach. Die fertigen Bilder stehen in Film/Cinema/Grade-stable. Der Button **Cancel Cinema grade** bricht den Hintergrundprozess ab. Ein neuer Durchlauf ersetzt die gewählten Bilder erst nach abgeschlossener Berechnung. Für eine andere Fassung vorher die bisherigen Bilder sichern.
3. **Edit** verwendet Grade-stable mit den bestehenden Titeln und der Musik. Der Grade-Button übernimmt den fertigen Bereich für Edit. **Render this stage** schreibt Film/Movies/Wiescheid-Cinema-Stable-…mp4. Ein erneuter Export desselben Bereichs ersetzt diese Ausgabe. Der ursprüngliche Film und die bisherigen Verzeichnisse EXR, EXR-test und Grade-old bleiben erhalten.

Blenders allgemeines **Render → Render Animation** führt in Grade nur das Compositing nach Grade-base aus. Der vollständige Ablauf läuft über **Render this stage**. F12 zeigt ebenfalls nur das Compositing. Die Bildansicht im Grade-Arbeitsbereich zeigt als Beispiel das stabilisierte Standbild 311. Die Sequenz siehst du in Edit.

### Einstellungen in Grade

- **Temporal Stabilization** schaltet die zeitliche Filterung ein oder aus. Auch ohne Filter landen die fertigen Bilder über den Panel-Button in Grade-stable.
- **Radius** gibt die Anzahl benachbarter Frames pro Richtung an. Bei 8 sind es maximal 17 Bilder einschließlich des aktuellen Frames. An den Bereichsgrenzen stehen weniger Bilder zur Verfügung. Am besten den ganzen Film in einem Grade-Durchgang berechnen.
- **Strength** mischt das gefilterte Ergebnis mit dem ursprünglichen Grade. Der geprüfte Wert ist 100 %.
- **Protect moving objects** verwirft zusätzlich starke Farbabweichungen. Die Prüfung von Tiefe und Bewegung bleibt immer aktiv.

### Dateien und Speicher

Die Zwischenbilder entstehen unter Film/Cinema/Jobs. Nach erfolgreicher Stabilisierung entfernt der Prozess seine temporäre Basisfolge. Pro Durchlauf bleiben Einstellungen, Protokoll und ein kleiner Snapshot des Grade-Nodebaums erhalten. Bei einem Abbruch können Zwischenbilder im jeweiligen Auftragsordner verbleiben. Der letzte Job ist in Jobs/latest vermerkt. Während der Berechnung das Projekt geöffnet lassen. Starte keine zweite Grade-Berechnung in einer anderen Blender-Instanz.

Für den gesamten Cinema-Durchlauf sind auf Basis der Testframes ungefähr 150–165 GB freier Speicher sinnvoll. Der tatsächliche Platzbedarf hängt von den Bildern ab. Bereits vorhandene, passende EXRs werden übersprungen. Der Starter und der Hintergrundprozess verwenden die vorhandene lokale Installation von Blender 5.3, .venv/bin/python mit NumPy und OpenCV sowie Film/runtime mit OpenEXR. Behalte die .blend, die .app, den Film-Ordner und die .venv zusammen im Projekt. Bei einem Rechnerwechsel muss die Python-Umgebung passend zum Zielrechner neu eingerichtet werden.

## Weitere Szenen

**Watch reference** zeigt den früheren Three.js-Schnitt mit Musik. Die Bildquelle ist unabhängig vom Cycles-Film. Die Arbeitsbereiche Film • Camera, Film • Grade und Film • Edit merken sich jeweils ihre letzte Szene. Wenn die 3D-Ansicht leer ist, öffne über das Panel die Cycles-Szene. Nur die 01-Szenen enthalten die Geometrie.

**Preview** (720p24) und **Master** (4K48) verwenden weiterhin den bisherigen Ablauf mit Motion Blur im 3D-Render, einer eigenen EXR- und Grade-Sequenz und ohne zeitliche Stabilisierung. Preview verwendet den Denoise-Node. Master entrauscht in Cycles und exportiert 10-Bit-HEVC. Cinema und Preview exportieren H.264. Alle drei Edit-Szenen verwenden Bild auf Kanal 1, Musik auf Kanal 2, Titel auf 3 und 4 und eine Schlussblende auf 5. Kanal 2 kann stummgeschaltet werden.
