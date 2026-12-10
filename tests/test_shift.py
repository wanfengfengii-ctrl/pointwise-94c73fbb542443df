import unittest
from bench.rig import Rig
from bench.shift import audit, point_dose, row, seed
from uvbank.handover import handover


class ShiftTest(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.addCleanup(self.rig.__exit__)
        self.rig.start()
        self.old = self.rig.cabinet('old')
        self.new = self.rig.cabinet('new')

    def test_quorum_and_old_point(self):
        seed(self.old)
        alternate = self.rig.cabinet('old', (1, 2))
        with self.old.snapshot() as first:
            self.assertEqual(alternate.submit(row('E1', 1)), 'OK')
            self.assertEqual(alternate.submit(row('E1', 1)), 'OK')
            self.rig.call(1, 'compact')
            self.assertEqual(point_dose(first), 10)
        self.rig.stop()
        self.rig.start()
        total, found = audit(self.rig.cabinet('old', (0, 2)))
        self.assertEqual(total, 11)
        self.assertEqual(found['E1'], row('E1', 1))

    def test_static_handover(self):
        self.assertEqual(self.new.submit(row('E4', 5)), 'UNAVAILABLE')
        seed(self.old)
        self.assertEqual(handover(self.old, self.new), 'OK')
        self.assertEqual(self.old.submit(row('E3', 3)), 'MOVED')
        self.assertEqual(self.new.submit(row('E4', 5)), 'OK')
        self.assertEqual(audit(self.new)[0], 15)

    def test_empty_and_one_machine(self):
        self.assertEqual(audit(self.old), (0, {}))
        self.assertEqual(self.rig.cabinet('old', (0,)).submit(row('E1', 1)), 'UNAVAILABLE')
