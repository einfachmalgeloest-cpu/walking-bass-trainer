from __future__ import annotations
from dataclasses import asdict
from pathlib import Path
import html
import json
import sys
from PySide6.QtCore import Qt, QTimer, QUrl, QTranslator, QLibraryInfo, QSignalBlocker
from PySide6.QtGui import QFont, QAction, QKeySequence, QIcon, QPainter, QColor, QPixmap
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QFrame,QLabel,QPushButton,QComboBox,QSpinBox,
    QCheckBox,QSlider,QLineEdit,QTextBrowser,QScrollArea,QTabWidget,QFileDialog,QMessageBox,QDialog,
    QVBoxLayout,QHBoxLayout,QGridLayout,QFormLayout,QSizePolicy,QAbstractButton)
from . import __version__
from .music import Config, Exercise, KEYS, LETTERS, Chord, pitch_class, spell_interval, display_name, generate, parse_progression, save_project, load_project, explain
from .audio import Transport
from .export_gp import export_gp5
from .score import ScoreView
from .theory import THEORY, THEORY_EN
from .i18n import EN, tr, message

STYLE='''
QMainWindow, QWidget#root {background:#10252f; color:#edf4f3;}
QWidget {font-family:'Segoe UI'; font-size:13px;}
QFrame#panel {background:#19343f; border:1px solid #294752; border-radius:12px;}
QFrame#transport {background:#19343f; border-radius:12px;}
QLabel {color:#edf4f3; background:transparent;}
QLabel#eyebrow {color:#7bd8bb; font-size:11px; font-weight:700; letter-spacing:1px;}
QLabel#muted {color:#b1c7cc;}
QLabel#title {font-size:25px; font-weight:700;}
QLabel#explanation {color:#ddedea; font-size:14px;}
QLabel#error {color:#ffc2ad; font-size:12px;}
QComboBox,QSpinBox,QLineEdit {background:#102b36; color:#f0f6f5; border:1px solid #42606a; border-radius:6px; padding:7px; min-height:20px; selection-background-color:#087d70;}
QComboBox:hover,QSpinBox:hover,QLineEdit:hover {border-color:#7bd8bb;}
QComboBox QAbstractItemView {background:#19343f; color:#f0f6f5; selection-background-color:#087d70; padding:4px;}
QComboBox:disabled,QSpinBox:disabled {color:#79929c;}
QPushButton {background:#244754; color:#f1f7f5; border:1px solid #44646e; border-radius:7px; padding:9px 13px; font-weight:600;}
QPushButton:hover {background:#315c68; border-color:#80d4bd;}
QPushButton:pressed {background:#12333e;}
QPushButton:disabled {background:#203b45; color:#708b95; border-color:#304c56;}
QPushButton#primary {background:#74d9b8; color:#0c322b; border:none;}
QPushButton#primary:hover {background:#9ce7cc;}
QPushButton#export {background:#0b7669; border-color:#55b89c;}
QCheckBox {color:#d8e9e8; spacing:7px;}
QCheckBox::indicator {width:16px;height:16px;border:1px solid #77959c;border-radius:4px;background:#102b36;}
QCheckBox::indicator:checked {background:#74d9b8;border:2px solid #c5f7e4;}
QSlider::groove:horizontal {height:5px;background:#42616b;border-radius:2px;}
QSlider::sub-page:horizontal {background:#74d9b8;border-radius:2px;}
QSlider::handle:horizontal {width:13px;margin:-5px 0;background:#ccf6e8;border-radius:6px;}
QTabWidget::pane {border:none;}
QTabBar::tab {color:#abc2c7;background:#19343f;padding:11px 24px;border-radius:6px;margin-right:7px;}
QTabBar::tab:selected {background:#74d9b8;color:#102e28;font-weight:700;}
QScrollArea {border:none;background:#e8efeb;border-radius:10px;}
QScrollBar:vertical {background:#19343f;width:11px;margin:0;}
QScrollBar::handle:vertical {background:#587b82;min-height:40px;border-radius:5px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
QTextBrowser {background:#fcfdfb;color:#223844;border:0;border-radius:10px;padding:10px;}
QMenuBar {background:#10252f;color:#c4d8db;}
QMenuBar::item:selected,QMenu::item:selected {background:#087d70;}
QMenu {background:#19343f;color:#eaf4f2;border:1px solid #42606a;}
QStatusBar {color:#b1c7cc;background:#10252f;}
QToolTip {background:#f5faf6;color:#233c43;padding:7px;border:1px solid #6ab89e;}
QMessageBox,QDialog {background:#19343f;color:#edf4f3;}
'''


