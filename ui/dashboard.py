import html
import logging
from datetime import datetime
import psutil
from PySide6.QtCore import QThreadPool, Slot, QTimer, QSettings, Qt, QSize, QByteArray
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QTextBrowser,QLineEdit,QPushButton,QCheckBox,QFrame,QProgressBar,QMessageBox,QInputDialog,QDialog,QSplitter,QToolButton,QSizePolicy)
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from core.assistant import Assistant
from core.state_manager import State,StateManager
from core.speech_to_text import SpeechToText
from core.text_to_speech import TextToSpeech
from core.workers import Worker
from database.history import History
from ui.hologram import Hologram
from ui.settings import SettingsDialog
from ui.styles import STYLE


def action_button(label, symbol, primary=False):
    paths = {
        'mic': '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M9 22h6"/>',
        'send': '<path d="m22 2-7 20-4-9-9-4 20-7ZM22 2 11 13"/>',
        'stop': '<rect x="5" y="5" width="14" height="14" rx="2"/>'
    }
    icon = QIcon()
    for mode, color in [(QIcon.Mode.Normal, '#67e8f9'), (QIcon.Mode.Disabled, '#64748b')]:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[symbol]}</svg>'
        pix = QPixmap(48, 48)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        QSvgRenderer(QByteArray(svg.encode())).render(painter)
        painter.end()
        icon.addPixmap(pix, mode)
    button = QToolButton()
    button.setText(label)
    button.setIcon(icon)
    button.setIconSize(QSize(26, 26))
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
    button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    button.setMinimumHeight(78)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    background = '#11536a' if primary else '#142c40'
    button.setStyleSheet(f"""QToolButton {{background:{background}; border:1px solid #28546a; border-radius:12px; padding:10px; color:#e1edf7; font-size:15px;}} QToolButton:hover {{background:#1c4258; border-color:#67e8f9;}} QToolButton:pressed {{background:#0d384c;}} QToolButton:disabled {{background:#101b2a; color:#64748b; border-color:#243448;}}""")
    return button

