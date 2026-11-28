"""Unit tests for EquationParser."""

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from pyeqsolver import EquationParser
from pyeqsolver.exceptions import InvalidFileFormatException, PyEqSolverError

DATA = Path(__file__).parent      # it represent the test folder


def parse_text(text, **kwargs):
    """Write ``text`` to a temporary file and parse it."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "equations.txt"
        path.write_text(text, encoding="utf-8")
        return EquationParser(file_path=str(path), **kwargs).parse()

class ValidInputTests(unittest.TestCase):
    def test_case01_matrix_and_variable_order(self):
        matrix, variables = EquationParser(DATA / "case01_basic.txt").parse()
        self.assertEqual(variables, ["x1", "x2", "x3"])
        self.assertEqual(matrix,[[10.0, 5.0, 0.0, 5.0], [0.0, 4.0, 3.0, 10.0], [1.0, 0.0, 6.0, 12.0]])

    def test_case03_decimals(self):
        matrix, variables = EquationParser(DATA / "case03_decimals.txt").parse()
        self.assertEqual(variables, ["a", "b"])
        self.assertEqual(matrix, [[0.5, 1.5, 3.5], [2.0, -1.0, 0.0]])

    def test_case05_repeated_variables_are_added(self):
        matrix, variables = EquationParser(DATA / "case05_repeated.txt").parse()
        self.assertEqual(variables, ["x"])
        self.assertEqual(matrix, [[5.0, 10.0]])

    def test_varied_syntax_file(self):
        matrix, variables = EquationParser(DATA / "example2_varied_syntax.txt").parse()
        self.assertEqual(variables, ["x", "y", "z"])
        self.assertEqual(matrix,[[1.0, 1.0, 1.0, 6.0], [0.0, 2.0, 5.0, -4.0], [2.0, 5.0, -1.0, 27.0]])

class InvalidInputTests(unittest.TestCase):
    def assert_invalid(self, text, *fragments):
        with self.assertRaises(InvalidFileFormatException) as ctx:
            parse_text(text)
        for fragment in fragments:
            self.assertIn(fragment, str(ctx.exception))

    def test_case10_missing_equals_names_line_and_text(self):
        with self.assertRaises(InvalidFileFormatException) as ctx:
            EquationParser(DATA / "case10_missing_equals.txt").parse()
        self.assertIn("Line 1", str(ctx.exception))
        self.assertIn("2x + 3y 7", str(ctx.exception))

    def test_case11_brackets(self):
        with self.assertRaises(InvalidFileFormatException):
            EquationParser(DATA / "case11_brackets.txt").parse()

    def test_case12_only_comments(self):
        with self.assertRaises(InvalidFileFormatException):
            EquationParser(DATA / "case12_only_comments.txt").parse()

    def test_case12_empty_file(self):
        self.assert_invalid("")

    def test_case13_missing_file(self):
        with self.assertRaises(FileNotFoundError) as ctx:
            EquationParser(DATA / "does_not_exist.txt").parse()
        self.assertIn("does_not_exist.txt", str(ctx.exception))

if __name__ == "__main__":
    unittest.main()