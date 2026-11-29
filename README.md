# Walking Bass Trainer

**Free, open-source Windows practice app for four-string electric bass.**
Create playable basslines, hear them with piano accompaniment, and export real Guitar Pro 5 files.

[Deutsch](README_DE.md) · [Detailed English instructions](README_EN.txt) · [License](LICENSE.txt)

## Download and start

Open [Releases](../../releases), download **WalkingBassTrainer-1.1.0-Windows-x64.zip**, extract the entire archive and run `WalkingBassTrainer.exe`.
Keep `_internal` next to the executable. Python and Guitar Pro are not required to run the portable app. Windows x64; the app is unsigned.

## Features

- Deutsch / English interface, theory, explanations and file dialogs; saved language preference.
- Interface language and note spelling are independent: international B/Bb or German H/B.
- Twelve keys; 12-bar blues, II–V–I–I and custom 4/4 progressions.
- Root notes, chord tones and walking bass; reproducible seeds and playable fret limits.
- Notation and TAB with a live note marker and explanations on click.
- 40–220 BPM, count-in, looped bar ranges, separate bass/piano/click switches and volumes.
- Exact `.wbt.json` projects and checked `.gp5` exports with bass and piano tracks.
- Local synthesis; no account, cloud service, sampled instruments or telemetry.

![English practice view](docs/Practice_EN.png)
![German practice view](docs/Practice_DE.png)

## First exercise

Choose C, 12-bar blues and Root notes. Set a slow tempo, press Play, and follow the note marker. Move to Chord tones, then Walking bass. Click a note to understand its function; mute Bass to play along yourself.
Changing the interface language preserves the current exercise and playback. Changing note spelling does not change the sounding notes.

## Run, test and build from source

Windows x64, Python 3.13:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe build_release.py
release\WalkingBassTrainer\WalkingBassTrainer.exe --verify-bundle qa_output
```

The build is created in `release/WalkingBassTrainer/`. `--verify-bundle` performs a bounded check using the real default audio device and saves screenshots/reports in the specified folder.

## Scope

One chord per 4/4 bar; major, minor, 7, maj7 and m7. Simple practice sounds. No swing-eighth engine, MIDI input, PDF export, GPX/GP7/GP8 writing or changing time signatures. GP5 is the Guitar Pro output format. Export contains the entire visible exercise; count-in, click, looping and playback range are app settings.

## Licensing

Original application code, documentation and artwork: **MIT**. Third-party libraries retain their own licenses; see [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
All original third-party license files are preserved in [LICENSES.zip](LICENSES.zip). The portable Windows app includes the unpacked `LICENSES/` directory. The build script also supports the archive in a clean source checkout.
Qt and PyGuitarPro remain unmodified and replaceable; the build keeps the corresponding runtime components separate. No paid or commercial Qt license is required for this LGPL-based distribution.

## Validation

See [PRUEFBERICHT.txt](PRUEFBERICHT.txt): 416 automated tests plus native and portable Windows checks. The GP5 checks use PyGuitarPro, not the commercial Guitar Pro application.
