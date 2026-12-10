from .point import Point
from .quorum import Votes


class Cabinet:
    def __init__(self, paths, side):
        self.paths = tuple(sorted(set(paths)))
        self.side = side

    def submit_many(self, rows):
        if len(self.paths) < 2:
            return 'UNAVAILABLE'
        with Votes(self.paths) as votes:
            modes = [ch.call('mode') for ch in votes.channels]
            if self.side == 'old':
                # The shift is fenced cluster-wide once any reached old
                # machine carries the durable MOVED page.  With three
                # machines and the handover fencing the contacted pair,
                # every possible pair intersects the fenced set.
                if any(mode == 'MOVED' for mode in modes):
                    return 'MOVED'
                if any(mode != 'OPEN' for mode in modes):
                    return 'UNAVAILABLE'
            elif self.side == 'new':
                if any(mode != 'OPEN' for mode in modes):
                    return 'UNAVAILABLE'
            for ch in votes.channels:
                ch.call('append', rows)
            return 'OK'

    def submit(self, row):
        return self.submit_many([row])

    def snapshot(self):
        return Point(self.paths)
