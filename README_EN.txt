WALKING BASS TRAINER 1.1.0
Offline practice app for four-string electric bass · Windows x64

START THE PORTABLE APP
Extract the entire ZIP into a writable folder, then run WalkingBassTrainer.exe.
Keep the _internal folder beside the EXE. Python, Guitar Pro, a MIDI driver and
external soundfonts are not required. The executable is not digitally signed.

LANGUAGE AND NOTE SPELLING
Use the visible Sprache / Language selector to choose Deutsch or English.
The interface changes immediately, including theory, note explanations, errors
and file dialogs. Changing language does not regenerate or stop your exercise.
The preference is saved in user_data/settings.json beside the app.
Note spelling is separate: International B/Bb or German H/B. The selected spelling
also applies to custom chord input. Internally, projects use international names.

CREATE AN EXERCISE
Select a key, progression and level. Root notes, chord tones and walking bass
provide three starting levels. Choose a 12-bar blues, II-V-I-I in major or enter
1–32 custom chords separated with |. Supported qualities: major, minor, 7, maj7, m7.
Each chord occupies one 4/4 bar. Changing the key transposes an existing custom
progression. The fret range limits each string; it does not force higher frets.
The generator favours a low practice register (E1 to at most G3) and small shifts.
Use New variation to change the seed. The same seed and settings in this version
reproduce the same exercise. These are simplified learning rules, not a style guarantee.

PLAYBACK
Play, Pause and Stop control playback. Ctrl+Space toggles Play/Pause.
Tempo: 40–220 BPM. Changing tempo or playback range stops playback; press Play again.
The visible bassline remains unchanged. Count-in plays four beats before the music.
Select a bar range and enable Loop to repeat it without another count-in.
An excerpt repeats literally; choose the complete form for a composed loop boundary.
With sustained ending adds one whole-note closing bar. Bass, piano and click have
separate switches and live volume controls. Mute Bass to practise with the accompaniment.
The output-device clock drives the green note marker.

NOTATION AND THEORY
Notation and TAB show the same pitches. Standard notation is an octave above
the sounding bass, following bass-guitar convention. Accidentals reset each bar.
TAB has G at the top, then D, A and E. Numbers are frets; 0 is an open string.
Click a note to read its actual chord function or approach to the next root.
Green = root, dark = other chord tone, blue = passing tone, orange = chromatic approach.
A root on another beat can be marked as a chord tone. Understand the theory explains
chord formulas, note names, approaches and a short practice routine.

GUITAR PRO AND PROJECT FILES
Export Guitar Pro / Ctrl+E creates a real GP5 file with bass and piano tracks.
Pitches, fingerings, rhythms, chord names, tempo and bass/piano mixer settings
are copied from the visible exercise. The file is read back and checked before saving.
The entire visible exercise is exported, regardless of playback range. Count-in,
click and looping are app settings; set them separately in Guitar Pro.
The piano plays short chords on beats 2 and 4, or once on 1 in the closing bar.
Save / Ctrl+S creates a .wbt.json project containing the exact line, seed, note names,
fingerings and playback settings. Open project / Ctrl+O restores it.
The last session is saved in user_data/last_session.wbt.json on exit.
Exports default to exports/ beside the app; choose another folder in the dialog.

AUDIO AND LIMITATIONS
The instruments are generated mathematically on your computer: simple practice
sounds, not studio samples. Output uses the Windows default device, 48 kHz float stereo.
If no compatible device is available, the app displays an error. Stop and restart
playback after changing output devices. No cloud API, account or telemetry is used.
This version does not support changing time signatures, swing eighths, multiple
chords per bar, MIDI input, GPX/GP7/GP8 writing or PDF export. GP5 is the export format.

RUN FROM SOURCE / BUILD
Windows x64 and Python 3.13 are required for the Windows build.
From the source folder, run:
  py -3.13 -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
  .\.venv\Scripts\python.exe main.py
Tests:
  .\.venv\Scripts\python.exe -m pytest -q
Portable build:
  .\.venv\Scripts\python.exe build_release.py
The result is release/WalkingBassTrainer/. It keeps replaceable libraries in _internal.
Bundle integration check:
  release\WalkingBassTrainer\WalkingBassTrainer.exe --verify-bundle qa_output
This bounded check also tests the real default audio device and both UI languages.

LICENSES
Original app code and documentation: MIT, see LICENSE.txt.
Third-party components retain their own licenses. Read THIRD_PARTY_NOTICES.txt
and LICENSES/ for their texts and source locations. Qt and Guitar-Pro libraries
are unmodified. Compatible dynamic libraries can be replaced; alternatively replace
packages in the build environment and rebuild. See PRUEFBERICHT.txt for validation.
