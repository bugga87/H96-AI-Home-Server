import unittest
from benchmarks.compare import compare

class CompareTests(unittest.TestCase):
    def test_equal(self):
        self.assertTrue(compare([1, 2], [1, 2])["passed"])
    def test_mismatch(self):
        self.assertFalse(compare([1], [2])["passed"])
    def test_shape(self):
        with self.assertRaises(ValueError):
            compare([1], [])
    def test_nan(self):
        with self.assertRaises(ValueError):
            compare([1], [float("nan")])
