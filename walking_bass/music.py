"""Musical model, spelling, reproducible composition and portable project files.

All stored note names use international spelling. MIDI pitches are sounding
pitches. The notation view alone adds the conventional octave for bass guitar.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, field
from pathlib import Path
import json
import math
import random
import re

TUNING = (43, 38, 33, 28)  # G2, D2, A1, E1, highest string first
KEYS = ('C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B')
LETTERS = 'CDEFGAB'
NATURAL = dict(zip(LETTERS, (0, 2, 4, 5, 7, 9, 11)))
FORMULAS = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10),
            'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10)}
DEGREES = {0: 0, 3: 2, 4: 2, 7: 4, 10: 6, 11: 6}
FUNCTIONS = {0: 'der Grundton', 3: 'die kleine Terz', 4: 'die große Terz',
             7: 'die reine Quinte', 10: 'die kleine Septime', 11: 'die große Septime'}


def pitch_class(name: str) -> int:
    return (NATURAL[name[0]] + name[1:].count('#') - name[1:].count('b')) % 12


def spell_interval(root: str, semitones: int, steps: int) -> str:
    letter = LETTERS[(LETTERS.index(root[0]) + steps) % 7]
    target = (pitch_class(root) + semitones) % 12
    alter = (target - NATURAL[letter] + 6) % 12 - 6
    return letter + ('#' * alter if alter >= 0 else 'b' * -alter)


def display_name(name: str, german: bool = False) -> str:
    if not german:
        return name
    if name == 'B': return 'H'
    if name == 'Bb': return 'B'
    flats = {'Db': 'Des', 'Eb': 'Es', 'Gb': 'Ges', 'Ab': 'As', 'Cb': 'Ces', 'Fb': 'Fes'}
    if name in flats: return flats[name]
    letter = 'H' if name[0] == 'B' else name[0]
    return letter + 'is' * name[1:].count('#') + 'es' * name[1:].count('b')


@dataclass(frozen=True)
class Chord:
    root: str
    quality: str = '7'

    @property
    def pc(self): return pitch_class(self.root)

    @property
    def intervals(self): return FORMULAS[self.quality]

    @property
    def pcs(self): return tuple((self.pc + n) % 12 for n in self.intervals)

    def name(self, german=False): return display_name(self.root, german) + self.quality

    def spelling(self, pc):
        interval = (pc - self.pc) % 12
        if interval not in self.intervals: raise ValueError('Kein Akkordton')
        return spell_interval(self.root, interval, DEGREES[interval])

    def scale(self):
        intervals = (0, 2, 3, 5, 7, 9, 10) if self.quality in ('m', 'm7') else (
            (0, 2, 4, 5, 7, 9, 10) if self.quality == '7' else (0, 2, 4, 5, 7, 9, 11))
        return {(self.pc + v) % 12: spell_interval(self.root, v, i) for i, v in enumerate(intervals)}


def parse_chord(token: str, german=False) -> Chord:
    original = token
    token = token.strip().replace('♯', '#').replace('♭', 'b').replace('Δ7', 'maj7')
    aliases = {'Cis':'C#', 'Des':'Db', 'Dis':'D#', 'Es':'Eb', 'Eis':'E#', 'Fes':'Fb',
               'Fis':'F#', 'Ges':'Gb', 'Gis':'G#', 'As':'Ab', 'Ais':'A#', 'Ces':'Cb', 'His':'B#', 'H':'B'}
    for alias in sorted(aliases, key=len, reverse=True):
        if token.startswith(alias):
            token = aliases[alias] + token[len(alias):]
            break
    else:
        if german and re.match(r'^B(?:maj7|m7|7|m)?$', token): token = 'Bb' + token[1:]
    m = re.fullmatch(r'([A-G](?:#{1,2}|b{1,2})?)(maj7|m7|7|m)?', token)
    if not m:
        raise ValueError(f'„{original}“ ist kein unterstützter Akkord. Beispiele: C, Cm, C7, Cmaj7, Cm7. Ein Akkord pro Takt; trenne mit | oder Leerzeichen.')
    return Chord(m.group(1), m.group(2) or '')


def parse_progression(text: str, german=False) -> list[Chord]:
    tokens = [s for s in re.split(r'[\s|,;]+', text.strip()) if s]
    if not 1 <= len(tokens) <= 32:
        raise ValueError('Bitte 1 bis 32 Akkorde eingeben, ein Akkord pro Takt.')
    return [parse_chord(t, german) for t in tokens]


@dataclass
class Config:
    key: str = 'C'
    template: str = 'blues'
    level: str = 'walking'
    seed: int = 2026
    max_fret: int = 7
    ending: str = 'loop'
    custom: str = 'Dm7 | G7 | Cmaj7 | Cmaj7'
    tempo: int = 72
    german: bool = False

    def validate(self):
        if self.key not in KEYS: raise ValueError('Unbekannte Tonart.')
        if self.template not in ('blues', 'ii-v-i', 'custom'): raise ValueError('Unbekannte Akkordvorlage.')
        if self.level not in ('roots', 'chords', 'walking'): raise ValueError('Unbekannte Lernstufe.')
        if self.ending not in ('loop', 'resolve'): raise ValueError('Unbekannte Schlussart.')
        if not 4 <= self.max_fret <= 24: raise ValueError('Die maximale Bundzahl muss zwischen 4 und 24 liegen.')
        if not 40 <= self.tempo <= 220: raise ValueError('Das Tempo muss zwischen 40 und 220 BPM liegen.')
        if not 0 <= self.seed <= 2_000_000_000: raise ValueError('Seed außerhalb des gültigen Bereichs.')


def progression(config: Config) -> list[Chord]:
    if config.template == 'custom': return parse_progression(config.custom)  # stored canonically
    root = config.key
    if config.template == 'blues':
        i = Chord(root, '7'); iv = Chord(spell_interval(root, 5, 3), '7'); v = Chord(spell_interval(root, 7, 4), '7')
        return [i]*4 + [iv]*2 + [i]*2 + [v, iv, i, v]
    ii = Chord(spell_interval(root, 2, 1), 'm7'); v = Chord(spell_interval(root, 7, 4), '7'); i = Chord(root, 'maj7')
    return [ii, v, i, i]


@dataclass
class Note:
    midi: int
    string: int
    fret: int
    spelling: str
    role: str
    beats: int = 1
    target_midi: int | None = None


@dataclass
class Bar:
    chord: Chord
    notes: list[Note]
    piano: list[int]
    closing: bool = False


@dataclass
class Exercise:
    config: Config
    bars: list[Bar]
    notices: list[str] = field(default_factory=list)

    @property
    def notes(self): return [n for b in self.bars for n in b.notes]

    def validate(self):
        self.config.validate()
        if not 1 <= len(self.bars) <= 33: raise ValueError('Ungültige Taktzahl.')
        for b in self.bars:
            if b.chord.quality not in FORMULAS or not re.fullmatch(r'[A-G](?:#{1,2}|b{1,2})?', b.chord.root): raise ValueError('Ungültiger Akkord.')
            if sum(n.beats for n in b.notes) != 4: raise ValueError('Jeder Takt muss vier Viertelschläge enthalten.')
            if len(b.piano) != 4 or any(not 48 <= p <= 83 or p%12 not in b.chord.pcs for p in b.piano): raise ValueError('Ungültige Begleitung.')
            for n in b.notes:
                if not 1 <= n.string <= 4 or not 0 <= n.fret <= self.config.max_fret: raise ValueError('Ungültige Griffposition.')
                if TUNING[n.string-1] + n.fret != n.midi: raise ValueError('TAB und Tonhöhe stimmen nicht überein.')
                if not re.fullmatch(r'[A-G](?:#{1,2}|b{1,2})?', n.spelling) or pitch_class(n.spelling) != n.midi%12: raise ValueError('Falsche Notenschreibweise.')
                if n.beats not in (1, 4): raise ValueError('Nicht unterstützter Rhythmus.')


def _choose(rng, scored):
    scored.sort(key=lambda item: item[0]);best=scored[:12]
    base = best[0][0]
    return rng.choices([x[1] for x in best], weights=[math.exp(-(x[0]-base)/2.8) for x in best], k=1)[0]


def _root_path(chords, available, rng, loop):
    opts = [[p for p in available if p%12 == c.pc and p <= 48] for c in chords]
    results=[]
    # A small cyclic Viterbi search chooses a playable register before filling beats.
    for first in opts[0]:
        states={first: ((first-36)**2*.035+rng.random()*1.5, [first])}
        for choices in opts[1:]:
            new={}
            for p in choices:
                cost,path=min((cost+abs(p-prev)*.45+max(0,abs(p-prev)-7)**2+(p-36)**2*.02+rng.random()*1.7,path+[p]) for prev,(cost,path) in states.items())
                new[p]=(cost,path)
            states=new
        for last,(cost,path) in states.items():
            if loop: cost+=abs(last-first)*.45+max(0,abs(last-first)-7)**2
            results.append((cost,path))
    return _choose(rng, results)


def _fingerings(pitches, max_fret):
    states={}
    for i,pitch in enumerate(pitches):
        options=[(s+1,pitch-v) for s,v in enumerate(TUNING) if 0 <= pitch-v <= max_fret]
        new={}
        for pos in options:
            s,f=pos
            local=f*.09+(0.12 if f==0 else 0)
            if i==0:new[pos]=(local,[pos]);continue
            candidates=[]
            for (ps,pf),(cost,path) in states.items():
                shift=abs(f-pf) if f and pf else 0
                candidates.append((cost+shift*.65+max(0,shift-4)**2+abs(s-ps)*.6+local,path+[pos]))
            new[pos]=min(candidates,key=lambda item:item[0])
        if not new: raise ValueError('Kein spielbarer Fingersatz gefunden.')
        states=new
    return min(states.values(),key=lambda item:item[0])[1]


def piano_voicing(chord: Chord) -> list[int]:
    pcs=list(chord.pcs)
    if len(pcs)==3:pcs.append(chord.pc)
    # Four distinct sounding notes, always above the bass register.
    notes=[]
    for i,pc in enumerate(pcs):
        n=48+(pc-48)%12
        while n in notes or (notes and n <= notes[-1]):n+=12
        notes.append(n)
    while max(notes)>83:
        notes[-1]-=12;notes.sort()
    return notes


def generate(config: Config) -> Exercise:
    config.validate();rng=random.Random(config.seed);chords=progression(config)
    closing=None
    if config.ending=='resolve':
        closing=(Chord(config.key,'7') if config.template=='blues' else Chord(config.key,'maj7') if config.template=='ii-v-i' else chords[-1])
        chords=chords+[closing]
    available=sorted({v+f for v in TUNING for f in range(config.max_fret+1) if v+f<=55})
    roots=_root_path(chords,available,rng,config.ending=='loop')
    bars=[];notices=[];all_pitches=[]
    for i,c in enumerate(chords):
        r=roots[i];is_close=closing is not None and i==len(chords)-1
        next_r=roots[(i+1)%len(roots)]
        if is_close:
            pitches=[r];roles=['root']
        elif config.level=='roots':
            pitches=[r]*4;roles=['root']*4
        elif config.level=='chords':
            pitches=[r]
            for interval in (*c.intervals[1:],12)[:3]:
                choices=[n for n in available if n%12==(c.pc+interval)%12]
                pitches.append(_choose(rng,[(abs(n-pitches[-1])+max(0,abs(n-pitches[-1])-7)**2,n) for n in choices]))
            roles=['root']+['chord']*3
        else:
            thirds=[p for p in available if p%12 in c.pcs]
            seconds=[p for p in available if p%12 in c.scale()]
            approaches=[p for p in (next_r-1,next_r+1) if p in available]
            if not approaches:
                approaches=thirds;notices.append(f'Takt {i+1}: Die Bundgrenze verhindert einen Halbton zum Ziel. Stattdessen wird ein Akkordton verwendet.')
            candidates=[]
            for two in seconds:
                for three in thirds:
                    for four in approaches:
                        path=[r,two,three,four]
                        jumps=[abs(b-a) for a,b in zip(path,path[1:]+[next_r])]
                        cost=sum(jumps)+sum(max(0,x-5)**2*2 for x in jumps)
                        cost+=sum(2.8 for a,b in zip(path,path[1:]) if a==b)
                        cost+=5 if three%12==c.pc else 0  # beat 3 should add harmonic information
                        cost+=.5 if two%12 not in c.pcs else 0
                        cost+=max(0,max(path)-47)*.3
                        candidates.append((cost,path))
            pitches=_choose(rng,candidates)
            roles=['root','chord' if pitches[1]%12 in c.pcs else 'passing','chord',
                   'approach' if abs(pitches[3]-next_r)==1 else 'chord']
        notes=[]
        for j,(p,role) in enumerate(zip(pitches,roles)):
            if role=='approach':
                target=chords[(i+1)%len(chords)].root
                step=1 if p>next_r else -1
                spelling=spell_interval(target,step,step)
                # Extremely theoretical spellings are less useful than a readable chromatic name.
                if len(spelling)>3:spelling=next((k for k in KEYS if pitch_class(k)==p%12),'C')
            elif p%12 in c.pcs:spelling=c.spelling(p%12)
            else:spelling=c.scale()[p%12]
            notes.append(Note(p,1,0,spelling,role,4 if is_close else 1,next_r if role=='approach' else None))
        bars.append(Bar(c,notes,piano_voicing(c),is_close));all_pitches+=pitches
    fingers=_fingerings(all_pitches,config.max_fret)
    exercise=Exercise(config,bars,notices)
    for n,(s,f) in zip(exercise.notes,fingers):n.string=s;n.fret=f
    if closing is not None:notices.append('Ein zusätzlicher Schlusstakt hält den Grundton aus. Bei eigener Folge ist dies der letzte Akkord.')
    exercise.validate();return exercise


def explain(exercise: Exercise, bar_index: int, note_index: int, german=False, language='de') -> str:
    bar=exercise.bars[bar_index];note=bar.notes[note_index];name=display_name(note.spelling,german)
    interval=(note.midi-bar.chord.pc)%12
    if language=='en':
        functions={0:'the root',3:'the minor third',4:'the major third',7:'the perfect fifth',10:'the minor seventh',11:'the major seventh'}
        beat=1+sum(n.beats for n in bar.notes[:note_index])
        lines=[f'{name} · Bar {bar_index+1}, beat {beat} · {("G","D","A","E")[note.string-1]} string, fret {note.fret}.']
        if interval in bar.chord.intervals:lines.append(f'{name} is {functions[interval]} of {bar.chord.name(german)}.')
        else:lines.append(f'{name} is not a chord tone of {bar.chord.name(german)}.')
        if note.role=='approach':
            target=exercise.bars[(bar_index+1)%len(exercise.bars)].notes[0]
            direction='below' if note.midi<target.midi else 'above'
            lines.append(f'This note is one semitone {direction} the following {display_name(target.spelling,german)} and resolves to it on the next beat 1.')
        elif note.role=='passing':lines.append('As a note from the scale chosen for this chord, it connects chord tones on a weaker beat.')
        elif note.role=='root':lines.append('The root makes the chord clear. This is the simplified starting rule for these exercises.')
        if note.beats==4:lines.append('Hold this closing note for four quarter-note beats.')
        return '\n'.join(lines)
    lines=[f'{name} · Takt {bar_index+1}, Zählzeit {1+sum(n.beats for n in bar.notes[:note_index])} · {("G","D","A","E")[note.string-1]}-Saite, Bund {note.fret}.']
    if interval in bar.chord.intervals:lines.append(f'{name} ist {FUNCTIONS[interval]} von {bar.chord.name(german)}.')
    else:lines.append(f'{name} gehört nicht zu den Akkordtönen von {bar.chord.name(german)}.')
    if note.role=='approach':
        target=exercise.bars[(bar_index+1)%len(exercise.bars)].notes[0]
        direction='unter' if note.midi<target.midi else 'über'
        lines.append(f'Der Ton liegt einen Halbton {direction} dem folgenden {display_name(target.spelling,german)} und löst sich auf der nächsten 1 dorthin auf.')
    elif note.role=='passing':lines.append('Als Ton der zum Akkord gewählten Skala verbindet er auf der schwächeren Zählzeit die Akkordtöne.')
    elif note.role=='root':lines.append('Der Grundton macht den Akkord besonders deutlich. Das ist die vereinfachte Ausgangsregel für diese Übungen.')
    if note.beats==4:lines.append('Diesen Schlusston hältst du vier Viertelschläge lang.')
    return '\n'.join(lines)


def save_project(path: str | Path, exercise: Exercise, mixer: dict | None=None):
    exercise.validate()
    data={'format':'walking-bass-trainer','version':1,'exercise':asdict(exercise),'mixer':mixer or {}}
    path=Path(path);temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8');temp.replace(path)


def load_project(path: str | Path) -> tuple[Exercise,dict]:
    path=Path(path)
    if path.stat().st_size>2_000_000:raise ValueError('Die Projektdatei ist zu groß.')
    try:
        d=json.loads(path.read_text(encoding='utf-8-sig'))
        if d['format']!='walking-bass-trainer' or d['version']!=1:raise ValueError('Unbekanntes Projektformat.')
        e=d['exercise'];config=Config(**e['config'])
        bars=[Bar(Chord(**b['chord']),[Note(**n) for n in b['notes']],b['piano'],b.get('closing',False)) for b in e['bars']]
        result=Exercise(config,bars,e.get('notices',[]));result.validate()
        mixer=d.get('mixer',{})
        if not isinstance(mixer,dict):raise ValueError('Ungültige Mischereinstellungen.')
        return result,mixer
    except (KeyError,TypeError,json.JSONDecodeError) as exc:
        raise ValueError('Die Datei ist kein gültiges Walking-Bass-Trainer-Projekt.') from exc
