from enum import Enum

class State(str, Enum):
    IDLE = 'IDLE'
    LISTENING = 'LISTENING'
    THINKING = 'THINKING'
    SPEAKING = 'SPEAKING'
    ERROR = 'ERROR'

class StateManager:
    def __init__(self):
        self.state = State.IDLE

    def transition(self, target):
        allowed = {
            State.IDLE: {State.LISTENING, State.THINKING, State.ERROR},
            State.LISTENING: {State.THINKING, State.IDLE, State.ERROR},
            State.THINKING: {State.SPEAKING, State.IDLE, State.ERROR},
            State.SPEAKING: {State.IDLE, State.ERROR},
            State.ERROR: {State.IDLE},
        }
        if target != self.state and target not in allowed[self.state]:
            raise ValueError(f'Invalid transition: {self.state} -> {target}')
        self.state = target
        return target
