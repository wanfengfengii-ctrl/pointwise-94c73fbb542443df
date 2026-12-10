from contextlib import ExitStack
from .merge import batches
from .wire import Channel


def copy_point(point, destinations):
    with ExitStack() as stack:
        outputs = []
        for path in destinations:
            ch = Channel(path)
            stack.callback(ch.close)
            outputs.append(ch)
        for block in batches(point.rows()):
            for ch in outputs:
                ch.call('install', block)
