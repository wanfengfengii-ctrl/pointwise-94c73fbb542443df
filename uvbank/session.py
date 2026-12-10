from itertools import islice
from .compaction import compact


class Session:
    def __init__(self, machine):
        self.m = machine
        self.locked = False
        self.reader = None
        self.scanner = None

    def close(self):
        if self.reader:
            self.reader.close()
            self.reader = None
        if self.scanner is not None:
            self.scanner.close()
            self.scanner = None
        if self.locked:
            self.m.admission.release()
            self.locked = False

    def run(self, op, args):
        m = self.m
        if op == 'lock' and not self.locked:
            m.admission.acquire()
            self.locked = True
            return True
        if op == 'unlock' and self.locked:
            m.admission.release()
            self.locked = False
            return True
        if op == 'mode':
            return m.pages.mode
        if op == 'append' and self.locked:
            m.ledger.append(args[0])
            return len(args[0])
        if op == 'install':
            m.ledger.append(args[0])
            m.gates.hit('copy.write')
            return len(args[0])
        if op == 'save' and self.locked:
            m.pages.save(args[0], m.gates)
            return m.pages.mode
        if op == 'snapshot' and self.locked and self.reader is None:
            self.reader = m.ledger.snapshot()
            return True
        if op == 'next' and self.reader:
            return list(islice(self.reader.rows, 32))
        if op == 'scan' and self.locked and self.scanner is None:
            self.scanner = m.ledger.scan()
            return True
        if op == 'scan_next' and self.scanner is not None:
            return self.scanner.next_batch()
        if op == 'compact':
            compact(m.ledger, m.gates)
            return True
        if op in ('arm', 'wait', 'release'):
            return getattr(m.gates, op)(args[0])
        if op == 'meter_start':
            m.meter.start()
            return True
        if op == 'peak':
            return m.meter.peak()
        raise ValueError('unexpected operation ' + op)
