from concurrent.futures import ThreadPoolExecutor
from uvbank.handover import handover
from .shift import audit, expect, late, point_dose, row, seed


def reopen(rig, boundary):
    old, new = rig.cabinet('old'), rig.cabinet('new')
    seed(old)
    with old.snapshot() as first, ThreadPoolExecutor(2) as pool:
        rig.call(0, 'arm', 'compact.write')
        compact = pool.submit(rig.call, 0, 'compact')
        try:
            rig.call(0, 'wait', 'compact.write')
            late(old)
            previous = point_dose(first)
            current, _ = audit(old)
            print('compact old_point=%d current=%d' % (previous, current), flush=True)
            expect((previous, current), (10, 12))
        finally:
            rig.call(0, 'release', 'compact.write')
        compact.result(timeout=60)
    name = 'activate.' + boundary
    rig.call(3, 'arm', name)
    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(handover, old, new)
        try:
            observed = rig.call(3, 'wait', name)
        finally:
            rig.stop()
        try:
            job.result(timeout=15)
        except (OSError, EOFError):
            pass
        else:
            raise AssertionError('interrupted transfer returned normally')
    print('interrupted_at=%s' % observed, flush=True)
    rig.start()
    old, new = rig.cabinet('old', (1, 2)), rig.cabinet('new', (1, 2))
    expect(handover(old, new), 'OK')
    expect(new.submit(row('E4', 5)), 'OK')
    for number in ('E1', 'E2'):
        expect(new.submit(row(number, 1)), 'OK')
    total, found = audit(new)
    print('reopened dose=%d receipts=%s' % (total, ','.join(sorted(found))), flush=True)
    expect(total, 17)
    expect(found, {key: row(key, value) for key, value in [('BASE', 10), ('E1', 1), ('E2', 1), ('E4', 5)]})
    rig.stop()
    rig.start()
    expect(audit(rig.cabinet('new', (0, 2))), (total, found))
