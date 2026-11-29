"""UI translations. Musical spelling is an independent exercise setting."""
import re

EN = {
    'WALKING BASS  /  DEIN ÜBERAUM':'WALKING BASS  /  YOUR PRACTICE ROOM',
    'Projekt öffnen':'Open project','Speichern':'Save','Guitar Pro exportieren':'Export Guitar Pro',
    'DEINE ÜBUNG':'YOUR EXERCISE','Tonart':'Key','Akkordvorlage':'Chord progression',
    '12-Takt-Blues':'12-bar blues','II–V–I–I in Dur':'II–V–I–I in major',
    'Eigene Akkordfolge':'Custom progression','Lernstufe':'Learning level',
    '1 · Grundtöne':'1 · Root notes','2 · Akkordtöne':'2 · Chord tones',
    '3 · Walking Bass':'3 · Walking bass','Griffbereich':'Fret range','Schluss':'Ending',
    'Für Wiedergabeschleife':'For playback loop','Mit ausklingendem Schluss':'With sustained ending',
    'Notennamen':'Note names','International · B / Bb':'International · B / Bb',
    'Deutsch · H / B':'German · H / B',
    'Ein Akkord pro Takt · mit | trennen':'One chord per bar · separate with |',
    'Gleicher Seed und gleiche Einstellungen = gleiche Übung.':'Same seed and settings = same exercise.',
    'Neue Variante':'New variation','Einstellungen anwenden':'Apply settings',
    'Tipp: Klicke eine Note an.\nDie App erklärt dir ihre Funktion.':'Tip: Click a note.\nThe app explains its function.',
    '▶  Start':'▶  Play','▶  Weiter':'▶  Resume','Pause':'Pause','Stopp':'Stop',
    'Tempo':'Tempo','Bereit':'Ready','Einzählen':'Count-in','Schleife':'Loop',
    'Takt':'Bar','bis':'to','Bass':'Bass','Piano':'Piano','Puls':'Click',
    'Bass aktiv':'Bass enabled','Piano aktiv':'Piano enabled','Puls aktiv':'Click enabled',
    'Bass Lautstärke':'Bass volume','Piano Lautstärke':'Piano volume','Puls Lautstärke':'Click volume',
    'WARUM DIESER TON?':'WHY THIS NOTE?','Klicke eine Note an.':'Click a note.',
    'Üben':'Practice','Theorie verstehen':'Understand the theory',
    'Datei':'File','Projekt öffnen…':'Open project…','Projekt speichern…':'Save project…',
    'Guitar Pro exportieren…':'Export Guitar Pro…','Start / Pause':'Play / Pause',
    'Hilfe':'Help','Bedienung und Lizenzen':'Instructions and licenses','Schließen':'Close',
    'Guitar-Pro-Datei speichern':'Save Guitar Pro file','Übungsprojekt speichern':'Save exercise project',
    'Übungsprojekt öffnen':'Open exercise project','Walking Bass Projekt':'Walking Bass project',
    'Lizenzhinweise befinden sich im Lieferpaket.':'License notices are included in the download.',
    'Bereit · Strg+Leertaste: Start/Pause · Strg+E: GP5 exportieren':'Ready · Ctrl+Space: Play/Pause · Ctrl+E: Export GP5',
    'Die letzte Sitzung konnte nicht geladen werden. Eine neue Übung wurde geöffnet.':'The last session could not be loaded. A new exercise has been opened.',
    'Neue Übung bereit · Seed {seed}':'New exercise ready · Seed {seed}',
    '{kind} in {key} · {bars} Takte · 4/4 · Seed {seed}':'{kind} in {key} · {bars} bars · 4/4 · Seed {seed}',
    '{kind} · {bars} Takte · 4/4 · Seed {seed}':'{kind} · {bars} bars · 4/4 · Seed {seed}',
    'Einzählen · {beat} / 4':'Count-in · {beat} / 4','Takt {bar} · {beat} / 4':'Bar {bar} · {beat} / 4',
    'Die Wiedergabe konnte nicht gestartet werden: {error}':'Playback could not be started: {error}',
    'GP5 gespeichert und erneut geprüft: {path}':'GP5 saved and checked by reading it back: {path}',
    'Export fehlgeschlagen: {error}':'Export failed: {error}',
    'Projekt gespeichert: {path}':'Project saved: {path}',
    'Speichern fehlgeschlagen: {error}':'Save failed: {error}',
    'Projekt geladen: {path}':'Project loaded: {path}','Öffnen fehlgeschlagen: {error}':'Open failed: {error}',
    'Sprache konnte nicht gespeichert werden. Bitte Ordnerrechte prüfen.':'Could not save the language preference. Please check folder permissions.',
    'Noten und TAB. Noten anklicken, um ihre Funktion zu erklären.':'Notation and TAB. Click a note to explain its function.',
    'Kein Akkordton':'Not a chord tone','Bitte 1 bis 32 Akkorde eingeben, ein Akkord pro Takt.':'Enter 1 to 32 chords, one chord per bar.',
    'Unbekannte Tonart.':'Unknown key.','Unbekannte Akkordvorlage.':'Unknown chord progression.',
    'Unbekannte Lernstufe.':'Unknown learning level.','Unbekannte Schlussart.':'Unknown ending type.',
    'Die maximale Bundzahl muss zwischen 4 und 24 liegen.':'The maximum fret must be between 4 and 24.',
    'Das Tempo muss zwischen 40 und 220 BPM liegen.':'Tempo must be between 40 and 220 BPM.',
    'Seed außerhalb des gültigen Bereichs.':'Seed is outside the valid range.',
    'Ungültige Taktzahl.':'Invalid number of bars.','Ungültiger Akkord.':'Invalid chord.',
    'Jeder Takt muss vier Viertelschläge enthalten.':'Every bar must contain four quarter-note beats.',
    'Ungültige Begleitung.':'Invalid accompaniment.','Ungültige Griffposition.':'Invalid fingering.',
    'TAB und Tonhöhe stimmen nicht überein.':'TAB and pitch do not match.',
    'Falsche Notenschreibweise.':'Incorrect note spelling.','Nicht unterstützter Rhythmus.':'Unsupported rhythm.',
    'Kein spielbarer Fingersatz gefunden.':'No playable fingering was found.',
    'Ein zusätzlicher Schlusstakt hält den Grundton aus. Bei eigener Folge ist dies der letzte Akkord.':'An additional closing bar sustains the root. For a custom progression, it uses the final chord.',
    'Die Projektdatei ist zu groß.':'The project file is too large.','Unbekanntes Projektformat.':'Unknown project format.',
    'Ungültige Mischereinstellungen.':'Invalid mixer settings.',
    'Die Datei ist kein gültiges Walking-Bass-Trainer-Projekt.':'This is not a valid Walking Bass Trainer project.',
    'Kein Audio-Ausgabegerät gefunden. Bitte Lautsprecher oder Kopfhörer verbinden.':'No audio output device found. Please connect speakers or headphones.',
    'Das Ausgabegerät unterstützt kein Stereo-Audio mit 48 kHz / Float. Bitte ein anderes Windows-Ausgabegerät wählen.':'The output device does not support 48 kHz float stereo audio. Please choose another Windows output device.',
    'GP5-Prüfung: Tempo oder Spuren stimmen nicht.':'GP5 check: tempo or tracks do not match.',
    'GP5-Prüfung: Falsche Bassstimmung.':'GP5 check: incorrect bass tuning.',
    'GP5-Prüfung: Falsche Taktzahl.':'GP5 check: incorrect number of bars.',
    'GP5-Prüfung: Falsche Taktlänge.':'GP5 check: incorrect bar length.',
    'GP5-Prüfung: Die Basslinie wurde verändert.':'GP5 check: the bassline was changed.',
    'GP5-Prüfung: Die Begleitung stimmt nicht überein.':'GP5 check: accompaniment does not match.',
}
for n in (4,7,12,17,24):EN[f'Bis Bund {n}']=f'Up to fret {n}'
LEGEND_DE='<span style="color:#86dcb7">● Grundton</span> &nbsp; <span style="color:#dbe5e4">● Akkordton</span> &nbsp; <span style="color:#a9b7ff">● Verbindungston</span> &nbsp; <span style="color:#ffc08a">● Annäherung</span>'
EN[LEGEND_DE]='<span style="color:#86dcb7">● Root</span> &nbsp; <span style="color:#dbe5e4">● Chord tone</span> &nbsp; <span style="color:#a9b7ff">● Passing tone</span> &nbsp; <span style="color:#ffc08a">● Approach</span>'

