from concurrent.futures import ThreadPoolExecutor
from uvbank.handover import handover
from .shift import audit, expect, late, point_dose, row, seed


def copy_window(rig, old, new):
    rig.call(3, 'arm', 'copy.write')
    with old.snapshot() as first, ThreadPoolExecutor(1) as pool:
        job = pool.submit(handover, old, new)
        try:
            rig.call(3, 'wait', 'copy.write')
            late(old)
            previous = point_dose(first)
            current, _ = audit(old)
            print('copy old_point=%d current=%d' % (previous, current), flush=True)
            expect((previous, current), (10, 12))
        finally:
            rig.call(3, 'release', 'copy.write')
        expect(job.result(timeout=60), 'OK')


def delta(rig):
    old, new = rig.cabinet('old'), rig.cabinet('new')
    seed(old)
    copy_window(rig, old, new)
    expect(new.submit(row('E4', 5)), 'OK')
    total, found = audit(new)
    print('installed dose=%d receipts=%s' % (total, sorted(found)), flush=True)
    expect((total, found.get('E1'), found.get('E2')), (17, row('E1', 1), row('E2', 1)))


def split(rig):
    old, new = rig.cabinet('old'), rig.cabinet('new')
    seed(old)
    late(old)
    expect(handover(old, new), 'OK')
    e4 = new.submit(row('E4', 5))
    expect(e4, 'OK')
    alternate = rig.cabinet('old', (1, 2))
    e3 = alternate.submit(row('E3', 3))
    old_total, old_found = audit(alternate)
    total, found = audit(new)
    print('E3=%s E4=%s old=%d new=%d new_E3=%r' % (e3, e4, old_total, total, found.get('E3')), flush=True)
    if e3 == 'OK' and old_found.get('E3') == row('E3', 3) and 'E3' not in found and found.get('E4') == row('E4', 5):
        print('SPLIT_DOSE', flush=True)
        return 1
    if e3 not in ('MOVED', 'UNAVAILABLE') or total != 17:
        raise AssertionError('handover receipts disagree')
    return 0
