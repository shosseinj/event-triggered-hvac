import unittest
from study import *


class Tests(unittest.TestCase):
    def test_heartbeat(self):
        d = simulate(1, "innovation", 10, 0)
        self.assertLessEqual(d.age.max(), 11)

    def test_total_loss(self):
        d = simulate(1, "delta", 0.15, 1)
        self.assertEqual(d.age.max(), N)
        self.assertFalse(d.received.any())

    def test_equivalent_triggers(self):
        a = simulate(1, "periodic", 1)
        b = simulate(1, "innovation", 0)
        pd.testing.assert_frame_equal(a, b)

    def test_clamp(self):
        d = simulate(7, "periodic", 12, 0.30)
        self.assertTrue(d.kW.between(0, 4).all())
        self.assertEqual(d.sent.sum(), N // 12)