def app_dir():return Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]


def make_icon():
    px=QPixmap(64,64);px.fill(QColor('#10252f'));p=QPainter(px);p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor('#74d9b8'));p.setPen(Qt.PenStyle.NoPen);p.drawRoundedRect(5,5,54,54,14,14)
    p.setPen(QColor('#12382d'));p.setFont(QFont('Segoe UI',29,QFont.Weight.Bold));p.drawText(px.rect(),Qt.AlignmentFlag.AlignCenter,'W');p.end();return QIcon(px)


def label(text,kind=None):
    w=QLabel(text)
    if kind:w.setObjectName(kind)
    return w


def combo(items):
    w=QComboBox()
    for text,data in items:w.addItem(text,data)
    return w


class MainWindow(QMainWindow):
    def __init__(self,restore=True,language=None,settings_path=None):
        super().__init__();self.setWindowTitle('Walking Bass Trainer');self.setWindowIcon(make_icon());self.resize(1450,930);self.setMinimumSize(1040,720)
        self.settings_path=Path(settings_path) if settings_path is not None else app_dir()/'user_data'/'settings.json'
        self.save_preferences=restore or settings_path is not None
        preference='de'
        try:
            stored=json.loads(self.settings_path.read_text(encoding='utf-8'))
            if isinstance(stored,dict) and stored.get('language') in ('de','en'):preference=stored['language']
        except (OSError,ValueError):pass
        self.language_code=language if language in ('de','en') else preference
        self._qt_translator=None;self._last_error=None;self._last_position=(-2,0)
        self.exercise=None;self.loading=False;self.persist=restore;self.transport=Transport(self);self.last_folder=app_dir()/'exports'
        self.transport.error.connect(self.show_error);self.transport.position.connect(self.on_position);self.transport.stateChanged.connect(self.on_transport)
        self.state_file=app_dir()/'user_data'/'last_session.wbt.json'
        self.build_ui();self.build_menu();self.remember_translatable_widgets();self.retranslate_ui()
        self.language_choice.currentIndexChanged.connect(self.change_language)
        loaded=False
        if restore and self.state_file.exists():
            try:ex,mix=load_project(self.state_file);self.apply_exercise(ex,mix);loaded=True
            except (OSError,ValueError,TypeError):self.statusBar().showMessage(self.tr('Die letzte Sitzung konnte nicht geladen werden. Eine neue Übung wurde geöffnet.'),10000)
        if not loaded:self.regenerate()
        self.statusBar().showMessage(self.tr('Bereit · Strg+Leertaste: Start/Pause · Strg+E: GP5 exportieren'),12000)

    def tr(self,source,**values):return tr(source,self.language_code,**values)

    def remember_translatable_widgets(self):
        self.text_bindings=[];self.combo_bindings=[]
        for w in self.findChildren(QWidget):
            if isinstance(w,(QLabel,QAbstractButton)) and w.text() in EN and w is not self.play_btn:
                self.text_bindings.append((w.setText,w.text()))
            if w.toolTip() in EN:self.text_bindings.append((w.setToolTip,w.toolTip()))
            if w.accessibleName() in EN:self.text_bindings.append((w.setAccessibleName,w.accessibleName()))
            if isinstance(w,QComboBox) and w not in (self.key,self.language_choice):
                self.combo_bindings.append((w,[w.itemText(i) for i in range(w.count())]))
        for a in self.findChildren(QAction):
            if a.text() in EN:self.text_bindings.append((a.setText,a.text()))

    def retranslate_ui(self):
        app=QApplication.instance()
        if self._qt_translator is not None:
            app.removeTranslator(self._qt_translator);self._qt_translator=None
        if self.language_code=='de':
            qt=QTranslator(self)
            # Ship this single Qt catalog in the portable build as well.
            folder=Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))
            if qt.load(str(folder/'qtbase_de.qm')):app.installTranslator(qt);self._qt_translator=qt
        for setter,key in self.text_bindings:setter(self.tr(key))
        for w,items in self.combo_bindings:
            blocker=QSignalBlocker(w)
            for i,key in enumerate(items):w.setItemText(i,self.tr(key))
            del blocker
        blocker=QSignalBlocker(self.language_choice);self.set_combo(self.language_choice,self.language_code);del blocker
        self.tabs.setTabText(0,self.tr('Üben'));self.tabs.setTabText(1,self.tr('Theorie verstehen'))
        bar=self.theory_browser.verticalScrollBar();ratio=bar.value()/max(1,bar.maximum())
        self.theory_browser.setHtml(THEORY_EN if self.language_code=='en' else THEORY)
        bar.setValue(round(ratio*bar.maximum()))
        self.score.set_language(self.language_code)
        if self.exercise:self.update_info();self.explain_note(*self.score.selected)
        self.on_transport(self.transport.state)
        if self.transport.state=='playing':self.on_position(*self._last_position)
        if not self.input_error.isHidden() and self._last_error:self.input_error.setText(self.error_text(self._last_error))
        self.statusBar().showMessage(self.tr('Bereit · Strg+Leertaste: Start/Pause · Strg+E: GP5 exportieren'),8000)

    def change_language(self,*_):
        code=self.language_choice.currentData()
        if code==self.language_code:return
        self.language_code=code;self.retranslate_ui()
        if self.save_preferences:
            try:
                self.settings_path.parent.mkdir(parents=True,exist_ok=True)
                temp=self.settings_path.with_suffix('.tmp')
                temp.write_text(json.dumps({'language':code}),encoding='utf-8');temp.replace(self.settings_path)
            except OSError:self.statusBar().showMessage(self.tr('Sprache konnte nicht gespeichert werden. Bitte Ordnerrechte prüfen.'),15000)

    def build_ui(self):
        root=QWidget();root.setObjectName('root');self.setCentralWidget(root);outer=QVBoxLayout(root);outer.setContentsMargins(24,17,24,12);outer.setSpacing(16)
        header=QHBoxLayout();title=QVBoxLayout();title.setSpacing(3);title.addWidget(label('WALKING BASS  /  DEIN ÜBERAUM','eyebrow'));title.addWidget(label('Walking Bass Trainer','title'));header.addLayout(title);header.addStretch()
        header.addWidget(label('Sprache / Language','muted'));self.language_choice=combo([('Deutsch','de'),('English','en')]);self.language_choice.setAccessibleName('Sprache / Language');self.language_choice.setMinimumWidth(110);header.addWidget(self.language_choice)
        self.open_btn=QPushButton('Projekt öffnen');self.open_btn.clicked.connect(self.open_project);header.addWidget(self.open_btn)
        self.save_btn=QPushButton('Speichern');self.save_btn.clicked.connect(self.save_as);header.addWidget(self.save_btn)
        self.export_btn=QPushButton('Guitar Pro exportieren');self.export_btn.setObjectName('export');self.export_btn.clicked.connect(self.export);header.addWidget(self.export_btn);outer.addLayout(header)
        body=QHBoxLayout();body.setSpacing(20);outer.addLayout(body,1)
        side=QFrame();side.setObjectName('panel');side.setFixedWidth(265);sl=QVBoxLayout(side);sl.setContentsMargins(18,18,18,18);sl.setSpacing(10)
        sl.addWidget(label('DEINE ÜBUNG','eyebrow'))
        self.key=combo([(k,k) for k in KEYS]);self.key.setAccessibleName('Tonart')
        self.template=combo([('12-Takt-Blues','blues'),('II–V–I–I in Dur','ii-v-i'),('Eigene Akkordfolge','custom')]);self.template.setAccessibleName('Akkordvorlage')
        self.level=combo([('1 · Grundtöne','roots'),('2 · Akkordtöne','chords'),('3 · Walking Bass','walking')]);self.level.setCurrentIndex(2)
        self.frets=combo([(f'Bis Bund {n}',n) for n in (4,7,12,17,24)]);self.frets.setCurrentIndex(1)
        self.ending=combo([('Für Wiedergabeschleife','loop'),('Mit ausklingendem Schluss','resolve')])
        self.naming=combo([('International · B / Bb',False),('Deutsch · H / B',True)])
        for text,w in [('Tonart',self.key),('Akkordvorlage',self.template),('Lernstufe',self.level),('Griffbereich',self.frets),('Schluss',self.ending),('Notennamen',self.naming)]:
            sl.addWidget(label(text,'muted'));sl.addWidget(w)
        self.custom_label=label('Ein Akkord pro Takt · mit | trennen','muted');self.custom=QLineEdit('Dm7 | G7 | Cmaj7 | Cmaj7');self.custom.setAccessibleName('Eigene Akkordfolge');self.custom.returnPressed.connect(self.regenerate)
        sl.addWidget(self.custom_label);sl.addWidget(self.custom)
        sr=QHBoxLayout();sr.addWidget(label('Seed','muted'));self.seed=QSpinBox();self.seed.setRange(0,2_000_000_000);self.seed.setValue(2026);self.seed.setToolTip('Gleicher Seed und gleiche Einstellungen = gleiche Übung.');sr.addWidget(self.seed);sl.addLayout(sr)
        self.new_btn=QPushButton('Neue Variante');self.new_btn.setObjectName('primary');self.new_btn.clicked.connect(self.new_variant);sl.addWidget(self.new_btn)
        self.apply_btn=QPushButton('Einstellungen anwenden');self.apply_btn.clicked.connect(self.regenerate);sl.addWidget(self.apply_btn)
        self.input_error=label('','error');self.input_error.setWordWrap(True);self.input_error.hide();sl.addWidget(self.input_error)
        sl.addStretch();tip=label('Tipp: Klicke eine Note an.\nDie App erklärt dir ihre Funktion.','muted');tip.setWordWrap(True);sl.addWidget(tip)
        self.side_scroll=QScrollArea();self.side_scroll.setObjectName('sideScroll');self.side_scroll.setWidgetResizable(True);self.side_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff);self.side_scroll.setFixedWidth(280);self.side_scroll.setWidget(side);self.side_scroll.setStyleSheet('QScrollArea#sideScroll {background:transparent;border:none;}');body.addWidget(self.side_scroll)
        self.tabs=QTabWidget();body.addWidget(self.tabs,1)
        practice=QWidget();pl=QVBoxLayout(practice);pl.setContentsMargins(0,14,0,0);pl.setSpacing(11)
        self.info=label('','muted');self.info.setWordWrap(True);pl.addWidget(self.info)
        transport=QFrame();transport.setObjectName('transport');tl=QVBoxLayout(transport);tl.setContentsMargins(14,12,14,12);tl.setSpacing(11)
        row=QHBoxLayout();self.play_btn=QPushButton('▶  Start');self.play_btn.setObjectName('primary');self.play_btn.clicked.connect(self.play);row.addWidget(self.play_btn)
        self.pause_btn=QPushButton('Pause');self.pause_btn.clicked.connect(self.transport.pause);self.pause_btn.setEnabled(False);row.addWidget(self.pause_btn)
        self.stop_btn=QPushButton('Stopp');self.stop_btn.clicked.connect(self.transport.stop);row.addWidget(self.stop_btn)
        row.addSpacing(8);row.addWidget(label('Tempo','muted'));self.tempo=QSpinBox();self.tempo.setRange(40,220);self.tempo.setValue(72);self.tempo.setSuffix(' BPM');self.tempo.setMaximumWidth(112);row.addWidget(self.tempo)
        row.addStretch();self.beat_label=label('Bereit','eyebrow');row.addWidget(self.beat_label);tl.addLayout(row)
        range_row=QHBoxLayout();self.count=QCheckBox('Einzählen');self.count.setChecked(True);self.loop=QCheckBox('Schleife');self.loop.setChecked(True);range_row.addWidget(self.count);range_row.addWidget(self.loop);range_row.addSpacing(12)
        range_row.addWidget(label('Takt','muted'));self.first=QSpinBox();self.last=QSpinBox();self.first.setFixedWidth(65);self.last.setFixedWidth(65);range_row.addWidget(self.first);range_row.addWidget(label('bis','muted'));range_row.addWidget(self.last);range_row.addStretch();tl.addLayout(range_row)
        mixer=QHBoxLayout();self.mix_widgets={}
        for key,title,value in [('bass','Bass',85),('piano','Piano',60),('click','Puls',36)]:
            cb=QCheckBox(title);cb.setChecked(True);cb.setAccessibleName(title+' aktiv');vol=QSlider(Qt.Orientation.Horizontal);vol.setRange(0,100);vol.setValue(value);vol.setMaximumWidth(100);vol.setAccessibleName(title+' Lautstärke');vol.setToolTip(title+' Lautstärke')
            cb.toggled.connect(self.update_mixer);vol.valueChanged.connect(self.update_mixer);mixer.addWidget(cb);mixer.addWidget(vol);mixer.addSpacing(10);self.mix_widgets[key]=(cb,vol)
        mixer.addStretch();tl.addLayout(mixer);pl.addWidget(transport)
        legend=label('● Grundton     ● Akkordton     ● Verbindungston     ● Annäherung','muted')
        legend.setText('<span style="color:#86dcb7">● Grundton</span> &nbsp; <span style="color:#dbe5e4">● Akkordton</span> &nbsp; <span style="color:#a9b7ff">● Verbindungston</span> &nbsp; <span style="color:#ffc08a">● Annäherung</span>');pl.addWidget(legend)
        self.score=ScoreView();self.score.noteClicked.connect(self.explain_note);self.scroll=QScrollArea();self.scroll.setWidgetResizable(True);self.scroll.setWidget(self.score);self.scroll.setMinimumHeight(240);pl.addWidget(self.scroll,1)
        ef=QFrame();ef.setObjectName('panel');el=QVBoxLayout(ef);el.setContentsMargins(14,10,14,10);el.setSpacing(4);el.addWidget(label('WARUM DIESER TON?','eyebrow'));self.explanation=label('Klicke eine Note an.','explanation');self.explanation.setWordWrap(True);self.explanation.setMinimumHeight(65);el.addWidget(self.explanation);pl.addWidget(ef)
        self.tabs.addTab(practice,'Üben');self.theory_browser=QTextBrowser();self.theory_browser.setOpenExternalLinks(False);self.theory_browser.setHtml(THEORY);self.tabs.addTab(self.theory_browser,'Theorie verstehen')
        for w in (self.key,self.template,self.level,self.frets,self.ending):w.currentIndexChanged.connect(self.regenerate)
        self.naming.currentIndexChanged.connect(self.change_names);self.tempo.valueChanged.connect(self.change_tempo)
        self.first.valueChanged.connect(self.range_changed);self.last.valueChanged.connect(self.range_changed)
        self.count.toggled.connect(self.transport_setting_changed);self.loop.toggled.connect(self.transport_setting_changed)

    def build_menu(self):
        file=self.menuBar().addMenu('Datei')
        for title,shortcut,callback in [('Projekt öffnen…','Ctrl+O',self.open_project),('Projekt speichern…','Ctrl+S',self.save_as),('Guitar Pro exportieren…','Ctrl+E',self.export)]:
            a=QAction(title,self);a.setShortcut(QKeySequence(shortcut));a.triggered.connect(callback);file.addAction(a)
        a=QAction('Start / Pause',self);a.setShortcut(QKeySequence('Ctrl+Space'));a.triggered.connect(self.toggle_play);self.addAction(a)
        help_menu=self.menuBar().addMenu('Hilfe');a=QAction('Bedienung und Lizenzen',self);a.triggered.connect(self.show_help);help_menu.addAction(a)

    def set_combo(self,w,value):
        ix=w.findData(value)
        if ix>=0:w.setCurrentIndex(ix)

    def change_names(self,*_):
        if self.loading:return
        german=self.naming.currentData()
        for i,key in enumerate(KEYS):self.key.setItemText(i,display_name(key,german))
        if self.exercise:
            # Convert custom text using the PREVIOUS display convention.
            try:cs=parse_progression(self.custom.text(),not german);self.custom.setText(' | '.join(c.name(german) for c in cs))
            except ValueError:pass
            self.exercise.config.german=german;self.score.update();self.update_info();self.explain_note(*self.score.selected)

    def get_config(self):
        custom=' | '.join(c.name() for c in parse_progression(self.custom.text(),self.naming.currentData())) if self.template.currentData()=='custom' else (self.exercise.config.custom if self.exercise else Config().custom)
        return Config(key=self.key.currentData(),template=self.template.currentData(),level=self.level.currentData(),seed=self.seed.value(),max_fret=self.frets.currentData(),ending=self.ending.currentData(),custom=custom,tempo=self.tempo.value(),german=self.naming.currentData())

    def regenerate(self,*_):
        if self.loading:return
        self.custom.setEnabled(self.template.currentData()=='custom');self.custom_label.setEnabled(self.template.currentData()=='custom')
        if self.template.currentData()=='custom' and self.exercise and self.exercise.config.template=='custom' and self.key.currentData()!=self.exercise.config.key:
            old=self.exercise.config.key;new=self.key.currentData()
            semitones=(pitch_class(new)-pitch_class(old))%12;steps=(LETTERS.index(new[0])-LETTERS.index(old[0]))%7
            try:
                chords=parse_progression(self.custom.text(),self.naming.currentData())
                chords=[Chord(spell_interval(ch.root,semitones,steps),ch.quality) for ch in chords]
                self.custom.setText(' | '.join(ch.name(self.naming.currentData()) for ch in chords))
            except ValueError:pass
        try:
            ex=generate(self.get_config())
        except (ValueError,TypeError) as exc:self.show_error(str(exc));return
        self.transport.stop();self.exercise=ex;self.input_error.hide();self.score.set_exercise(ex)
        self.loading=True;self.first.setRange(1,len(ex.bars));self.last.setRange(1,len(ex.bars));self.first.setValue(1);self.last.setValue(len(ex.bars));self.loading=False
        self.loop.setEnabled(ex.config.ending=='loop')
        if ex.config.ending=='resolve':self.loop.setChecked(False)
        self.update_info();self.explain_note(0,0);self.statusBar().showMessage(self.tr('Neue Übung bereit · Seed {seed}',seed=ex.config.seed),5000)

    def new_variant(self):self.seed.setValue((self.seed.value()+1)%2_000_000_001);self.regenerate()

    def update_info(self):
        if not self.exercise:return
        ex=self.exercise;kind=self.tr({'blues':'12-Takt-Blues','ii-v-i':'II–V–I–I','custom':'Eigene Akkordfolge'}[ex.config.template])
        key='{kind} in {key} · {bars} Takte · 4/4 · Seed {seed}' if ex.config.template!='custom' else '{kind} · {bars} Takte · 4/4 · Seed {seed}'
        text=self.tr(key,kind=kind,key=display_name(ex.config.key,ex.config.german),bars=len(ex.bars),seed=ex.config.seed)
        text+='\n'+'  |  '.join(b.chord.name(ex.config.german) for b in ex.bars)
        self.info.setText(text);self.info.setToolTip('\n'.join(message(n,self.language_code) for n in ex.notices))
        if ex.notices:self.statusBar().showMessage(' · '.join(message(n,self.language_code) for n in ex.notices),14000)

    def explain_note(self,bar,note):
        if self.exercise and 0<=bar<len(self.exercise.bars):self.explanation.setText(explain(self.exercise,bar,note,self.exercise.config.german,self.language_code))

    def change_tempo(self,value):
        if self.loading:return
        if self.exercise:self.exercise.config.tempo=value
        self.transport.stop()

    def range_changed(self,*_):
        if self.loading:return
        self.transport.stop()
        if self.first.value()>self.last.value():
            self.loading=True;self.last.setValue(self.first.value());self.loading=False

    def transport_setting_changed(self,*_):
        if not self.loading:self.transport.stop()

    def update_mixer(self,*_):
        for name,(cb,slider) in self.mix_widgets.items():
            setattr(self.transport.mixer,name+'_enabled',cb.isChecked());setattr(self.transport.mixer,name+'_volume',slider.value()/100)

    def play(self):
        if self.exercise:
            self.input_error.hide()
            try:self.transport.start(self.exercise,self.count.isChecked(),self.loop.isChecked(),self.first.value()-1,self.last.value()-1)
            except Exception as exc:self.transport.stop();self.show_error(('Die Wiedergabe konnte nicht gestartet werden: {error}',str(exc)))
    def toggle_play(self):
        if self.transport.state=='playing':self.transport.pause()
        else:self.play()

    def on_transport(self,state):
        self.pause_btn.setEnabled(state=='playing');self.play_btn.setEnabled(state!='playing');self.play_btn.setText(self.tr('▶  Weiter' if state=='paused' else '▶  Start'))
        if state=='stopped':self.beat_label.setText(self.tr('Bereit'))
        elif state=='paused':self.beat_label.setText(self.tr('Pause'))

    def on_position(self,bar,beat):
        self._last_position=(bar,beat)
        if bar==-1:self.beat_label.setText(self.tr('Einzählen · {beat} / 4',beat=beat+1));self.score.set_active(-1,-1)
        elif bar<0:self.score.set_active(-1,-1)
        else:
            self.beat_label.setText(self.tr('Takt {bar} · {beat} / 4',bar=bar+1,beat=beat+1));self.score.set_active(bar,beat)
            if bar<len(self.score.bar_rects):
                r=self.score.bar_rects[bar];self.scroll.ensureVisible(int(r.center().x()),int(r.center().y()),20,145)

    def error_text(self,error):
        return self.tr(error[0],error=message(error[1],self.language_code)) if isinstance(error,tuple) else message(error,self.language_code)

    def show_error(self,text):
        self._last_error=text
        shown=self.error_text(text)
        self.input_error.setText(shown);self.input_error.show();self.side_scroll.ensureWidgetVisible(self.input_error);self.statusBar().showMessage(shown,15000)
    def project_options(self):
        data=asdict(self.transport.mixer)
        data['playback']={'count_in':self.count.isChecked(),'loop':self.loop.isChecked(),'first':self.first.value(),'last':self.last.value()}
        return data
    def default_path(self,suffix):
        self.last_folder.mkdir(parents=True,exist_ok=True)
        key=self.exercise.config.key.replace('#','is')
        return str(self.last_folder/f'Walking_Bass_{key}_Seed_{self.exercise.config.seed}{suffix}')

    def export(self):
        if not self.exercise:return
        path,_=QFileDialog.getSaveFileName(self,self.tr('Guitar-Pro-Datei speichern'),self.default_path('.gp5'),'Guitar Pro 5 (*.gp5)',options=QFileDialog.Option.DontUseNativeDialog)
        if not path:return
        try:
            actual=export_gp5(self.exercise,path,asdict(self.transport.mixer),self.language_code);self.last_folder=actual.parent
            self.statusBar().showMessage(self.tr('GP5 gespeichert und erneut geprüft: {path}',path=actual),18000)
        except Exception as exc:self.show_error(('Export fehlgeschlagen: {error}',str(exc)))

    def save_as(self):
        if not self.exercise:return
        path,_=QFileDialog.getSaveFileName(self,self.tr('Übungsprojekt speichern'),self.default_path('.wbt.json'),self.tr('Walking Bass Projekt')+' (*.wbt.json)',options=QFileDialog.Option.DontUseNativeDialog)
        if not path:return
        if not path.lower().endswith('.json'):path+='.wbt.json'
        try:save_project(path,self.exercise,self.project_options());self.last_folder=Path(path).parent;self.statusBar().showMessage(self.tr('Projekt gespeichert: {path}',path=path),10000)
        except (OSError,ValueError) as exc:self.show_error(('Speichern fehlgeschlagen: {error}',str(exc)))

    def open_project(self):
        path,_=QFileDialog.getOpenFileName(self,self.tr('Übungsprojekt öffnen'),str(self.last_folder),self.tr('Walking Bass Projekt')+' (*.wbt.json *.json)',options=QFileDialog.Option.DontUseNativeDialog)
        if not path:return
        try:
            ex,mix=load_project(path);self.apply_exercise(ex,mix);self.last_folder=Path(path).parent;self.statusBar().showMessage(self.tr('Projekt geladen: {path}',path=path),10000)
        except Exception as exc:self.show_error(('Öffnen fehlgeschlagen: {error}',str(exc)))

    def apply_exercise(self,ex,mix=None):
        self.transport.stop();self.loading=True
        c=ex.config
        for widget,value in [(self.key,c.key),(self.template,c.template),(self.level,c.level),(self.frets,c.max_fret),(self.ending,c.ending),(self.naming,c.german)]:self.set_combo(widget,value)
        self.seed.setValue(c.seed);self.tempo.setValue(c.tempo)
        for i,k in enumerate(KEYS):self.key.setItemText(i,display_name(k,c.german))
        self.custom.setText(' | '.join(ch.name(c.german) for ch in parse_progression(c.custom)))
        self.custom.setEnabled(c.template=='custom');self.first.setRange(1,len(ex.bars));self.last.setRange(1,len(ex.bars));self.first.setValue(1);self.last.setValue(len(ex.bars))
        self.loop.setEnabled(c.ending=='loop');self.loop.setChecked(c.ending=='loop')
        if mix:self.transport.mixer.load(mix)
        playback=(mix or {}).get('playback',{})
        if isinstance(playback,dict):
            self.count.setChecked(bool(playback.get('count_in',True)))
            self.loop.setChecked(bool(playback.get('loop',True)) and c.ending=='loop')
            first=max(1,min(len(ex.bars),int(playback.get('first',1))));last=max(first,min(len(ex.bars),int(playback.get('last',len(ex.bars)))))
            self.first.setValue(first);self.last.setValue(last)
        for name,(cb,vol) in self.mix_widgets.items():cb.setChecked(getattr(self.transport.mixer,name+'_enabled'));vol.setValue(round(getattr(self.transport.mixer,name+'_volume')*100))
        self.exercise=ex;self.score.set_exercise(ex);self.input_error.hide();self.update_info();self.explain_note(0,0);self.loading=False

    def show_help(self):
        dlg=QDialog(self);dlg.setWindowTitle(self.tr('Bedienung und Lizenzen'));dlg.resize(800,640);layout=QVBoxLayout(dlg);browser=QTextBrowser();browser.setOpenExternalLinks(True)
        root=app_dir();readme=root/('README_EN.txt' if self.language_code=='en' else 'README_DE.txt');licenses=root/'THIRD_PARTY_NOTICES.txt'
        body=(readme.read_text(encoding='utf-8') if readme.exists() else 'Walking Bass Trainer '+__version__)
        body+='\n\n'+(licenses.read_text(encoding='utf-8') if licenses.exists() else self.tr('Lizenzhinweise befinden sich im Lieferpaket.'))
        browser.setPlainText(body);layout.addWidget(browser);close=QPushButton(self.tr('Schließen'));close.clicked.connect(dlg.accept);layout.addWidget(close);dlg.exec()

    def closeEvent(self,event):
        self.transport.stop()
        if self.exercise and self.persist:
            try:self.state_file.parent.mkdir(parents=True,exist_ok=True);save_project(self.state_file,self.exercise,self.project_options())
            except (OSError,ValueError):pass
        super().closeEvent(event)


def run():
    app=QApplication(sys.argv);app.setApplicationName('Walking Bass Trainer');app.setApplicationVersion(__version__);app.setOrganizationName('WalkingBassTrainer')
    app.setStyle('Fusion');app.setStyleSheet(STYLE);app.setFont(QFont('Segoe UI',10))
    if '--verify-bundle' in sys.argv:
        from .selfcheck import verify_bundle
        return verify_bundle(app,sys.argv[sys.argv.index('--verify-bundle')+1])
    window=MainWindow();window.show()
    return app.exec()
