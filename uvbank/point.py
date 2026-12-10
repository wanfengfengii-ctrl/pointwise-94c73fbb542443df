from .merge import unique_rows
from .quorum import Votes


def stream(channel):
    while True:
        block = channel.call('next')
        if not block:
            return
        yield from block


class Point:
    def __init__(self, paths):
        self.votes = Votes(paths)

    def __enter__(self):
        votes = self.votes.__enter__()
        try:
            for ch in votes.channels:
                ch.call('snapshot')
            votes.unlock()
            self.result = unique_rows([stream(ch) for ch in votes.channels])
            return self
        except BaseException:
            votes.stack.close()
            raise

    def rows(self):
        return self.result

    def __exit__(self, *exc):
        self.result.close()
        self.votes.__exit__(*exc)
