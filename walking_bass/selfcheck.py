"""Opt-in, bounded integration check; also available in the portable build."""
from pathlib import Path
from dataclasses import asdict
import json,traceback
from PySide6.QtCore import QTimer
from .music import Config,generate,save_project,load_project
from .export_gp import export_gp5


def verify_bundle(app,destination):
    from .ui import MainWindow
    dest=Path(destination);dest.mkdir(parents=True,exist_ok=True)
    w=MainWindow(restore=False);w.show();report={'errors':[],'positions':[],'checks':[]}
    w.transport.error.connect(lambda s:report['errors'].append(s))
    w.transport.position.connect(lambda b,q:report['positions'].append([b,q]))
    def begin():
        try:
            w.grab().save(str(dest/'WalkingBassTrainer.png'))
            for key in ('C','F#','Bb'):
                ex=generate(Config(key=key,seed=752,ending='resolve'))
                export_gp5(ex,dest/f'Check_{key.replace("#","is")}.gp5')
            w.apply_exercise(generate(Config(template='custom',custom='Dm7 | G7 | Cmaj7 | Cmaj7')),{})
            w.key.setCurrentIndex(2)
            assert w.exercise.config.custom=='Em7 | A7 | Dmaj7 | Dmaj7'
            report['checks'].append('Custom progression transposition')
            w.apply_exercise(generate(Config(template='ii-v-i',tempo=220)),{})
            w.count.setChecked(False);w.loop.setChecked(False);w.first.setValue(1);w.last.setValue(1)
            w.play()
            assert w.transport.state=='playing'
            report['checks'].append('Audio started')
        except Exception:report['errors'].append(traceback.format_exc())
    def finish():
        try:
            assert w.transport.state=='stopped','Playback did not stop'
            assert len({tuple(p) for p in report['positions'] if p[0]>=0})==4
            report['checks'].append('Audio device clock: all four beats, finite stop')
            save_project(dest/'Check.wbt.json',w.exercise,w.project_options());restored,mix=load_project(dest/'Check.wbt.json');assert asdict(restored)==asdict(w.exercise)
            report['checks'].append('Project save / load')
            w.apply_exercise(generate(Config()),asdict(type(w.transport.mixer)()))
            w.resize(1400,900);app.processEvents();w.grab().save(str(dest/'WalkingBassTrainer.png'))
            w.tabs.setCurrentIndex(1);app.processEvents();w.grab().save(str(dest/'WalkingBassTrainer_Theorie.png'))
            assert w.language_code=='en' and 'From chords' in w.theory_browser.toPlainText()
            w.grab().save(str(dest/'Theory_EN.png'));w.tabs.setCurrentIndex(0);app.processEvents();w.grab().save(str(dest/'Practice_EN.png'))
            w.language_choice.setCurrentIndex(0);app.processEvents();w.grab().save(str(dest/'Practice_DE.png'))
            w.tabs.setCurrentIndex(1);app.processEvents();w.grab().save(str(dest/'Theory_DE.png'))
            from PySide6.QtWidgets import QFileDialog,QPushButton
            for language in ('de','en'):
                w.language_choice.setCurrentIndex(0 if language=='de' else 1)
                dialog=QFileDialog(w,w.tr('Guitar-Pro-Datei speichern'))
                dialog.setOption(QFileDialog.Option.DontUseNativeDialog);dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave);dialog.show();app.processEvents()
                texts=[b.text().replace('&','') for b in dialog.findChildren(QPushButton)]
                assert ('Speichern' if language=='de' else 'Save') in texts,texts
                assert ('Abbrechen' if language=='de' else 'Cancel') in texts,texts
                dialog.grab().save(str(dest/f'FileDialog_{language.upper()}.png'));dialog.close()
            report['checks'].append('German/English UI, theory, explanations and Qt file dialogs')
        except Exception:report['errors'].append(traceback.format_exc())
        (dest/'bundle_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
        w.close();app.exit(1 if report['errors'] else 0)
    def switch_while_playing():
        try:
            sink=w.transport.sink;before=asdict(w.exercise);options=w.project_options();time_before=sink.processedUSecs()
            w.language_choice.setCurrentIndex(1)
            assert w.transport.sink is sink and w.transport.state=='playing'
            assert asdict(w.exercise)==before and w.project_options()==options
            assert sink.processedUSecs()>=time_before
            assert 'Bar' in w.explanation.text()
            report['checks'].append('Live language switch preserves audio sink, exercise and mixer')
        except Exception:report['errors'].append(traceback.format_exc())
    QTimer.singleShot(100,begin);QTimer.singleShot(650,switch_while_playing);QTimer.singleShot(3900,finish)
    return app.exec()
