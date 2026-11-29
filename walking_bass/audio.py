"""Self-contained additive instruments and a device-clock-driven audio transport.

No sampled instruments, external soundfonts, ffmpeg, MIDI drivers or network.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import math
import numpy as np
from PySide6.QtCore import QObject, QIODevice, QTimer, Signal
from PySide6.QtMultimedia import QtAudio, QAudioFormat, QAudioSink, QMediaDevices
from .music import Exercise

RATE=48000


@dataclass
class Mixer:
    bass_enabled: bool=True
    piano_enabled: bool=True
    click_enabled: bool=True
    bass_volume: float=.85
    piano_volume: float=.60
    click_volume: float=.36

    def load(self, data):
        for name in self.__dataclass_fields__:
            if name in data:
                if name.endswith('enabled'):setattr(self,name,bool(data[name]))
                else:setattr(self,name,max(0.,min(1.,float(data[name]))))


@lru_cache(maxsize=256)
def synth_note(midi: int, frames: int, kind: str) -> np.ndarray:
    t=np.arange(frames,dtype=np.float32)/RATE;dur=frames/RATE;freq=440*2**((midi-69)/12)
    out=np.zeros(frames,dtype=np.float32)
    if kind=='bass':
        for k in range(1,13):out+=(.35+.65*abs(math.sin(k*.21*math.pi)))/k**1.35*np.sin(2*np.pi*freq*k*t)*np.exp(-t*(1.1+k*.35))
        out*=np.minimum(t/.006,1)*np.minimum((dur-t)/.065,1)*.38
    else:
        for k in range(1,9):out+=np.cos(2*np.pi*freq*k*(1+.00004*k*k)*t)*np.exp(-t*(2.7+k*.7))/k**1.7
        out*=np.minimum(t/.004,1)*np.minimum((dur-t)/.07,1)*.11
    return out


@dataclass
class Stems:
    bass: np.ndarray
    piano: np.ndarray
    click: np.ndarray
    count: np.ndarray
    beat_frames: int
    starts: list[int]

    @property
    def length(self):return len(self.bass)


def render_stems(exercise: Exercise) -> Stems:
    exercise.validate();beat=round(RATE*60/exercise.config.tempo);length=len(exercise.bars)*4*beat
    bass=np.zeros(length,np.float32);piano=np.zeros(length,np.float32);click=np.zeros(length,np.float32)
    ct=np.arange(round(.04*RATE),dtype=np.float32)/RATE
    clicks=[(.18*np.sin(2*np.pi*f*ct)*np.exp(-ct*140)).astype(np.float32) for f in (1500,1050)]
    count=np.zeros(4*beat,np.float32)
    for j in range(4):count[j*beat:j*beat+len(clicks[j!=0])]=clicks[j!=0]
    for i,bar in enumerate(exercise.bars):
        base=i*4*beat;cursor=0
        for n in bar.notes:
            dur=max(1,round(n.beats*beat*.94));sig=synth_note(n.midi,dur,'bass');start=base+cursor*beat
            bass[start:start+len(sig)]+=sig;cursor+=n.beats
        offs=[0] if bar.closing else [1,3]
        for off in offs:
            duration=round(beat*(3.6 if bar.closing else .46))
            for pitch in bar.piano:
                sig=synth_note(pitch,duration,'piano');start=base+off*beat;piano[start:start+len(sig)]+=sig
        for off in range(4):
            sig=clicks[off!=0]*.5;start=base+off*beat;click[start:start+len(sig)]+=sig
    return Stems(bass,piano,click,count,beat,[i*4*beat for i in range(len(exercise.bars))])


class MixerStream(QIODevice):
    """QAudioSink pulls interleaved float32 stereo; gains change live."""
    def __init__(self,stems: Stems,mixer: Mixer,count_in: bool,loop: bool,start_bar=0,end_bar=None,parent=None):
        super().__init__(parent);self.stems=stems;self.mixer=mixer;self.loop=loop;self.cursor=0
        self.prefix=len(stems.count) if count_in else 0
        self.start=start_bar*4*stems.beat_frames
        self.end=(end_bar+1)*4*stems.beat_frames if end_bar is not None else stems.length
        self.cycle=self.end-self.start;self.open(QIODevice.OpenModeFlag.ReadOnly)

    def isSequential(self):return True
    def atEnd(self):return not self.loop and self.cursor>=self.prefix+self.cycle
    def bytesAvailable(self):
        available=32768 if self.loop else max(0,(self.prefix+self.cycle-self.cursor)*8)
        return available+super().bytesAvailable()

    def readData(self,maxlen):
        frames=maxlen//8
        if not self.loop:frames=min(frames,max(0,self.prefix+self.cycle-self.cursor))
        if frames<=0:return b''
        times=np.arange(self.cursor,self.cursor+frames,dtype=np.int64);self.cursor+=frames
        result=np.zeros((frames,2),np.float32)
        pre=times<self.prefix
        if pre.any():
            sig=self.stems.count[times[pre]]*.7;result[pre,0]=sig;result[pre,1]=sig
        body=~pre
        if body.any():
            idx=self.start+(times[body]-self.prefix)%self.cycle;m=self.mixer
            b=self.stems.bass[idx]*m.bass_volume if m.bass_enabled else np.zeros(len(idx),np.float32)
            p=self.stems.piano[idx]*m.piano_volume if m.piano_enabled else np.zeros(len(idx),np.float32)
            k=self.stems.click[idx]*m.click_volume if m.click_enabled else 0
            result[body,0]=b*.72+p*.62+k;result[body,1]=b*.68+p*.76+k
        return np.clip(result,-.96,.96).astype('<f4').tobytes()

    def writeData(self,data):return -1


class Transport(QObject):
    position=Signal(int,int)  # bar, beat; bar -1 is count-in
    stateChanged=Signal(str)
    error=Signal(str)

    def __init__(self,parent=None):
        super().__init__(parent);self.sink=None;self.stream=None;self.stems=None;self.mixer=Mixer();self.state='stopped'
        self.timer=QTimer(self);self.timer.setInterval(25);self.timer.timeout.connect(self.tick)
        self._last_position=None;self._audio_errors=0

    def set_state(self,state):self.state=state;self.stateChanged.emit(state)

    def start(self,exercise,count_in=True,loop=True,start_bar=0,end_bar=None):
        if self.state=='paused' and self.sink:
            self.sink.resume();self.timer.start();self.set_state('playing');return
        self.stop()
        device=QMediaDevices.defaultAudioOutput()
        if device.isNull():self.error.emit('Kein Audio-Ausgabegerät gefunden. Bitte Lautsprecher oder Kopfhörer verbinden.');return
        fmt=QAudioFormat();fmt.setSampleRate(RATE);fmt.setChannelCount(2);fmt.setSampleFormat(QAudioFormat.SampleFormat.Float)
        if not device.isFormatSupported(fmt):
            self.error.emit('Das Ausgabegerät unterstützt kein Stereo-Audio mit 48 kHz / Float. Bitte ein anderes Windows-Ausgabegerät wählen.');return
        self.stems=render_stems(exercise)
        self.stream=MixerStream(self.stems,self.mixer,count_in,loop,start_bar,end_bar,self)
        self.sink=QAudioSink(device,fmt,self);self.sink.setBufferSize(8192)
        self._last_position=None;self._audio_errors=0;self.set_state('playing');self.sink.start(self.stream);self.timer.start()

    def check_error(self):
        # Poll from the device clock timer: avoids the legacy QAudio::State
        # signal-converter mismatch in some PySide6 6.12 Windows wheels.
        if self.sink and self.sink.error().value not in (0,3):
            message=f'Die Audioausgabe wurde unterbrochen ({self.sink.error().name}). Bitte das Ausgabegerät prüfen.'
            self.stop();self.error.emit(message)
        elif self.sink and self.sink.error().value==3:self._audio_errors+=1

    def pause(self):
        if self.state=='playing' and self.sink:self.sink.suspend();self.timer.stop();self.set_state('paused')

    def stop(self):
        self.timer.stop()
        if self.sink:
            self.sink.reset();self.sink.deleteLater();self.sink=None
        if self.stream:self.stream.close();self.stream.deleteLater();self.stream=None
        self._last_position=None;self.set_state('stopped');self.position.emit(-2,0)

    def tick(self):
        self.check_error()
        if not self.sink or not self.stream:return
        frames=round(self.sink.processedUSecs()*RATE/1_000_000)
        if not self.stream.loop and self.stream.atEnd() and self.sink.state().value==QtAudio.State.IdleState.value:
            self.stop();return
        if not self.stream.loop and frames>=self.stream.prefix+self.stream.cycle:
            self.stop();return
        if frames<self.stream.prefix:pos=(-1,int(frames//self.stems.beat_frames))
        else:
            f=self.stream.start+(frames-self.stream.prefix)%self.stream.cycle
            pos=(int(f//(4*self.stems.beat_frames)),int(f//self.stems.beat_frames)%4)
        if pos!=self._last_position:self._last_position=pos;self.position.emit(*pos)
