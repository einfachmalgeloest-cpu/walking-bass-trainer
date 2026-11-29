THEORY = '''
<html><head><style>
body {font-family:'Segoe UI'; color:#223844; font-size:12pt; line-height:1.5; margin:24px;}
h1 {color:#087d70;font-size:23pt;} h2 {color:#087d70;font-size:17pt;margin-top:28px;}
p {margin-bottom:14px;} table {border-collapse:collapse;} td,th {padding:9px 18px;text-align:left;border-bottom:1px solid #d3dfdd;}
th {background:#eaf5ef;} .hint {background:#eaf5ef;padding:16px;}
</style></head><body>
<h1>Vom Akkord zur Basslinie</h1>
<p>Ein Akkordsymbol zeigt dir, welche Töne zur gerade klingenden Harmonie gehören.
Eine Walking-Basslinie macht diese Harmonie hörbar und verbindet sie mit dem nächsten Akkord.
In diesen Übungen spielst du eine Note pro Viertelschlag.</p>
<h2>1 · Die Bausteine des Akkords</h2>
<p>Die Zahlen beschreiben Intervalle zum Grundton, nicht die Bünde auf deinem Bass.
Eine große Terz liegt vier Halbtöne über dem Grundton, eine kleine Terz drei.
Die reine Quinte liegt sieben Halbtöne darüber. Ein Bund entspricht einem Halbton.</p>
<table><tr><th>Akkord</th><th>Formel</th><th>Beispiel in C (international)</th></tr>
<tr><td>Dur</td><td>1 · 3 · 5</td><td>C · E · G</td></tr>
<tr><td>Moll (m)</td><td>1 · b3 · 5</td><td>C · Eb · G</td></tr>
<tr><td>Dominantsept (7)</td><td>1 · 3 · 5 · b7</td><td>C · E · G · Bb</td></tr>
<tr><td>Große Septime (maj7)</td><td>1 · 3 · 5 · 7</td><td>C · E · G · B</td></tr>
<tr><td>Mollsept (m7)</td><td>1 · b3 · 5 · b7</td><td>C · Eb · G · Bb</td></tr></table>
<p>Die kleine Septime (b7) liegt zehn Halbtöne über dem Grundton, die große Septime (7) elf.
<b>C7 und Cmaj7 sind deshalb unterschiedliche Akkorde.</b></p>
<h2>2 · Akkordtöne und Skalentöne</h2>
<p>Akkordtöne geben der Linie harmonischen Halt. Töne einer passenden Skala können die Lücken verbinden.
Der Generator verwendet als Ausgangsmaterial Ionisch für Dur/maj7, Dorisch für Moll/m7 und Mixolydisch für Dominantseptakkorde.
Das sind praktische Startmöglichkeiten; eine Melodie oder ein bestimmter Stil kann anderes Material nahelegen.</p>
<p>Beim Blues in C klingen hier C7, F7 und G7. Ihre Akkordtöne sind nicht alle in C-Dur enthalten:
C7 braucht Bb, F7 braucht Eb. Richte deine Tonwahl deshalb am jeweiligen Akkord aus.</p>
<h2>3 · Vier Schläge sinnvoll füllen</h2>
<p><b>1:</b> Grundton des aktuellen Akkords.<br><b>2:</b> Akkordton oder Verbindungston.<br>
<b>3:</b> Weiterer Akkordton.<br><b>4:</b> Annäherung an den nächsten Grundton.</p>
<p>Das ist eine vereinfachte Lernregel. Fortgeschrittene Linien können andere Akkordtöne auf der 1 verwenden,
rhythmisch variieren oder Töne umspielen. Spiele zuerst gleichmäßige Viertel; sie werden nicht als lang-kurz-Paare gespielt.</p>
<h2>4 · Der Halbton vor dem Ziel</h2>
<p>Ein chromatischer Annäherungston liegt genau einen Halbton unter oder über dem Ziel.
Beispiel: <b>F · A · C · B | C</b> über F7 → C7.
Das internationale B (deutsches H) gehört nicht zu F7, zieht aber zum folgenden C.
Auf dem Bass: A-Saite, Bund 2 → Bund 3.</p>
<p>Höre immer auch die folgende 1. Die Spannung bekommt durch ihre Auflösung einen Sinn.
Die App berücksichtigt dafür die tatsächliche Oktave, nicht nur den Notennamen.</p>
<h2>5 · TAB und Notenschrift</h2>
<p>Die TAB hat vier Linien: <b>G oben, dann D, A, E unten</b>. Eine Zahl ist ein Bund, 0 bedeutet leere Saite.
Eine 3 auf der A-Linie bezeichnet C. Der Bass klingt eine Oktave tiefer, als die Standardnotation zeigt.
Die Notenansicht schreibt Vorzeichen ausdrücklich an die Note; am Taktstrich werden sie zurückgesetzt.</p>
<p>Eine ausgefüllte Note mit Hals ist hier ein Viertel. Der offene Notenkopf im zusätzlichen Schlusstakt ist eine ganze Note:
halte sie vier Schläge. Die GP5-Datei überträgt dieselben klingenden Tonhöhen und Griffpositionen.</p>
<h2>6 · B oder H?</h2>
<p><b>International: B = deutsches H; Bb = deutsches B.</b><br>
Weitere Beispiele: C# = Cis, Db = Des, Eb = Es, F# = Fis, Ab = As.
Die Anzeige lässt sich umstellen. Bei eigenen Akkorden gilt die aktuell gewählte Schreibweise.
Intern werden Projekte immer eindeutig in internationaler Schreibweise gespeichert.</p>
<h2>7 · So übst du</h2>
<p>Beginne mit Grundtönen und zähle die Form laut mit. Wechsle zu Akkordtönen und benenne ihre Funktionen.
Höre dann die Walking-Variante. Klicke eine Note an, um ihre tatsächliche Rolle zu lesen.
Schalte den Bass stumm und spiele selbst zur Begleitung. Übe schwierige Übergänge mit dem Taktbereich in einer Schleife.</p>
<p>Dämpfe unbenutzte Saiten mit beiden Händen. Spiele entspannt; kleine Lagenwechsel sind besser als verkrampftes Spreizen.
Erhöhe das Tempo erst nach mehreren sicheren Durchgängen. Variiere danach zunächst nur eine Note.</p>
<p class="hint"><b>Eigene Varianten verstehen:</b> Gleicher Seed und gleiche Einstellungen erzeugen dieselbe Übung.
„Neue Variante“ ändert den Seed. Die Bundgrenze beeinflusst sowohl die Tonhöhen als auch die Griffpositionen.</p>
</body></html>
'''

