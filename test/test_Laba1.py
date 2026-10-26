import unittest
import sys
import os

# Добавляем корневую папку проекта в путь поиска
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Импортируем из Laba1.py (или из src/Laba1.py, если файл там)
from src.Laba1 import parse_side, classify_triangle, compute_vertices, COORDS_ERROR, COORDS_INVALID


class TestParseSide(unittest.TestCase):
    """Тесты для функции парсинга стороны"""

    def test_valid_integer_string(self):
        self.assertEqual(parse_side("10"), 10.0)

    def test_valid_float_string(self):
        self.assertAlmostEqual(parse_side("5.5"), 5.5)

    def test_negative_number_returns_none(self):
        self.assertIsNone(parse_side("-5"))

    def test_zero_returns_none(self):
        self.assertIsNone(parse_side("0"))

    def test_non_numeric_string_returns_none(self):
        self.assertIsNone(parse_side("abc"))

    def test_empty_string_returns_none(self):
        self.assertIsNone(parse_side(""))

    def test_whitespace_string_returns_none(self):
        self.assertIsNone(parse_side("   "))

    def test_inf_returns_none(self):
        self.assertIsNone(parse_side("inf"))


class TestClassifyTriangle(unittest.TestCase):
    """Тесты для классификации треугольников"""

    def test_equilateral_triangle(self):
        kind, coords = classify_triangle("3", "3", "3")
        self.assertEqual(kind, "равносторонний")
        self.assertNotEqual(coords, COORDS_ERROR)
        self.assertNotEqual(coords, COORDS_INVALID)

    def test_isosceles_triangle(self):
        kind, coords = classify_triangle("5", "5", "8")
        self.assertEqual(kind, "равнобедренный")

    def test_scalene_triangle(self):
        kind, coords = classify_triangle("3", "4", "5")
        self.assertEqual(kind, "разносторонний")

    def test_not_a_triangle_violation(self):
        kind, coords = classify_triangle("1", "2", "10")
        self.assertEqual(kind, "не треугольник")
        self.assertEqual(coords, COORDS_ERROR)

    def test_invalid_input_letters(self):
        kind, coords = classify_triangle("a", "b", "c")
        self.assertEqual(kind, "")
        self.assertEqual(coords, COORDS_INVALID)

    def test_mixed_valid_invalid(self):
        kind, coords = classify_triangle("5", "abc", "5")
        self.assertEqual(kind, "")
        self.assertEqual(coords, COORDS_INVALID)

    def test_floating_point_precision(self):
        kind, coords = classify_triangle("3.0000000001", "3.0", "3.0")
        self.assertEqual(kind, "равносторонний")


class TestComputeVertices(unittest.TestCase):
    """Тесты для расчета координат"""

    def test_coords_count(self):
        coords = compute_vertices(3, 4, 5)
        self.assertEqual(len(coords), 3)

    def test_coords_are_integers(self):
        coords = compute_vertices(3, 4, 5)
        for x, y in coords:
            self.assertIsInstance(x, int)
            self.assertIsInstance(y, int)

    def test_degenerate_triangle_coords(self):
        coords = compute_vertices(0, 0, 0)
        self.assertEqual(coords, [(0, 0), (0, 0), (0, 0)])


if __name__ == '__main__':
    unittest.main(verbosity=2)