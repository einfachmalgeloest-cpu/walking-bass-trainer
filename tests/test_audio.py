import math
import numpy as np
import pytest
from PySide6.QtWidgets import QApplication
from walking_bass.audio import RATE, Mixer, MixerStream, render_stems
from walking_bass.music import Config, generate

@pytest.fixture(scope='module')
def app():return QApplication.instance() or QApplication([])


def test_actual_waveform_pitches_and_track_mutes(app):
    ex=generate(Config(template='ii-v-i',tempo=90));stems=render_stems(ex)
    assert stems.length==16*stems.beat_frames
    assert np.max(abs(stems.bass))<.9 and np.max(abs(stems.piano))<.9
    # Independent frequency measurement: check every generated bass note.
    for i,bar in enumerate(ex.bars):
        for j,n in enumerate(bar.notes):
            at=(i*4+j)*stems.beat_frames;v=stems.bass[at+4800:at+24000]
            fft=np.abs(np.fft.rfft(v*np.hanning(len(v)),n=262144));f=np.fft.rfftfreq(262144,1/RATE)
            mask=(f>38)&(f<220);actual=f[np.where(mask)[0][np.argmax(fft[mask])]]
            expected=440*2**((n.midi-69)/12)
            assert abs(1200*math.log2(actual/expected))<8
    m=Mixer(bass_enabled=False,piano_enabled=False,click_enabled=False)
    stream=MixerStream(stems,m,False,True)
    assert not any(stream.readData(32768))
    m.bass_enabled=True
    assert any(stream.readData(32768))  # live gain / mute updates without restarting


def test_count_in_loop_range_and_end(app):
    stems=render_stems(generate(Config(template='ii-v-i',tempo=220)))
    mix=Mixer(bass_enabled=False,piano_enabled=False,click_enabled=False)
    stream=MixerStream(stems,mix,True,False,start_bar=1,end_bar=1)
    assert stream.cycle==4*stems.beat_frames
    first=stream.readData(stems.count.nbytes*2)
    assert len(first)==len(stems.count)*8 and any(first)  # count-in survives muted metronome
    last=stream.readData(stream.cycle*8)
    assert len(last)==stream.cycle*8 and not any(last)
    assert stream.atEnd() and stream.readData(1024)==b''
    loop=MixerStream(stems,Mixer(),False,True,start_bar=1,end_bar=1)
    cycle=loop.readData(loop.cycle*8)
    assert loop.readData(loop.cycle*8)==cycle
