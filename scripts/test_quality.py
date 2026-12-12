import unittest
from quality import score


class KnownItem(unittest.TestCase):
    def hit(self, rounds):
        return score({"x": [{"ranking": r} for r in rounds]},
                     {"x": {"targets": ["A"], "k": 1, "deadline": 2}})[0]

    def test_second(self):
        self.assertEqual(self.hit([["B","A"],["A"]])["first_top_k"], 2)

    def test_missed(self):
        self.assertFalse(self.hit([[],["B"]])["passed"])

    def test_late(self):
        self.assertFalse(self.hit([[],[],["A"]])["passed"])

    def test_missing_cases(self):
        with self.assertRaises(ValueError):
            score({}, {})


if __name__ == "__main__":
    unittest.main()
