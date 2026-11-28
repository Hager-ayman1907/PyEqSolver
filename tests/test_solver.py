"""Solver tests: cases 1-9."""

import unittest
from pathlib import Path

from pyeqsolver import EquationParser, GaussianSolver
from pyeqsolver.exceptions import (
    DimensionMismatchException,
    InconsistentSystemException,
    InfiniteSolutionsException,
)

DATA = Path(__file__).parent 


def solve_file(name):
    """Parse a file from tests/data, then solve it."""
    matrix, variables = EquationParser(file_path=DATA / name).parse()
    return GaussianSolver(matrix=matrix, variables=variables).solve()


class TestSolverCases(unittest.TestCase):
    def check(self, actual, expected):
        self.assertEqual(set(actual), set(expected))
        for name, value in expected.items():
            self.assertAlmostEqual(actual[name], value, places=4)

    def test_case01_basic(self):
        self.check(solve_file("case01_basic.txt"), {"x1": 0, "x2": 1, "x3": 2})

    def test_case02_row_swap(self):
        self.check(solve_file("case02_row_swap.txt"), {"x": 1, "y": 2, "z": 3})

    def test_case03_decimals(self):
        self.check(solve_file("case03_decimals.txt"), {"a": 1, "b": 2})

    def test_case04_single_equation(self):
        self.check(solve_file("case04_single.txt"), {"x": 0.3333})

    def test_case05_repeated_variable(self):
        self.check(solve_file("case05_repeated.txt"), {"x": 2})

    def test_case06_extra_consistent_equation(self):
        self.check(solve_file("case06_extra_equation.txt"), {"x": 2, "y": 1})

    def test_case07_inconsistent(self):
        with self.assertRaises(InconsistentSystemException):
            solve_file("case07_inconsistent.txt")

    def test_case08_infinite_solutions(self):
        with self.assertRaises(InfiniteSolutionsException):
            solve_file("case08_infinite.txt")

    def test_case09_dimension_mismatch(self):
        with self.assertRaises(DimensionMismatchException):
            solve_file("case09_dimension.txt")


if __name__ == "__main__":
    unittest.main()