import unittest
import app

class CostTest(unittest.TestCase):
    def test_cost(self):
        self.assertAlmostEqual(app.cost("small", 1_000_000, 1_000_000), 2.0)

    def test_bad_input(self):
        for args in (("nope", 1, 1), ("small", -1, 1), ("small", "5", 1)):
            with self.assertRaises(ValueError):
                app.cost(*args)

if __name__ == "__main__":
    unittest.main()
