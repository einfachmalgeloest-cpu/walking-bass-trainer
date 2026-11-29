WALKING BASS TRAINER 1.1.0
Lokale Lern-App für viersaitigen E-Bass · Windows x64

START DER PORTABLEN WINDOWS-VERSION
1. Das ZIP vollständig in einen beschreibbaren Ordner entpacken.
2. WalkingBassTrainer.exe im entpackten Ordner starten.
3. Den Unterordner _internal neben der EXE belassen. Er enthält die Laufzeit.
Python, Guitar Pro, ein MIDI-Treiber oder ein Soundfont müssen nicht installiert sein.
Die Anwendung ist nicht digital signiert. Sie verändert keine Windows-Sicherheitseinstellungen.

SPRACHE / LANGUAGE
Oben rechts kannst du zwischen Deutsch und English wechseln. Die Oberfläche,
Theorie, Notenerklärungen, Fehler und Dateidialoge wechseln sofort. Die aktuelle
Übung und laufende Wiedergabe bleiben erhalten. Die Auswahl wird neben der App
in user_data/settings.json gespeichert. Die Notenschreibweise ist davon unabhängig:
International B/Bb oder Deutsch H/B. Sie gilt auch für die eigene Akkordeingabe.

ERSTE ÜBUNG
Wähle links Tonart, Akkordvorlage und Lernstufe. Die Übung wird neu berechnet.
„Neue Variante“ erhöht den Seed und erzeugt eine andere Linie.
Für einen bestimmten Seed die Zahl eingeben und „Einstellungen anwenden“ klicken.
Gleicher Seed, gleiche Einstellungen und diese Programmversion ergeben dieselbe Übung.
Die Vorlage „Eigene Akkordfolge“ akzeptiert 1 bis 32 Akkorde, z. B.:
Dm7 | G7 | Cmaj7 | Cmaj7
Unterstützt: Dur, m, 7, maj7 und m7; ein Akkord pro 4/4-Takt.
Bei eigener Folge transponiert ein anschließender Tonartwechsel die eingegebenen Akkorde
um das Intervall zwischen alter und neuer Tonart. Die Anfangseingabe wird wörtlich übernommen.
Deutsche Eingabe: H = international B; deutsches B = international Bb.

WIEDERGABE
Start, Pause und Stopp bedienen den Audiotransport. Strg+Leertaste schaltet Start/Pause um.
Tempo: 40–220 BPM. Eine Tempo- oder Bereichsänderung stoppt die Wiedergabe;
anschließend mit Start beginnen. Die angezeigte Basslinie wird dadurch nicht neu komponiert.
Einzählen zählt vier Schläge vor, auch wenn der laufende Metronom-Puls stumm ist.
Takt „von … bis“ wählt den abzuspielenden Ausschnitt. „Schleife“ wiederholt diesen Bereich
ohne erneutes Einzählen. Ein Ausschnitt wird wörtlich wiederholt; seine Schnittstelle wird
nicht neu komponiert. Für eine harmonisch geplante Schleife die ganze generierte Form wählen.
Bass, Piano und Puls haben getrennte Schalter und Lautstärken, auch während des Spielens.
Zum Mitspielen den Bass ausschalten. Die Audio-Position steuert die grüne Notenmarkierung.

ANZEIGE UND THEORIE
Standardnotation und TAB zeigen dieselben klingenden Töne. Die Noten sind wie beim E-Bass
üblich eine Oktave höher notiert. Vorzeichen stehen ausdrücklich an der Note und gelten im Takt.
Die TAB zeigt G oben, dann D, A, E unten. Zahlen sind Bünde; 0 ist eine leere Saite.
Klicke einen Ton an: Unter der Notenansicht erscheint seine tatsächliche Akkordfunktion oder
die Erklärung seines Übergangs zum nächsten Grundton.
Grün = Grundton, dunkle Noten = weitere Akkordtöne, Blau = Verbindungston,
Orange = Halbtonannäherung. Ein Grundton auf einer anderen Zählzeit kann als Akkordton markiert sein.
„Theorie verstehen“ enthält die Akkordformeln, Beispiele und einen kurzen Übeweg.
Bei kleinen Fenstern sind sowohl die Einstellungen als auch die Partitur scrollbar.

