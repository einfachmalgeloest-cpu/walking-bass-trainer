# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PySide6.QtCore import QLibraryInfo
root=Path(SPECPATH)
a=Analysis([str(root/'main.py')],pathex=[str(root)],binaries=[],datas=[(str(Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))/'qtbase_de.qm'),'PySide6/translations')],hiddenimports=[],
           excludes=['PySide6.QtWebEngineCore','PySide6.QtWebEngineWidgets','PySide6.QtWebEngineQuick',
                     'PySide6.QtPdf','PySide6.QtPdfWidgets','PySide6.QtQml','PySide6.QtQuick','tkinter','pytest'],
           module_collection_mode={'guitarpro':'py','attr':'py','attrs':'py'},noarchive=False)
# QAudioSink uses the native device implementation in Qt6Multimedia.dll. Media
# decoding/camera/video backends are not part of this audio-only application.
def needed(entry):
    dest=str(entry[0]).replace('\\','/').lower()
    basename=dest.rsplit('/',1)[-1]
    if '/plugins/' in dest:
        return any(dest.endswith('/'+path) for path in (
            'platforms/qwindows.dll','styles/qmodernwindowsstyle.dll',
            'imageformats/qico.dll','imageformats/qjpeg.dll'))
    if basename.startswith(('qt6qml','qt6quick','qt6pdf','qt6virtualkeyboard')):return False
    return not basename.startswith(('avcodec-','avformat-','avutil-','swresample-','swscale-'))
a.binaries=[entry for entry in a.binaries if needed(entry)]
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,[],exclude_binaries=True,name='WalkingBassTrainer',debug=False,
        bootloader_ignore_signals=False,strip=False,upx=False,console=False,
        icon=str(root/'app.ico'))
coll=COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='WalkingBassTrainer')
