from .quorum import Votes
from .transfer import copy_point


def handover(old, new):
    if min(len(old.paths), len(new.paths)) < 2:
        return 'UNAVAILABLE'
    with old.snapshot() as point:
        copy_point(point, new.paths)
    with Votes(new.paths) as target:
        for ch in target.channels:
            ch.call('save', 'OPEN')
    with Votes(old.paths) as source:
        source.channels[0].call('save', 'MOVED')
    return 'OK'
