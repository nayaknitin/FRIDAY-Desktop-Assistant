from PySide6.QtCore import QObject, QRunnable, Signal, Slot

class WorkerSignals(QObject):
    result = Signal(object)
    error = Signal(str)

class Worker(QRunnable):
    def __init__(self, function):
        super().__init__()
        self.function = function
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        try:
            result = self.function()
        except Exception as exc:
            self.signals.error.emit(str(exc) or type(exc).__name__)
        else:
            self.signals.result.emit(result)
