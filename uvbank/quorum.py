from contextlib import ExitStack
from .wire import Channel


class Votes:
    def __init__(self, paths):
        self.paths = tuple(sorted(set(paths)))
        self.stack = ExitStack()
        self.channels = []

    def __enter__(self):
        if len(self.paths) < 2:
            raise ConnectionError('fewer than two reachable recording machines')
        try:
            for path in self.paths:
                ch = Channel(path)
                self.stack.callback(ch.close)
                ch.call('lock')
                self.channels.append(ch)
        except BaseException:
            self.stack.close()
            raise
        return self

    def unlock(self):
        for ch in self.channels:
            ch.call('unlock')

    def __exit__(self, *exc):
        self.stack.close()