THEORY_EN = THEORY[:THEORY.index('<h1>')] + '''
<h1>From chords to a bassline</h1>
<p>A chord symbol tells you which notes belong to the current harmony. A walking bassline makes that harmony audible and connects it to the next chord. In these exercises, play one note on every quarter-note beat.</p>
<h2>1 · The building blocks of a chord</h2>
<p>The numbers describe intervals above the root, not frets on your bass. A major third is four semitones above the root; a minor third is three. A perfect fifth is seven semitones above the root. One fret equals one semitone.</p>
<table><tr><th>Chord</th><th>Formula</th><th>Example in C (international)</th></tr>
<tr><td>Major</td><td>1 · 3 · 5</td><td>C · E · G</td></tr>
<tr><td>Minor (m)</td><td>1 · b3 · 5</td><td>C · Eb · G</td></tr>
<tr><td>Dominant seventh (7)</td><td>1 · 3 · 5 · b7</td><td>C · E · G · Bb</td></tr>
<tr><td>Major seventh (maj7)</td><td>1 · 3 · 5 · 7</td><td>C · E · G · B</td></tr>
<tr><td>Minor seventh (m7)</td><td>1 · b3 · 5 · b7</td><td>C · Eb · G · Bb</td></tr></table>
<p>A minor seventh (b7) is ten semitones above the root; a major seventh (7) is eleven. <b>C7 and Cmaj7 are different chords.</b></p>
<h2>2 · Chord tones and scale tones</h2>
<p>Chord tones give the line harmonic stability. Notes from a suitable scale can connect the gaps. The generator starts with Ionian for major/maj7, Dorian for minor/m7, and Mixolydian for dominant sevenths. These are practical starting points; a melody or a particular style may suggest different material.</p>
<p>This C blues uses C7, F7 and G7. Their chord tones are not all in C major: C7 needs Bb, while F7 needs Eb. Choose notes according to the current chord.</p>
<h2>3 · Making four beats work</h2>
<p><b>1:</b> Root of the current chord.<br><b>2:</b> Chord tone or passing tone.<br><b>3:</b> Another chord tone.<br><b>4:</b> Approach to the next root.</p>
<p>This is a simplified learning rule. Advanced lines can use other chord tones on beat 1, vary the rhythm, or surround a target note. Start with even quarter notes, not long-short pairs.</p>
<h2>4 · One semitone before the target</h2>
<p>A chromatic approach note is exactly one semitone below or above its target. Example: <b>F · A · C · B | C</b> over F7 → C7. International B (German H) is not a chord tone of F7, but it leads to the following C. On the bass: A string, fret 2 → fret 3.</p>
<p>Always listen to the following beat 1 as well. Resolution gives the tension its meaning. The app takes the actual octave into account, not just the note name.</p>
<h2>5 · TAB and standard notation</h2>
<p>TAB has four lines: <b>G at the top, then D, A and E at the bottom</b>. Numbers are frets; 0 is an open string. A 3 on the A line means C. Bass sounds an octave lower than standard notation shows. Accidentals are written explicitly and reset at each barline.</p>
<p>A filled notehead with a stem is a quarter note here. The open notehead in the extra closing bar is a whole note: hold it for four beats. The GP5 file contains the same sounding pitches and fingerings.</p>
<h2>6 · B or H?</h2>
<p><b>International B = German H; international Bb = German B.</b><br>Other examples: C# = Cis, Db = Des, Eb = Es, F# = Fis, Ab = As. Change note spelling independently of the interface language. Custom chords use the selected spelling convention. Internally, projects always store unambiguous international names.</p>
<h2>7 · How to practise</h2>
<p>Start with roots and count the form aloud. Move to chord tones and name their functions. Then listen to the walking version. Click a note to read about its actual role. Mute the bass and play along with the accompaniment. Loop a short bar range to practise difficult transitions.</p>
<p>Mute unused strings with both hands. Stay relaxed; small position shifts are better than strained stretches. Increase the tempo after several confident repetitions. Then start by changing just one note.</p>
<p class="hint"><b>Understanding variations:</b> The same seed and settings produce the same exercise. “New variation” changes the seed. The fret limit affects both pitches and fingerings.</p>
</body></html>
'''
