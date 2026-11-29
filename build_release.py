"""Rebuild a portable Windows folder without system-wide installation."""
from pathlib import Path
import subprocess,sys,shutil,struct,zipfile
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap,QPainter,QColor,QFont
from PySide6.QtCore import Qt,QBuffer,QIODevice

ROOT=Path(__file__).resolve().parent
def icon():
    app=QApplication.instance() or QApplication([])
    px=QPixmap(256,256);px.fill(Qt.GlobalColor.transparent);p=QPainter(px);p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#10252f'));p.drawRoundedRect(0,0,256,256,54,54)
    p.setBrush(QColor('#74d9b8'));p.drawRoundedRect(21,21,214,214,42,42)
    p.setPen(QColor('#12382d'));p.setFont(QFont('Segoe UI',115,QFont.Weight.Bold));p.drawText(px.rect(),Qt.AlignmentFlag.AlignCenter,'W');p.end()
    buf=QBuffer();buf.open(QIODevice.OpenModeFlag.WriteOnly);px.save(buf,'PNG');data=bytes(buf.data())
    (ROOT/'app.ico').write_bytes(struct.pack('<HHH',0,1,1)+struct.pack('<BBBBHHII',0,0,0,0,1,32,len(data),22)+data)

def main():
    icon()
    dist=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'release'
    work=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/'build'
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--distpath',str(dist),'--workpath',str(work),str(ROOT/'WalkingBassTrainer.spec')],check=True,cwd=ROOT)
    destination=dist/'WalkingBassTrainer'
    for name in ['README_DE.txt','README_EN.txt','THIRD_PARTY_NOTICES.txt','LICENSE.txt']:
        shutil.copyfile(ROOT/name,destination/name)
    if (ROOT/'LICENSES').exists():shutil.copytree(ROOT/'LICENSES',destination/'LICENSES',dirs_exist_ok=True)
    elif (ROOT/'LICENSES.zip').exists():
        with zipfile.ZipFile(ROOT/'LICENSES.zip') as archive:
            for item in archive.infolist():
                target=(destination/item.filename).resolve()
                if not target.is_relative_to(destination.resolve()):raise ValueError('Invalid license archive path')
            archive.extractall(destination)
    print(destination,flush=True)
if __name__=='__main__':main()
