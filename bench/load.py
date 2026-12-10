from concurrent.futures import ThreadPoolExecutor
from uvbank.meter import Meter
from uvbank.merge import batches
from .incident import copy_window
from .shift import audit, expect, row, seed


COUNT = 32768
WIDTH = 1024


def records():
    for n in range(COUNT):
        number = str(n).zfill(WIDTH)
        yield [number, 'W', n % 13, 2]


def load(rig):
    old, new = rig.cabinet('old'), rig.cabinet('new')
    for block in batches(records(), 64):
        expect(old.submit_many(block), 'OK')
    seed(old)
    active = (0, 1, 3, 4)
    for i in active:
        rig.call(i, 'meter_start')
    meter = Meter()
    meter.start()
    rig.call(0, 'arm', 'compact.write')
    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(rig.call, 0, 'compact')
        try:
            rig.call(0, 'wait', 'compact.write')
            copy_window(rig, old, new)
        finally:
            rig.call(0, 'release', 'compact.write')
        job.result()
    peaks = [meter.peak()] + [rig.call(i, 'peak') for i in active]
    expect(new.submit(row('E4', 5)), 'OK')
    total, found = audit(new)
    with new.snapshot() as point:
        index = 0
        expected = records()
        for item in point.rows():
            if item[1] == 'W':
                expect(item, next(expected))
                index += 1
    print('payload_bytes=%d copied_rows=%d dose=%d peak_bytes=%s' % (COUNT * WIDTH, index, total, peaks), flush=True)
    expect((index, total, found.get('E1'), found.get('E2')), (COUNT, 17, row('E1', 1), row('E2', 1)))
    if max(peaks) > 8 * 1024 * 1024:
        raise AssertionError('copy working memory exceeded')
