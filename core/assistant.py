from core.command_router import CommandRouter

class Assistant:
    def __init__(self, router=None):
        self.router = router or CommandRouter()

    def respond(self, text):
        return self.router.route(text)