class FridayWindow(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle('F.R.I.D.A.Y. | Personal intelligence'); self.resize(1120,740); self.setMinimumSize(780,550); self.setStyleSheet(STYLE)
        self.engine=Assistant(); self.states=StateManager(); self.stt=SpeechToText(); self.tts=TextToSpeech(self)
        self.tts.finished.connect(self.ready); self.tts.failed.connect(self.error)
        self.pool=QThreadPool(self); self.pool.setMaxThreadCount(1); self.worker=None; self.discard=False
        self.preferences=QSettings('FRIDAY','Dashboard'); self.language=self.preferences.value('language','en-IN',type=str)
        self.save_history=self.preferences.value('history',False,type=bool)
        saved=self.preferences.value('voice','',type=str)
        import os
        if not os.environ.get('FRIDAY_VOICE') and saved in self.tts.voices: self.tts.voice=saved
        self.tts.rate=max(100,min(300,self.preferences.value('rate',175,type=int)))
        self.history=None
        try: self.history=History()
        except Exception: logging.exception('History unavailable')
        root=QVBoxLayout(self); root.setContentsMargins(22,20,22,18); root.setSpacing(14)
        header=QHBoxLayout(); brand=QLabel('F.R.I.D.A.Y.'); brand.setObjectName('brand'); header.addWidget(brand); header.addStretch(); self.clock=QLabel(); header.addWidget(self.clock); self.settings_button=QPushButton('Preferences'); self.settings_button.clicked.connect(self.settings); header.addWidget(self.settings_button); root.addLayout(header)
        split=QSplitter(Qt.Orientation.Horizontal); root.addWidget(split,1)
        left=QFrame(); left.setObjectName('panel'); left.setMinimumWidth(285); ll=QVBoxLayout(left); ll.setContentsMargins(18,16,18,16)
        ll.addWidget(QLabel('01  /  INTELLIGENCE CORE')); self.hologram=Hologram(); self.hologram.set_motion(self.preferences.value('motion',True,type=bool)); ll.addWidget(self.hologram,1)
        self.status=QLabel('IDLE'); self.status.setAlignment(Qt.AlignmentFlag.AlignCenter); self.status.setWordWrap(True); self.status.setStyleSheet('font-size:18px;color:#67e8f9;font-weight:bold;'); ll.addWidget(self.status)
        self.metrics={}
        for name in ('BATTERY','CPU','MEMORY'):
            row=QHBoxLayout(); row.addWidget(QLabel(name)); row.addStretch(); value=QLabel('--'); value.setObjectName('metric'); row.addWidget(value); ll.addLayout(row); bar=QProgressBar(); bar.setRange(0,100); bar.setTextVisible(False); ll.addWidget(bar); self.metrics[name]=(value,bar)
        self.network=QLabel('NETWORK  /  --'); ll.addWidget(self.network); split.addWidget(left)
        right=QFrame(); right.setObjectName('panel'); rl=QVBoxLayout(right); rl.setContentsMargins(18,16,18,16); heading=QHBoxLayout(); heading.addWidget(QLabel('02  /  CONVERSATION')); heading.addStretch(); clear=QPushButton('Clear history'); clear.clicked.connect(self.clear_history); heading.addWidget(clear); rl.addLayout(heading)
        self.log=QTextBrowser(); self.log.setOpenExternalLinks(False); rl.addWidget(self.log,1)
        if self.history and self.save_history:
            try:
                for role,body in self.history.recent(): self.message(role,body,store=False)
            except Exception: logging.exception('History read failed')
        self.message('FRIDAY','Core online. Type help to discover available commands.',store=False)
        quick=QHBoxLayout(); self.quick=[]
        for label,cmd in [('Battery','battery'),('CPU','cpu usage'),('Search',None),('Browser','open browser'),('Safari','open Safari'),('Chrome','open Chrome'),('Edge','open Edge'),('Help','help')]:
            b=QPushButton(label); b.clicked.connect(lambda checked=False,c=cmd:self.quick_action(c)); quick.addWidget(b); self.quick.append(b)
        rl.addLayout(quick)
        self.input=QLineEdit(); self.input.setPlaceholderText('Enter a command…'); self.input.returnPressed.connect(self.submit); rl.addWidget(self.input)
        controls=QHBoxLayout(); self.send=action_button('Send', 'send', primary=True); self.send.setObjectName('primary'); self.send.clicked.connect(self.submit); self.mic=action_button('Listen', 'mic'); self.mic.clicked.connect(self.listen); self.stop=action_button('Stop', 'stop'); self.stop.clicked.connect(self.cancel)
        for w in (self.mic,self.send,self.stop): controls.addWidget(w)
        rl.addLayout(controls); self.voice=QCheckBox('Speak replies'); self.voice.setChecked(self.preferences.value('speak',bool(self.tts.voice),type=bool)); self.voice.toggled.connect(lambda v:self.preferences.setValue('speak',v)); rl.addWidget(self.voice); split.addWidget(right); split.setSizes([350,700])
        self.footer=QLabel(); self.footer.setObjectName('muted'); root.addWidget(self.footer)
        psutil.cpu_percent(interval=None); self.monitor=QTimer(self); self.monitor.timeout.connect(self.update_metrics); self.monitor.start(1500); self.update_metrics(); self.refresh()
    def update_metrics(self):
        self.clock.setText(datetime.now().strftime('%a, %d %b  |  %H:%M:%S'))
        try:
            b=psutil.sensors_battery(); readings={'BATTERY':b.percent if b else None,'CPU':psutil.cpu_percent(interval=None),'MEMORY':psutil.virtual_memory().percent}
            for name,v in readings.items():
                label,bar=self.metrics[name]; label.setText(f'{v:.0f}%' if v is not None else 'N/A'); bar.setValue(int(v or 0))
            up=any(s.isup and not n.startswith(('lo','utun')) for n,s in psutil.net_if_stats().items()); self.network.setText('NETWORK  /  '+('Interface active' if up else 'No active interface'))
        except Exception: self.network.setText('NETWORK  /  Unavailable')
    def message(self,role,body,store=True):
        color={'YOU':'#a5b4fc','FRIDAY':'#67e8f9','ERROR':'#fb7185'}.get(role,'#a5f3fc')
        self.log.append(f'<p style="margin:8px 0;color:{color};font-weight:bold">{html.escape(role)}</p><p style="margin:0 0 12px;color:#e1edf7">{html.escape(str(body)).replace(chr(10),"<br>")}</p>'); self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        if store and self.save_history and self.history:
            try: self.history.add(role,str(body))
            except Exception: logging.exception('History write failed')
    def clear_history(self):
        if QMessageBox.question(self,'Clear history','Delete saved and displayed conversation history?')==QMessageBox.StandardButton.Yes:
            try:
                if self.history: self.history.clear()
                self.log.clear()
            except Exception: QMessageBox.warning(self,'History','Could not clear saved history.')
    def settings(self):
        dialog=SettingsDialog(self)
        if dialog.exec()==QDialog.DialogCode.Accepted:
            self.tts.voice=dialog.voice.currentText() or None; self.tts.rate=dialog.rate.value(); self.language=dialog.lang.currentText(); self.save_history=dialog.history.isChecked(); self.hologram.set_motion(dialog.motion.isChecked()); self.voice.setChecked(dialog.speak.isChecked())
            for k,v in [('voice',self.tts.voice or ''),('rate',self.tts.rate),('language',self.language),('history',self.save_history),('motion',self.hologram.motion)]: self.preferences.setValue(k,v)
            self.preferences.sync(); self.refresh()
    def quick_action(self,cmd):
        if cmd is None:
            query,ok=QInputDialog.getText(self,'Google search','Search query:')
            if not ok or not query.strip(): return
            cmd='search Google for '+query.strip()
        self.input.setText(cmd); self.submit()
    def refresh(self):
        idle=self.states.state==State.IDLE and self.worker is None
        for w in [self.send,self.mic,self.input,self.settings_button,*self.quick]: w.setEnabled(idle)
        self.stop.setEnabled(not idle and not self.discard); self.status.setText(self.states.state.value+(' — cancelling' if self.discard else '')); self.hologram.set_state(self.states.state.value)
        self.footer.setText(f'VOICE  {self.tts.voice or "unavailable"}  •  MIC  {"capture / recognition" if self.states.state==State.LISTENING else "standby"}  •  HISTORY  {"local" if self.save_history and self.history else "off"}  •  Google STT requires internet')
    def set_state(self,state): self.states.transition(state); self.refresh()
    def start_worker(self,fn,callback):
        self.worker=Worker(fn); self.worker.signals.result.connect(callback); self.worker.signals.error.connect(self.worker_error); self.refresh(); self.pool.start(self.worker)
    @Slot()
    def submit(self):
        if self.states.state!=State.IDLE or self.worker is not None:return
        text=self.input.text().strip()
        if text:self.input.clear(); self.command(text)
    def command(self,text):
        self.message('YOU',text); self.set_state(State.THINKING); self.start_worker(lambda:self.engine.respond(text),self.reply)
    @Slot()
    def listen(self):
        if self.states.state!=State.IDLE or self.worker is not None:return
        self.set_state(State.LISTENING); language=self.language; self.start_worker(lambda:self.stt.listen(language),self.heard)
    def clear_worker(self):
        self.worker=None; cancelled=self.discard; self.discard=False
        if cancelled:self.ready()
        return cancelled
    @Slot(object)
    def heard(self,text):
        if not self.clear_worker():self.command(text)
    @Slot(object)
    def reply(self,text):
        if self.clear_worker():return
        self.message('FRIDAY',text)
        if self.voice.isChecked():self.set_state(State.SPEAKING); self.tts.speak(text)
        else:self.ready()
    @Slot(str)
    def worker_error(self,message):
        if not self.clear_worker():self.error(message)
    @Slot(str)
    def error(self,message):
        logging.warning('Assistant operation failed: %s',message); self.set_state(State.ERROR); self.message('ERROR',message); QTimer.singleShot(800,self.ready)
    @Slot()
    def ready(self):self.set_state(State.IDLE); self.input.setFocus()
    @Slot()
    def cancel(self):
        if self.worker is not None:self.discard=True; self.refresh()
        elif self.tts.active:self.tts.stop()
    def closeEvent(self,event):
        if self.worker is not None or self.tts.active:
            self.cancel(); self.message('FRIDAY','Wait for the active operation to finish, then close again.',store=False); event.ignore()
        else:
            self.pool.waitForDone(); self.monitor.stop(); self.hologram.timer.stop(); self.preferences.sync()
            if self.history:self.history.close()
            event.accept()
