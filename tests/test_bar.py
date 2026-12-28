"""The bar at the bottom: what it says about the character."""
import unittest

from questcompass.guide import stats


class Bar(unittest.TestCase):
    def test_all(self):
        self.assertEqual(stats({"jobs": {"1": 75, "13": 37}, "gil": 1234567, "bag": [61, 80], "exp": [39800, 44000]}),
                         {"job": "WAR75/NIN37", "gil": "1,234,567 gil", "bag": "Bag 61/80", "exp": "4,200 EXP to 76"})

    def test_unknown_is_left_out(self):
        self.assertEqual(stats({}), {"job": "", "gil": "", "bag": "", "exp": ""})

    def test_no_next_level_at_the_top(self):
        self.assertEqual(stats({"jobs": {"3": 99}, "exp": [0, 56000]})["exp"], "")


if __name__ == "__main__":
    unittest.main()
