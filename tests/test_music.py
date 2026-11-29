import json
from dataclasses import asdict
import pytest
import guitarpro
from walking_bass.music import Config, KEYS, TUNING, Chord, generate, parse_chord, parse_progression, pitch_class, display_name, explain, save_project, load_project
from walking_bass.export_gp import export_gp5


@pytest.mark.parametrize('key',KEYS)
@pytest.mark.parametrize('template',['blues','ii-v-i'])
@pytest.mark.parametrize('seed',[1,42,29017])
@pytest.mark.parametrize('max_fret',[4,7,12,17,24])
def test_all_keys_registers_and_actual_approaches(key,template,seed,max_fret):
    ex=generate(Config(key=key,template=template,seed=seed,max_fret=max_fret))
    for i,bar in enumerate(ex.bars):
        assert len(bar.notes)==4
        assert bar.notes[0].midi%12==bar.chord.pc
        assert bar.notes[2].midi%12 in bar.chord.pcs
        next_root=ex.bars[(i+1)%len(ex.bars)].notes[0].midi
        assert abs(bar.notes[3].midi-next_root)==1
        for note in bar.notes:
            assert TUNING[note.string-1]+note.fret==note.midi
            assert 0<=note.fret<=max_fret
            assert pitch_class(note.spelling)==note.midi%12
        assert max(abs(b.midi-a.midi) for a,b in zip(bar.notes,bar.notes[1:]))<=12


@pytest.mark.parametrize('level',['roots','chords','walking'])
@pytest.mark.parametrize('template',['blues','ii-v-i','custom'])
def test_resolved_ending(level,template):
    ex=generate(Config(key='F#',template=template,level=level,ending='resolve'))
    close=ex.bars[-1]
    assert close.closing and len(close.notes)==1 and close.notes[0].beats==4
    if level=='walking':assert abs(ex.bars[-2].notes[-1].midi-close.notes[0].midi)==1


def test_reproducible_and_not_a_fixed_transposition():
    c=Config(seed=72)
    assert asdict(generate(c))==asdict(generate(c))
    lines={tuple(n.midi for n in generate(Config(seed=s)).notes) for s in range(10)}
    assert len(lines)>=8
    c_line=[n.midi for n in generate(Config(key='C',seed=72)).notes]
    d_line=[n.midi for n in generate(Config(key='D',seed=72)).notes]
    assert len(set(b-a for a,b in zip(c_line,d_line)))>1


def test_spelling_and_german_custom_chords():
    assert parse_chord('B7',True)==Chord('Bb','7')
    assert parse_chord('Hmaj7',True)==Chord('B','maj7')
    assert parse_chord('Fis7',True)==Chord('F#','7')
    assert parse_chord('B7')==Chord('B','7')
    assert Chord('F#','maj7').spelling(5)=='E#'
    assert Chord('Db','m7').spelling(4)=='Fb'
    assert display_name('Bb',True)=='B'
    assert display_name('B',True)=='H'
    with pytest.raises(ValueError):parse_progression('C7 | Unsinn | G7')
    with pytest.raises(ValueError):parse_progression('')


@pytest.mark.parametrize('quality',['','m','7','maj7','m7'])
def test_custom_types_and_explanations(quality):
    ex=generate(Config(template='custom',custom=f'F#{quality} | Cb{quality} | Eb{quality}'))
    for i,bar in enumerate(ex.bars):
        for j,n in enumerate(bar.notes):
            assert n.spelling in explain(ex,i,j)
            if n.role=='approach':assert 'Halbton' in explain(ex,i,j)


@pytest.mark.parametrize('key',KEYS)
@pytest.mark.parametrize('ending',['loop','resolve'])
def test_actual_gp5_export_and_project_roundtrip(key,ending,tmp_path):
    ex=generate(Config(key=key,seed=915,ending=ending,german=True))
    path=export_gp5(ex,tmp_path/'test.gp5')
    assert b'FICHIER GUITAR PRO v5.10' in path.read_bytes()[:40]
    song=guitarpro.parse(str(path))
    assert [n.realValue for m in song.tracks[0].measures for b in m.voices[0].beats for n in b.notes]==[n.midi for n in ex.notes]
    save_project(tmp_path/'song.wbt.json',ex,{'bass_volume':.3})
    loaded,mix=load_project(tmp_path/'song.wbt.json')
    assert asdict(loaded)==asdict(ex)
    assert mix['bass_volume']==.3


def test_reject_mismatched_tab_in_project(tmp_path):
    ex=generate(Config());save_project(tmp_path/'bad.json',ex)
    d=json.loads((tmp_path/'bad.json').read_text(encoding='utf-8'));d['exercise']['bars'][0]['notes'][0]['fret']+=1
    (tmp_path/'bad.json').write_text(json.dumps(d),encoding='utf-8')
    with pytest.raises(ValueError,match='TAB'):load_project(tmp_path/'bad.json')
