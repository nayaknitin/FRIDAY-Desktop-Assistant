import unittest
from unittest.mock import patch
from core.assistant import Assistant
from core.state_manager import State, StateManager
from modules.calculator import calculate

class Tests(unittest.TestCase):
    def setUp(self): self.engine = Assistant()
    def test_math(self): self.assertEqual(self.engine.respond('Friday, calculate 5 times 3'), 'The answer is 15.')
    def test_precedence(self): self.assertEqual(calculate('2+3*4'), 14)
    def test_unsafe(self):
        for expression in ['__import__("os")', '2**100', 'True', '1j']:
            with self.subTest(expression=expression), self.assertRaises(ValueError): calculate(expression)
    def test_zero(self):
        with self.assertRaises(ZeroDivisionError): calculate('1/0')
    @patch('modules.web_search.webbrowser.open', return_value=True)
    def test_search(self, browser):
        self.engine.respond('Search Google for Time Travel & AI')
        browser.assert_called_once_with('https://www.google.com/search?q=Time+Travel+%26+AI')
    @patch('modules.system_control.psutil.sensors_battery')
    def test_battery(self, battery):
        battery.return_value = None
        self.assertIn('unavailable', self.engine.respond('what is my battery percentage?'))
    def test_unknown(self): self.assertIn('not supported', self.engine.respond('explain quantum computing'))
    def test_state(self):
        s = StateManager(); s.transition(State.LISTENING); s.transition(State.THINKING); s.transition(State.SPEAKING); s.transition(State.IDLE)
        with self.assertRaises(ValueError): s.transition(State.SPEAKING)
    def test_app_allowlist(self): self.assertIn('Supported apps', self.engine.respond('open arbitrary command'))
    def test_help(self): self.assertIn('battery', self.engine.respond('help'))

if __name__ == '__main__': unittest.main()