def tr(source, language='de', **values):
    translated=EN.get(source,source) if language=='en' else source
    return translated.format(**values) if values else translated

def message(text,language='de'):
    """Translate domain notices/errors without changing canonical project data."""
    text=str(text)
    if language!='en':return text
    if text in EN:return EN[text]
    patterns=[
        (r'„(.*)“ ist kein unterstützter Akkord\. Beispiele: C, Cm, C7, Cmaj7, Cm7\. Ein Akkord pro Takt; trenne mit \| oder Leerzeichen\.',lambda m:f'“{m[1]}” is not a supported chord. Examples: C, Cm, C7, Cmaj7, Cm7. One chord per bar; separate with | or spaces.'),
        (r'Takt (\d+): Die Bundgrenze verhindert einen Halbton zum Ziel\. Stattdessen wird ein Akkordton verwendet\.',lambda m:f'Bar {m[1]}: the fret limit prevents a semitone approach to the target. A chord tone is used instead.'),
        (r'Die Audioausgabe wurde unterbrochen \((.*)\)\. Bitte das Ausgabegerät prüfen\.',lambda m:f'Audio output was interrupted ({m[1]}). Please check the output device.'),
    ]
    for pattern,render in patterns:
        m=re.fullmatch(pattern,text)
        if m:return render(m)
    # Operating-system messages may use the OS language. Show an English
    # explanation with its error code instead of leaking mixed-language UI.
    code=re.search(r'\[(?:WinError|Errno) [^\]]+\]',text)
    return 'The operation could not be completed. Check the input, file permissions and output device.'+(f' {code[0]}' if code else '')
