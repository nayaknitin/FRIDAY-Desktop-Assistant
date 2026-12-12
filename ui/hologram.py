import math
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QRadialGradient, QFont
from PySide6.QtWidgets import QWidget

class Hologram(QWidget):
    def __init__(self):
        super().__init__(); self.state='IDLE'; self.angle=0; self.motion=True
        self.setMinimumSize(270,270)
        self.timer=QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(33)
    def tick(self):
        if self.isVisible():
            self.angle=(self.angle+{'IDLE':0.4,'LISTENING':1.3,'THINKING':2.5,'SPEAKING':1.1,'ERROR':0.3}.get(self.state,0.4))%360; self.update()
    def set_state(self,state):
        self.state=state; self.update()
    def set_motion(self,enabled):
        self.motion=enabled
        if enabled: self.timer.start(33)
        else: self.timer.stop(); self.update()
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale=min(self.width(),self.height())/300; p.translate(self.width()/2,self.height()/2); p.scale(scale,scale)
        c=QColor({'IDLE':'#22d3ee','LISTENING':'#60a5fa','THINKING':'#a78bfa','SPEAKING':'#2dd4bf','ERROR':'#fb7185'}.get(self.state,'#22d3ee'))
        g=QRadialGradient(QPointF(0,0),140); glow=QColor(c); glow.setAlpha(75); g.setColorAt(0,glow); glow.setAlpha(0); g.setColorAt(1,glow)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(g); p.drawEllipse(QPointF(0,0),140,140); p.setBrush(Qt.BrushStyle.NoBrush)
        for r in (42,64,85,104,121):
            faint=QColor(c); faint.setAlpha(45); p.setPen(QPen(faint,1)); p.drawEllipse(QPointF(0,0),r,r)
        for i,r in enumerate((65,87,105,121)):
            p.setPen(QPen(c, 2.6 if i%2 else 1.5)); rect=QRectF(-r,-r,2*r,2*r)
            for j in range(3): p.drawArc(rect,int((j*120+self.angle*(-1 if i%2 else 1)+i*33)*16),int((72-i*8)*16))
        for i in range(60):
            a=i*math.pi/30; r=130 if i%5==0 else 125; faint=QColor(c); faint.setAlpha(170 if i%5==0 else 55); p.setPen(QPen(faint,1)); p.drawLine(QPointF(122*math.cos(a),122*math.sin(a)),QPointF(r*math.cos(a),r*math.sin(a)))
        pulse=3*math.sin(math.radians(self.angle*3)) if self.state in ('LISTENING','SPEAKING') else 0
        p.setPen(QPen(c,2)); p.drawEllipse(QPointF(0,0),37+pulse,37+pulse)
        p.setFont(QFont('Arial',22,QFont.Weight.Bold)); p.drawText(QRectF(-36,-27,72,54),Qt.AlignmentFlag.AlignCenter,'F')
        p.end()
