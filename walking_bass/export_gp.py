"""Guitar Pro 5.1 writer with mandatory read-back validation."""
from pathlib import Path
import guitarpro
from guitarpro import models as M
from .music import Exercise, TUNING

KEY_SIGNATURES={'C':0,'Db':-5,'D':2,'Eb':-3,'E':4,'F':-1,'F#':6,'G':1,'Ab':-4,'A':3,'Bb':-2,'B':5}


def export_gp5(exercise: Exercise, path: str | Path, mixer: dict | None=None, language='de') -> Path:
    exercise.validate();mix=mixer or {};config=exercise.config;path=Path(path)
    if path.suffix.lower()!='.gp5':path=path.with_suffix('.gp5')
    song=M.Song(title=f'Walking Bass in {config.key}',subtitle=f'{config.level} - Seed {config.seed}',
                artist='Walking Bass Trainer',music='Original rule-based exercise' if language=='en' else 'Regelbasierte Originaluebung',tempo=config.tempo)
    song.notice=['4-Saiter E A D G. Ein Akkord pro Takt. Bass klingt eine Oktave unter der Notation.',
                 'International: B = deutsches H; Bb = deutsches B.',
                 'Wiedergabeschleife und Einzaehlung werden in Guitar Pro separat eingestellt.']
    if language=='en':song.notice=['4-string bass, E A D G. One chord per bar. Bass sounds one octave below the notation.',
        'International B = German H; international Bb = German B.',
        'Set playback looping and count-in separately in Guitar Pro.']
    song.measureHeaders=[M.MeasureHeader(number=i+1,start=960+i*3840,keySignature=M.KeySignature((KEY_SIGNATURES[config.key],0))) for i in range(len(exercise.bars))]
    song.measureHeaders[-1].hasDoubleBar=True
    bass=M.Track(song,number=1,name='E-Bass - E A D G',strings=[M.GuitarString(i,v) for i,v in enumerate(TUNING,1)],
                 channel=M.MidiChannel(channel=0,effectChannel=1,instrument=33,volume=100),
                 color=M.Color(22,148,129),clefTranspose=12,isMute=not mix.get('bass_enabled',True))
    piano=M.Track(song,number=2,name='Piano - Akkordbegleitung',strings=[M.GuitarString(i,48) for i in range(1,5)],
                  channel=M.MidiChannel(channel=2,effectChannel=3,instrument=0,volume=80),
                  settings=M.TrackSettings(tablature=False,notation=True),color=M.Color(193,114,48),
                  clefTranspose=0,isMute=not mix.get('piano_enabled',True))
    if language=='en':bass.name='Bass - E A D G';piano.name='Piano - Chord accompaniment'
    bass.channel.volume=max(0,min(127,round(float(mix.get('bass_volume',.85))*115)))
    piano.channel.volume=max(0,min(127,round(float(mix.get('piano_volume',.6))*115)))
    song.tracks=[bass,piano]
    for i,bar in enumerate(exercise.bars):
        v=bass.measures[i].voices[0];offset=0
        for j,n in enumerate(bar.notes):
            b=M.Beat(v,status=M.BeatStatus.normal,duration=M.Duration(1 if n.beats==4 else 4),start=960+i*3840+offset*960)
            if j==0:
                b.effect.chord=M.Chord(4,name=bar.chord.name(config.german),newFormat=False,firstFret=0)
            b.notes.append(M.Note(b,string=n.string,value=n.fret,type=M.NoteType.normal,velocity=88,
                                  swapAccidentals='b' in n.spelling))
            v.beats.append(b);offset+=n.beats
        pv=piano.measures[i].voices[0]
        if bar.closing:pattern=[(0,1,bar.piano)]
        else:pattern=[(0,4,[]),(1,8,bar.piano),(1.5,8,[]),(2,4,[]),(3,8,bar.piano),(3.5,8,[])]
        for off,duration,pitches in pattern:
            b=M.Beat(pv,status=M.BeatStatus.normal if pitches else M.BeatStatus.rest,
                     duration=M.Duration(duration),start=int(960+i*3840+off*960))
            for s,pitch in enumerate(sorted(pitches,reverse=True),1):b.notes.append(M.Note(b,string=s,value=pitch-48,type=M.NoteType.normal,velocity=68))
            pv.beats.append(b)
        if i%4==3:bass.measures[i].lineBreak=M.LineBreak.break_;piano.measures[i].lineBreak=M.LineBreak.break_
    # Verify the candidate before replacing an existing user export.
    tmp=path.with_name(path.stem+'.tmp.gp5')
    try:
        guitarpro.write(song,str(tmp),version=(5,1,0))
        restored=guitarpro.parse(str(tmp))
        if restored.tempo!=config.tempo or len(restored.tracks)!=2:raise ValueError('GP5-Prüfung: Tempo oder Spuren stimmen nicht.')
        if [s.value for s in restored.tracks[0].strings]!=list(TUNING):raise ValueError('GP5-Prüfung: Falsche Bassstimmung.')
        for i,bar in enumerate(exercise.bars):
            for track in restored.tracks:
                if len(track.measures)!=len(exercise.bars):raise ValueError('GP5-Prüfung: Falsche Taktzahl.')
                if sum(b.duration.time for b in track.measures[i].voices[0].beats)!=3840:raise ValueError('GP5-Prüfung: Falsche Taktlänge.')
            bs=restored.tracks[0].measures[i].voices[0].beats
            actual=[(b.notes[0].realValue,b.notes[0].string,b.notes[0].value,b.duration.time) for b in bs]
            expected=[(n.midi,n.string,n.fret,n.beats*960) for n in bar.notes]
            if actual!=expected or bs[0].effect.chord.name!=bar.chord.name(config.german):raise ValueError('GP5-Prüfung: Die Basslinie wurde verändert.')
            pbeats=restored.tracks[1].measures[i].voices[0].beats
            sounded=[(b.start-restored.tracks[1].measures[i].start,sorted(n.realValue for n in b.notes)) for b in pbeats if b.notes]
            expected_p=[(0,sorted(bar.piano))] if bar.closing else [(960,sorted(bar.piano)),(2880,sorted(bar.piano))]
            if sounded!=expected_p:raise ValueError('GP5-Prüfung: Die Begleitung stimmt nicht überein.')
        tmp.replace(path)
    finally:
        if tmp.exists():tmp.unlink()
    return path
