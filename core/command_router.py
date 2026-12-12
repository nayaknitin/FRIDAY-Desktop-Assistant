import re
from modules import system_control as system
from modules.calculator import calculate
from modules.web_search import search

class CommandRouter:
    def __init__(self):
        self.routes = [
            (r'(?:search(?: google)?(?: for)?|google)\s+(.+)', lambda m: search(m[1])),
            (r'(?:calculate|compute|what is)\s+([\d(+-].*)', lambda m: f'The answer is {calculate(m[1])}.'),
            (r'open\s+(.+)', lambda m: system.open_app(m[1])),
            (r'(?:what is my |what is the |check |show |tell me my )?battery(?: (?:percentage|status|level))?\??', lambda m: system.battery()),
            (r'(?:what is my |check |show )?cpu(?: usage)?\??', lambda m: system.cpu()),
            (r'(?:what is my |check |show )?(?:ram|memory)(?: usage)?\??|how much ram is being used\??', lambda m: system.ram()),
            (r'(?:what time is it|what is the time|tell me the time|time)\??', lambda m: system.clock()),
            (r'(?:what is (?:the|today.s) date|today.s date|date|what day is it)\??', lambda m: system.date()),
            (r'(?:hello|hi|hey)(?: friday)?[.!]?', lambda m: 'Hello. How may I assist you?'),
            (r'(?:help|what can you do)\??', lambda m: 'Try battery, CPU usage, RAM usage, time, date, calculate 5 times 3, open Safari, or search Google for Python.'),
        ]

    def route(self, text):
        text = re.sub(r'^(?:hey\s+)?(?:f\.r\.i\.d\.a\.y\.|friday)(?:[,!:]\s*|\s+|$)', '', text.strip(), flags=re.I).strip()
        if not text:
            return 'I am ready. How may I assist you?'
        for pattern, action in self.routes:
            match = re.fullmatch(pattern, text, flags=re.I)
            if match:
                return action(match)
        return 'That command is not supported yet. Type help for available commands.'
