"""Tests for the exact-arithmetic feature (Fraction instead of float)."""

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from pyeqsolver import EquationParser, GaussianSolver
from pyeqsolver.exceptions import InconsistentSystemException


def solve(text, exact):
    """Write ``text`` to a temp file, parse it and solve it."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "eq.txt"
        path.write_text(text, encoding="utf-8")
        matrix, variables = EquationParser(path, exact=exact).parse()
        return GaussianSolver(matrix, variables, exact=exact).solve()


class TestExactMode(unittest.TestCase):
    def test_answers_are_exact_fractions(self):
        result = solve("3x + 2y = 1\n2x + 5y = 1\n", exact=True)
        self.assertEqual(result, {"x": Fraction(3, 11), "y": Fraction(1, 11)})

    def test_float_mode_is_only_approximate(self):
        result = solve("3x + 2y = 1\n2x + 5y = 1\n", exact=False)
        self.assertAlmostEqual(result["x"], 3 / 11, places=9)
        self.assertNotIsInstance(result["x"], Fraction)

    def test_decimal_in_file_is_converted_exactly(self):
        self.assertEqual(solve("0.1x = 0.3\n", exact=True), {"x": Fraction(3)})

    def test_tiny_difference_float_fails_exact_succeeds(self):
        system = "x + y = 2\nx + 1.000000000001y = 3\n"
        with self.assertRaises(InconsistentSystemException):
            solve(system, exact=False)          # float: tolerance hides the difference
        result = solve(system, exact=True)      # exact: finds the real solution
        self.assertEqual(result["y"], Fraction(10**12))

    def test_real_errors_still_detected_in_exact_mode(self):
        with self.assertRaises(InconsistentSystemException):
            solve("x + y = 2\nx + y = 3\n", exact=True)


if __name__ == "__main__":
    unittest.main()