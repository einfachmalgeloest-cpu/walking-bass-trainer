"""Language changes must not alter music, notation spelling or playback."""
from dataclasses import asdict
import json
import pytest
from PySide6.QtWidgets import QApplication,QFileDialog
from walking_bass.ui import MainWindow,STYLE
from walking_bass.music import Config,generate,explain,display_name,load_project,save_project
from walking_bass.i18n import message
from walking_bass.export_gp import export_gp5
import guitarpro

@pytest.fixture(scope='module')
def app():
    a=QApplication.instance() or QApplication([]);a.setStyle('Fusion');a.setStyleSheet(STYLE);return a

@pytest.fixture
def window(app,tmp_path):
    w=MainWindow(restore=False,settings_path=tmp_path/'settings.json');yield w;w.close()

def test_switch_preserves_exact_exercise_and_transport_settings(window,monkeypatch):
    w=window;w.apply_exercise(generate(Config(template='custom',custom='Bm7 | E7 | Amaj7',key='A',seed=73)),{})
    w.naming.setCurrentIndex(1);w.tempo.setValue(64);w.first.setValue(2);w.last.setValue(3)
    w.score.select(1,3);w.mix_widgets['piano'][1].setValue(43)
    original=asdict(w.exercise);options=w.project_options();selected=w.score.selected
    monkeypatch.setattr(w.transport,'stop',lambda:pytest.fail('Language change stopped playback'))
    w.language_choice.setCurrentIndex(1)
    assert w.exercise.config.german and asdict(w.exercise)==original
    assert w.project_options()==options and w.score.selected==selected
    assert 'Bar 2' in w.explanation.text() and 'E7' in w.explanation.text()
    assert w.key.currentData()=='A' and 'Practice'==w.tabs.tabText(0)
    assert 'From chords to a bassline' in w.theory_browser.toPlainText()
    assert w.new_btn.text()=='New variation' and w.play_btn.text()=='▶  Play'
    w.language_choice.setCurrentIndex(0)
    assert asdict(w.exercise)==original and w.project_options()==options
    assert 'Takt 2' in w.explanation.text()

def test_persist_ui_language_independently_of_projects(app,tmp_path):
    settings=tmp_path/'settings.json'
    w=MainWindow(restore=False,settings_path=settings);w.language_choice.setCurrentIndex(1)
    assert json.loads(settings.read_text())['language']=='en';w.close()
    other=MainWindow(restore=False,settings_path=settings)
    assert other.language_code=='en' and other.export_btn.text()=='Export Guitar Pro'
    other.naming.setCurrentIndex(1);save_project(tmp_path/'exercise.json',other.exercise,other.project_options())
    ex,mix=load_project(tmp_path/'exercise.json');other.apply_exercise(ex,mix)
    assert other.language_code=='en' and other.naming.currentData() is True;other.close()

@pytest.mark.parametrize('language',['de','en'])
@pytest.mark.parametrize('german',[False,True])
def test_explanations_and_export_keep_spelling_separate(tmp_path,language,german):
    ex=generate(Config(key='Bb',german=german,ending='resolve'))
    text=explain(ex,0,0,german,language)
    assert ('Bar 1' if language=='en' else 'Takt 1') in text
    assert display_name('Bb',german) in text
    out=guitarpro.parse(str(export_gp5(ex,tmp_path/'test.gp5',language=language)))
    assert out.tracks[0].measures[0].voices[0].beats[0].effect.chord.name==('B7' if german else 'Bb7')
    assert ('Chord accompaniment' if language=='en' else 'Akkordbegleitung') in out.tracks[1].name

def test_live_error_retranslation(window):
    w=window;w.show_error('Bitte 1 bis 32 Akkorde eingeben, ein Akkord pro Takt.')
    w.language_choice.setCurrentIndex(1)
    assert w.input_error.text()=='Enter 1 to 32 chords, one chord per bar.'
    w.show_error(('Export fehlgeschlagen: {error}','GP5-Prüfung: Falsche Taktzahl.'))
    assert w.input_error.text()=='Export failed: GP5 check: incorrect number of bars.'
    w.language_choice.setCurrentIndex(0)
    assert w.input_error.text()=='Export fehlgeschlagen: GP5-Prüfung: Falsche Taktzahl.'

@pytest.mark.parametrize('text,expected',[
    ('„C9“ ist kein unterstützter Akkord. Beispiele: C, Cm, C7, Cmaj7, Cm7. Ein Akkord pro Takt; trenne mit | oder Leerzeichen.','not a supported chord'),
    ('Takt 3: Die Bundgrenze verhindert einen Halbton zum Ziel. Stattdessen wird ein Akkordton verwendet.','Bar 3'),
    ('Die Audioausgabe wurde unterbrochen (IOError). Bitte das Ausgabegerät prüfen.','Audio output was interrupted'),
    ('Kein Audio-Ausgabegerät gefunden. Bitte Lautsprecher oder Kopfhörer verbinden.','No audio output device'),
])
def test_domain_and_audio_errors_in_english(text,expected):assert expected in message(text,'en')

def test_file_dialogs_use_ui_language(window,monkeypatch,tmp_path):
    calls=[]
    def dialog(*args,**kwargs):calls.append((args,kwargs));return '',''
    monkeypatch.setattr(QFileDialog,'getSaveFileName',dialog);monkeypatch.setattr(QFileDialog,'getOpenFileName',dialog)
    w=window;w.last_folder=tmp_path;w.language_choice.setCurrentIndex(1);w.export();w.save_as();w.open_project()
    assert [x[0][1] for x in calls]==['Save Guitar Pro file','Save exercise project','Open exercise project']
    assert all(x[1]['options']==QFileDialog.Option.DontUseNativeDialog for x in calls)

def test_invalid_preferences_fall_back_to_german(app,tmp_path):
    path=tmp_path/'settings.json';path.write_text('{broken')
    w=MainWindow(restore=False,settings_path=path);assert w.language_code=='de';w.close()
