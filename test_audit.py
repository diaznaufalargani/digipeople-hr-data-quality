import unittest
from audit import clean, compare, demo


class AuditTests(unittest.TestCase):
    def test_repair(self):
        source = demo()
        actual, counts = clean(source)
        self.assertEqual(source[1]["TeamWork"], 3000)
        self.assertEqual([r["TeamWork"] for r in actual], [3, 3, 2, 4, 3])
        self.assertEqual(actual[0]["Gender"], "Female")
        self.assertEqual(actual[3]["Origin"], "East")
        self.assertEqual(counts["TeamWork"], {"missing": 1, "anomaly": 1})
        self.assertEqual(counts["Origin"], {"missing": 1, "label": 1})

    def test_unchanged_on_second_pass(self):
        first, _ = clean(demo())
        second, counts = clean(first)
        self.assertEqual(first, second)
        self.assertFalse(any(counts.values()))

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            clean(demo() + demo())

    def test_reference(self):
        actual = demo()
        compare(actual, list(reversed(demo())))
        actual[0]["TeamWork"] = 1
        with self.assertRaises(ValueError):
            compare(actual, demo())
