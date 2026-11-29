"""Vector notation + TAB. Hit targets and rendering use the same Note objects."""
from PySide6.QtCore import Qt, QRectF, QPointF, Signal, QSize
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPainterPath
from PySide6.QtWidgets import QWidget
from .music import LETTERS, Exercise, display_name
from .i18n import tr

INK=QColor('#223844');MUTED=QColor('#6d818a');GREEN=QColor('#087d70');ORANGE=QColor('#b86123');BLUE=QColor('#526ab3')
COLORS={'root':GREEN,'chord':INK,'passing':BLUE,'approach':ORANGE}


def written_step(note):
    alteration=note.spelling.count('#')-note.spelling.count('b')
    natural=note.midi+12-alteration
    return (natural//12-1)*7+LETTERS.index(note.spelling[0])


class ScoreView(QWidget):
    noteClicked=Signal(int,int)

    def __init__(self,parent=None):
        super().__init__(parent);self.exercise=None;self.active=(-1,-1);self.selected=(0,0);self.hits=[];self.bar_rects=[]
        self.language='de';self.setMinimumWidth(600);self.setMouseTracking(True);self.set_language('de')

    def set_language(self,language):
        self.language=language
        self.setAccessibleName(tr('Noten und TAB. Noten anklicken, um ihre Funktion zu erklären.',language));self.update()

    def columns(self):return 2 if self.width()>=820 else 1
    def set_exercise(self,exercise):
        self.exercise=exercise;self.active=(-1,-1);self.selected=(0,0);self.update_height();self.update()
    def update_height(self):
        if self.exercise:self.setMinimumHeight(((len(self.exercise.bars)+self.columns()-1)//self.columns())*266+10)
    def resizeEvent(self,event):super().resizeEvent(event);self.update_height()
    def sizeHint(self):return QSize(920,540)
    def set_active(self,bar,beat):
        self.active=(bar,beat);self.update()
    def select(self,bar,note):self.selected=(bar,note);self.update();self.noteClicked.emit(bar,note)
    def mouseMoveEvent(self,event):
        self.setCursor(Qt.CursorShape.PointingHandCursor if any(r.contains(event.position()) for r,_,_ in self.hits) else Qt.CursorShape.ArrowCursor)
    def mousePressEvent(self,event):
        for rect,bar,note in reversed(self.hits):
            if rect.contains(event.position()):self.select(bar,note);break

    def paintEvent(self,event):
        if not self.exercise:return
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing);self.hits=[];self.bar_rects=[]
        cols=self.columns();gap=14;cw=(self.width()-10-(cols-1)*gap)/cols
        for i,bar in enumerate(self.exercise.bars):
            x=5+(i%cols)*(cw+gap);y=6+(i//cols)*266
            self.bar_rects.append(QRectF(x,y,cw,250))
            active=self.active[0]==i
            p.setPen(QPen(QColor('#66c8b4') if active else QColor('#d9e2e3'),2 if active else 1))
            p.setBrush(QColor('#f5fffb') if active else QColor('#fcfdfb'));p.drawRoundedRect(QRectF(x,y,cw,250),13,13)
            p.setPen(GREEN);p.setFont(QFont('Segoe UI',14,QFont.Weight.Bold));p.drawText(QPointF(x+18,y+29),bar.chord.name(self.exercise.config.german))
            caption=(f'Bar {i+1}'+(' · Ending' if bar.closing else '')) if self.language=='en' else (f'Takt {i+1}'+(' · Schluss' if bar.closing else ''))
            p.setPen(MUTED);p.setFont(QFont('Segoe UI',9));p.drawText(QRectF(x+80,y+12,cw-97,22),Qt.AlignmentFlag.AlignRight,caption)
            base=y+99;left=x+62;right=x+cw-13;usable=right-left
            p.setPen(QPen(QColor('#9caeb4'),.7))
            for line in range(5):p.drawLine(QPointF(x+14,base-line*8),QPointF(right,base-line*8))
            self.clef(p,x+18,base)
            p.setFont(QFont('Segoe UI',10,QFont.Weight.Bold));p.setPen(INK)
            p.drawText(QPointF(x+43,base-16),'4');p.drawText(QPointF(x+43,base-2),'4')
            tabtop=y+153
            p.setFont(QFont('Segoe UI',9,QFont.Weight.Bold))
            for st,s in enumerate(('G','D','A','E')):
                ly=tabtop+st*16;p.setPen(MUTED);p.drawText(QPointF(x+20,ly+4),s)
                p.setPen(QPen(QColor('#b4c2c6'),.7));p.drawLine(QPointF(x+38,ly),QPointF(right,ly))
            quarter=0;seen={}
            for j,note in enumerate(bar.notes):
                nx=left+usable*(quarter+.5)/4;ny=base-(written_step(note)-18)*4
                color=COLORS[note.role];is_active=active and quarter<=self.active[1]<quarter+note.beats
                if is_active:
                    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#def3eb'));p.drawRoundedRect(QRectF(nx-usable/9,y+42,usable/4.5,193),6,6)
                if self.selected==(i,j):
                    p.setBrush(Qt.BrushStyle.NoBrush);p.setPen(QPen(QColor('#93b7c6'),1,Qt.PenStyle.DotLine));p.drawRoundedRect(QRectF(nx-20,y+43,40,183),6,6)
                p.setPen(QPen(INK,.9))
                if ny>base:
                    for k in range(1,int((ny-base)//8)+1):p.drawLine(QPointF(nx-8,base+k*8),QPointF(nx+8,base+k*8))
                elif ny<base-32:
                    for k in range(1,int((base-32-ny)//8)+1):p.drawLine(QPointF(nx-8,base-32-k*8),QPointF(nx+8,base-32-k*8))
                p.setBrush(QColor('#fcfdfb') if note.beats==4 else color);p.setPen(QPen(color,1.3));p.drawEllipse(QRectF(nx-5,ny-3.3,10,6.6))
                if note.beats!=4:
                    if ny>=base-16:p.drawLine(QPointF(nx+4.4,ny),QPointF(nx+4.4,ny-27))
                    else:p.drawLine(QPointF(nx-4.4,ny),QPointF(nx-4.4,ny+27))
                # No key signature is printed: accidentals are explicit and apply within each bar.
                letter_step=written_step(note);alt=note.spelling.count('#')-note.spelling.count('b')
                previous=seen.get(letter_step,0)
                if previous!=alt:
                    symbol='♯'*alt if alt>0 else '♭'*(-alt) if alt<0 else '♮'
                    p.setFont(QFont('Segoe UI Symbol',13));p.setPen(color);p.drawText(QPointF(nx-18-(len(symbol)-1)*7,ny+5),symbol)
                seen[letter_step]=alt
                p.setFont(QFont('Segoe UI',10,QFont.Weight.DemiBold));p.setPen(color)
                p.drawText(QRectF(nx-36,y+116,72,24),Qt.AlignmentFlag.AlignCenter,display_name(note.spelling,self.exercise.config.german))
                ty=tabtop+(note.string-1)*16
                p.fillRect(QRectF(nx-13,ty-11,26,22),QColor('#def3eb') if is_active else QColor('#fcfdfb'))
                if is_active:p.setPen(Qt.PenStyle.NoPen);p.setBrush(GREEN);p.drawEllipse(QRectF(nx-14,ty-14,28,28));p.setPen(QColor('white'))
                else:p.setPen(color)
                p.setFont(QFont('Consolas',12,QFont.Weight.Bold));p.drawText(QRectF(nx-18,ty-14,36,27),Qt.AlignmentFlag.AlignCenter,str(note.fret))
                p.setPen(MUTED);p.setFont(QFont('Segoe UI',9));p.drawText(QRectF(nx-30,y+218,60,20),Qt.AlignmentFlag.AlignCenter,('Hold 1–4' if self.language=='en' else '1–4 halten') if note.beats==4 else str(quarter+1))
                self.hits.append((QRectF(nx-22,y+43,44,189),i,j));quarter+=note.beats
        p.end()

    @staticmethod
    def clef(p,x,base):
        fy=base-24;p.setPen(QPen(INK,1.8));path=QPainterPath(QPointF(x+1,fy))
        path.cubicTo(x-2,fy-14,x+18,fy-14,x+14,fy+1);path.cubicTo(x+12,fy+11,x+5,fy+17,x,fy+19)
        p.drawPath(path);p.setBrush(INK);p.drawEllipse(QRectF(x-1,fy-2,4,4));p.drawEllipse(QRectF(x+18,fy-6,2.8,2.8));p.drawEllipse(QRectF(x+18,fy+2,2.8,2.8))
