from threading import Event, Lock


class Gates:
    def __init__(self):
        self.lock = Lock()
        self.pending = {}

    def arm(self, name):
        with self.lock:
            self.pending[name] = (Event(), Event())

    def hit(self, name):
        with self.lock:
            pair = self.pending.get(name)
        if pair:
            pair[0].set()
            pair[1].wait()

    def wait(self, name):
        with self.lock:
            seen, _ = self.pending[name]
        if not seen.wait(60):
            raise TimeoutError(name)
        return name

    def release(self, name):
        with self.lock:
            _, resume = self.pending.pop(name)
            resume.set()
