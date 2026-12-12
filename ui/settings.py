from PySide6.QtWidgets import QDialog,QFormLayout,QComboBox,QSpinBox,QCheckBox,QDialogButtonBox,QLabel

class SettingsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent); self.setWindowTitle('F.R.I.D.A.Y. | Preferences')
        form=QFormLayout(self)
        self.voice=QComboBox(); self.voice.addItems(parent.tts.voices)
        if parent.tts.voice: self.voice.setCurrentText(parent.tts.voice)
        self.rate=QSpinBox(); self.rate.setRange(100,300); self.rate.setValue(parent.tts.rate); self.rate.setSuffix(' wpm')
        self.lang=QComboBox(); self.lang.addItems(['en-IN','en-US','en-GB','hi-IN']); self.lang.setCurrentText(parent.language)
        self.motion=QCheckBox('Animate hologram'); self.motion.setChecked(parent.hologram.motion)
        self.history=QCheckBox('Save conversation locally'); self.history.setChecked(parent.save_history)
        self.speak=QCheckBox('Speak replies'); self.speak.setChecked(parent.voice.isChecked())
        for label,widget in [('Voice',self.voice),('Speech speed',self.rate),('Recognition language',self.lang),('',self.motion),('',self.history),('',self.speak)]: form.addRow(label,widget)
        note=QLabel('Voice input sends audio to Google only when you press Listen.'); note.setWordWrap(True); form.addRow(note)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject); form.addRow(buttons)
