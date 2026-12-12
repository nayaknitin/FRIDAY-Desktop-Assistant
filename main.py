import sys
import logging
from PySide6.QtWidgets import QApplication
from ui.dashboard import FridayWindow

def main():
    logging.basicConfig(level=logging.WARNING)
    app=QApplication(sys.argv); app.setApplicationName('FRIDAY')
    window=FridayWindow(); window.show(); return app.exec()

if __name__=='__main__':sys.exit(main())
