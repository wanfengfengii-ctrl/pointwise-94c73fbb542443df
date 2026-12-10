from heapq import merge
from itertools import groupby, islice
from operator import itemgetter


def unique_rows(streams):
    ordered = merge(*streams, key=itemgetter(0))
    for _, group in groupby(ordered, key=itemgetter(0)):
        first = next(group)
        for other in group:
            if other != first:
                raise ValueError('conflicting exposure contents')
        yield first


def batches(rows, size=32):
    it = iter(rows)
    while True:
        block = list(islice(it, size))
        if not block:
            break
        yield block
