import tempfile
import unittest
from pathlib import Path
from database.history import History
class HistoryTest(unittest.TestCase):
    def test_persistence_and_clear(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.db'; h=History(path); h.add('YOU','hello'); h.add('FRIDAY','hi'); h.close()
            h=History(path); self.assertEqual(h.recent(),[('YOU','hello'),('FRIDAY','hi')]); h.clear(); self.assertEqual(h.recent(),[]); h.close()
