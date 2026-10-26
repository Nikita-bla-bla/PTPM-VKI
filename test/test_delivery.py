import unittest
import sys
import os

# Добавляем папку src в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from delivery_service import calculate_delivery_cost


class TestDeliveryValidation(unittest.TestCase):
    """Тесты валидации параметров"""

    def test_weight_too_low_returns_error(self):
        """Вес меньше 0.1 кг должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(0.05, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_weight_too_high_returns_error(self):
        """Вес больше 50 кг должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(55.0, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_distance_too_low_returns_error(self):
        """Расстояние меньше 1 км должно возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 0, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_distance_too_high_returns_error(self):
        """Расстояние больше 5000 км должно возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 6000, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_package_type_returns_error(self):
        """Неверный тип посылки должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 100, "неизвестный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")


class TestDeliveryWeightCoefficients(unittest.TestCase):
    """Тесты весовых коэффициентов"""

    def test_weight_exactly_5kg_should_apply_coefficient(self):
        """
        Вес ровно 5.0 кг ДОЛЖЕН получить коэффициент 1.2
        Это тест на БАГ: в коде weight > 5.0, а не >= 5.0
        """
        cost_5kg, _ = calculate_delivery_cost(5.0, 100, "обычный")
        cost_4kg, _ = calculate_delivery_cost(4.0, 100, "обычный")

        # Базовая стоимость: 200 + 100*5 = 700
        # Для 4кг: 700 (без коэффициента)
        # Для 5кг: 700 * 1.2 = 840 (если баг исправлен)
        # Для 5кг: 700 (если баг есть)

        self.assertNotEqual(cost_5kg, cost_4kg,
                            "Вес 5кг должен стоить дороже 4кг из-за коэффициента 1.2")

    def test_weight_10kg_applies_coefficient(self):
        """Вес 10 кг должен получить коэффициент 1.2"""
        cost, _ = calculate_delivery_cost(10.0, 100, "обычный")
        # Базовая: 200 + 500 = 700
        # С коэффициентом: 700 * 1.2 = 840
        self.assertEqual(cost, 840)

    def test_weight_20kg_applies_high_coefficient(self):
        """Вес 20 кг должен получить коэффициент 1.5"""
        cost, _ = calculate_delivery_cost(20.0, 100, "обычный")
        # Базовая: 200 + 500 = 700
        # С коэффициентом: 700 * 1.5 = 1050
        self.assertEqual(cost, 1050)


class TestDeliveryPackageTypes(unittest.TestCase):
    """Тесты типов посылок"""

    def test_fragile_package_extra_cost(self):
        """Хрупкая посылка должна стоить дороже на 300"""
        cost_normal, _ = calculate_delivery_cost(5.0, 100, "обычный")
        cost_fragile, _ = calculate_delivery_cost(5.0, 100, "хрупкий")

        self.assertEqual(cost_fragile - cost_normal, 300)

    def test_dangerous_package_extra_cost(self):
        """Опасная посылка должна стоить дороже на 1000"""
        cost_normal, _ = calculate_delivery_cost(5.0, 100, "обычный")
        cost_dangerous, _ = calculate_delivery_cost(5.0, 100, "опасный")

        self.assertEqual(cost_dangerous - cost_normal, 1000)


class TestDeliveryExpress(unittest.TestCase):
    """Тесты экспресс доставки"""

    def test_express_should_be_more_expensive(self):
        """
        Express доставка ДОЛЖНА быть дороже
        Это тест на БАГ: в коде total_cost *= 0.5 (дешевле!)
        """
        cost_normal, _ = calculate_delivery_cost(5.0, 100, "обычный", is_express=False)
        cost_express, _ = calculate_delivery_cost(5.0, 100, "обычный", is_express=True)

        self.assertGreater(cost_express, cost_normal,
                           "Express доставка должна стоить дороже обычной!")

    def test_express_delivery_time_faster(self):
        """Express доставка должна быть быстрее"""
        _, date_normal = calculate_delivery_cost(5.0, 1000, "обычный", is_express=False)
        _, date_express = calculate_delivery_cost(5.0, 1000, "обычный", is_express=True)

        # Express должен быть быстрее
        self.assertLess(date_express, date_normal)

    def test_express_short_distance_minimum_one_day(self):
        """
        Express на короткое расстояние должен быть минимум 1 день
        Это тест на БАГ: days_needed // 2 может дать 0
        """
        _, date = calculate_delivery_cost(5.0, 100, "обычный", is_express=True)

        # Дата должна быть больше или равна 2026-09-04 (хотя бы 1 день)
        self.assertGreaterEqual(date, "2026-09-04",
                                "Доставка не может быть за 0 дней!")


class TestDeliveryBasicCalculation(unittest.TestCase):
    """Тесты базового расчета"""

    def test_basic_delivery_cost(self):
        """Базовый расчет: 200 + distance*5"""
        cost, _ = calculate_delivery_cost(3.0, 100, "обычный")
        # 200 + 100*5 = 700
        self.assertEqual(cost, 700)

    def test_delivery_date_format(self):
        """Дата должна быть в формате YYYY-MM-DD"""
        _, date = calculate_delivery_cost(5.0, 100, "обычный")

        import re
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        self.assertRegex(date, pattern)

    def test_long_distance_delivery(self):
        """Дальнее расстояние: 2500 км"""
        cost, date = calculate_delivery_cost(10.0, 2500, "обычный")

        # Базовая: 200 + 2500*5 = 12700
        # С коэффициентом 1.2: 12700 * 1.2 = 15240
        self.assertEqual(cost, 15240)


if __name__ == '__main__':
    unittest.main()