SCHLUSS UND SPIELBARKEIT
Für Schleifen führt auch der letzte Takt zurück zum ersten Grundton.
„Mit ausklingendem Schluss“ fügt einen Takt mit einer ganzen Note hinzu:
Blues endet auf dem Tonika-Dominantseptakkord, II–V–I auf der Tonika maj7.
Bei einer eigenen Folge wird der letzte Akkord als Schlusspunkt verwendet.
Die Bundgrenze wird auf jeder Saite eingehalten. Der Generator bevorzugt ein tiefes
Lernregister (E1 bis höchstens G3) und kleine Lagenwechsel. Die maximale Bundzahl
erzwingt keine hohen Bünde. Die Regeln sind vereinfachte Lernhilfen, keine Stilgarantie.

GUITAR PRO EXPORT
„Guitar Pro exportieren“ oder Strg+E schreibt eine echte GP5-Datei mit zwei Spuren:
4-saitiger E-Bass und Piano-Akkordbegleitung. Tonhöhen, Bünde, Rhythmus, Akkorde und Tempo
werden aus der sichtbaren Übung übernommen. Bass-/Piano-Lautstärke und Stummschaltung werden
mitgespeichert. GP5-Dateien werden vor Abschluss des Exports erneut eingelesen und geprüft.
Einzähltakt, Metronom und gewählter Wiedergabeausschnitt sind App-Wiedergabeeinstellungen;
die Datei enthält die ganze sichtbare Übung. Schleife und Einzählen in Guitar Pro einstellen.
Die Begleitung schlägt kurz auf 2 und 4 an, im Schlusstakt einmal auf 1.

PROJEKTE SPEICHERN
Speichern / Strg+S legt eine .wbt.json-Datei mit der tatsächlich generierten Linie, Seed,
Notennamen, Griffpositionen und Wiedergabeeinstellungen an. Öffnen / Strg+O lädt sie exakt.
Die letzte Sitzung wird beim Beenden in user_data/last_session.wbt.json neben der EXE
gespeichert. Der App-Ordner muss dafür beschreibbar sein. Exporte landen standardmäßig
im Ordner exports/ neben der EXE; du kannst im Speicherdialog ein anderes Ziel wählen.

AUDIO UND GRENZEN
Die Klänge werden lokal mathematisch synthetisiert. Es sind schlichte Übeklänge, keine
Studioaufnahmen. Es werden keine Sprachdateien oder fremden Musikaufnahmen verwendet.
Ausgabe: Windows-Standardgerät, 48 kHz Stereo/Float. Bei einem fehlenden oder inkompatiblen
Gerät erscheint eine Meldung. Nach einem Gerätewechsel Wiedergabe stoppen und neu starten.
Die App verwendet keine Cloud-API, keine Anmeldung und keine Telemetrie.
Diese Version unterstützt keine Taktwechsel, Swing-Achtel, zwei Akkorde pro Takt,
MIDI-Eingabe, GPX/GP7/GP8-Schreiben oder PDF-Export. GP5 ist das Guitar-Pro-Ausgabeformat.

QUELLCODE STARTEN / BAUEN
Voraussetzung für den Build: Windows x64, Python 3.13, Internet für die Erstinstallation.
PowerShell im Quellcode-Ordner öffnen:
  py -3.13 -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
  .\.venv\Scripts\python.exe main.py
Tests:
  .\.venv\Scripts\python.exe -m pytest -q
Nativer Audio-/Fenstertest:
  .\.venv\Scripts\python.exe qa_native.py qa_output
Portable Version bauen:
  .\.venv\Scripts\python.exe build_release.py
Der Build erzeugt release/WalkingBassTrainer/ und behält ersetzbare DLLs im _internal-Ordner.
Guitar-Pro-Bibliothek und Qt-Bibliotheken wurden nicht verändert. Quellcode und Build-Skripte
der App liegen bei; Bezugsquellen und Lizenztexte der Abhängigkeiten stehen in LICENSES/
und THIRD_PARTY_NOTICES.txt. Für einen Build mit geänderten Bibliotheken deren Pakete in
der Build-Umgebung ersetzen und erneut bauen. Unveränderte, ABI-kompatible dynamische
Qt-/Python-Bibliotheken können im _internal-Ordner ersetzt werden.

PRÜFUNG DIESER AUSGABE
Siehe PRUEFBERICHT.txt im Lieferpaket. Die GP5-Prüfung erfolgte mit PyGuitarPro;
ein Test in der kommerziellen Guitar-Pro-Anwendung ist nicht Bestandteil der Prüfung.
