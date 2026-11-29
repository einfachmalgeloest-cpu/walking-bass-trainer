"""Bounded native integration check for the real audio device and Qt UI.

This harness exercises our own application methods, not OS input injection.
Run from the source directory: python qa_native.py /path/to/report-folder
"""
from pathlib import Path
from dataclasses import asdict
import json,sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from walking_bass.ui import MainWindow,STYLE
from walking_bass.music import Config,generate,parse_progression,load_project,save_project
from walking_bass.export_gp import export_gp5
from walking_bass.audio import Mixer

dest=Path(sys.argv[1] if len(sys.argv)>1 else 'qa_output');dest.mkdir(parents=True,exist_ok=True)
app=QApplication([]);app.setStyle('Fusion');app.setStyleSheet(STYLE)
w=MainWindow(restore=False);w.show()
report={'events':[],'positions':[],'errors':[]};failures=[]
w.transport.position.connect(lambda b,q:report['positions'].append([b,q]))
w.transport.stateChanged.connect(lambda s:report['events'].append(s))
w.transport.error.connect(lambda e:report['errors'].append(e))

def guarded(callback):
    def wrapper():
        try:callback()
        except Exception as e:failures.append(repr(e))
    return wrapper

def begin():
    report['source_window_size']=[w.width(),w.height()]
    w.grab().save(str(dest/'App_Ueben.png'))
    w.key.setCurrentIndex(6)  # F#
    assert w.exercise.config.key=='F#'
    before=[n.midi for n in w.exercise.notes];w.new_variant();assert [n.midi for n in w.exercise.notes]!=before
    w.naming.setCurrentIndex(1);assert w.exercise.config.german
    w.score.select(0,3);assert 'Halbton' in w.explanation.text()
    w.tabs.setCurrentIndex(1);w.grab().save(str(dest/'App_Theorie.png'));w.tabs.setCurrentIndex(0)
    w.apply_exercise(generate(Config(template='ii-v-i',tempo=220,seed=37)),{})
    w.count.setChecked(False);w.loop.setChecked(True);w.first.setValue(1);w.last.setValue(1)
    w.play();assert w.transport.state=='playing'
    report['audio_device']=w.transport.sink.format().sampleRate() if w.transport.sink else None

def pause():
    assert w.transport.sink and w.transport.sink.processedUSecs()>0
    report['processed_before_pause_us']=w.transport.sink.processedUSecs();w.transport.pause();assert w.transport.state=='paused'
    report['paused_at']=w.transport.sink.processedUSecs()

def resume():
    report['pause_drift_us']=w.transport.sink.processedUSecs()-report['paused_at']
    assert report['pause_drift_us']<150000
    w.play();assert w.transport.state=='playing'
    cb,vol=w.mix_widgets['bass'];cb.setChecked(False);assert not w.transport.mixer.bass_enabled
    vol.setValue(40);assert abs(w.transport.mixer.bass_volume-.4)<.001

def finite():
    report['underrun_signals']=w.transport._audio_errors
    assert len({tuple(p) for p in report['positions'] if p[0]>=0})>=4
    w.transport.stop();assert w.transport.sink is None
    w.loop.setChecked(False);w.play()

def finish():
    try:
        assert w.transport.state=='stopped','Finite playback did not stop'
        report['native_playback']='passed'
        export_gp5(w.exercise,dest/'Native_Export.gp5',asdict(w.transport.mixer))
        save_project(dest/'Native_Project.wbt.json',w.exercise,w.project_options())
        ex,m=load_project(dest/'Native_Project.wbt.json');assert asdict(ex)==asdict(w.exercise)
        w.apply_exercise(generate(Config()),{})
        w.resize(1080,760);app.processEvents();w.grab().save(str(dest/'App_Kleines_Fenster.png'))
        report['small_window_size']=[w.width(),w.height()]
    except Exception as e:failures.append(repr(e))
    report['failures']=failures
    (dest/'native_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    w.close();app.quit()

QTimer.singleShot(100,guarded(begin));QTimer.singleShot(2300,guarded(pause));QTimer.singleShot(2900,guarded(resume))
QTimer.singleShot(4300,guarded(finite));QTimer.singleShot(6800,finish)
app.exec()
print(json.dumps(report,indent=2,ensure_ascii=False))
if failures or report['errors']:raise SystemExit(1)
