import os
import unittest
from unittest.mock import MagicMock, patch

from controller import Controller
from calculator import TriangleClassifier
from database import TriangleDatabase
from user_interface import IUserInput
from external_service import IExternalService

# Путь к тестовой БД (удаляется после тестов)
TEST_DB_PATH = "test_triangles.db"


class TestControllerUnit(unittest.TestCase):
    def setUp(self) -> None:
        """Создаёт свежие зависимости перед каждым тестом."""
        self.classifier = TriangleClassifier()
        self.db = TriangleDatabase(TEST_DB_PATH)
        # Заглушки для UI и сервиса
        self.ui_mock = MagicMock(spec=IUserInput)
        self.service_mock = MagicMock(spec=IExternalService)
        self.controller = Controller(
            self.classifier, self.db, self.ui_mock, self.service_mock
        )

    def tearDown(self) -> None:
        """Очищает ресурсы после каждого теста."""
        self.db.close()
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    # ─────────────────────────────────────────────
    # Тест 1 (юнит): контроллер берёт результат из БД, если запись есть
    # ─────────────────────────────────────────────
    def test_run_returns_cached_result_from_db(self):
        """
        Если запись уже есть в БД, контроллер должен взять результат
        оттуда, а не вычислять заново.
        """
        # Arrange: подготавливаем данные
        self.ui_mock.get_sides.return_value = (3.0, 4.0, 5.0)
        # Добавляем запись в БД напрямую
        self.db.add(3.0, 4.0, 5.0, "Разносторонний", "")

        # Act: запускаем контроллер
        result = self.controller.run()

        # Assert: проверяем результат
        self.assertIn("Разносторонний", result)
        # Сервис должен быть вызван ровно 1 раз
        self.service_mock.send.assert_called_once()
        # Сервис должен получить строку с результатом
        called_arg = self.service_mock.send.call_args[0][0]
        self.assertIn("Разносторонний", called_arg)

    # ─────────────────────────────────────────────
    # Тест 2 (юнит): контроллер вычисляет и сохраняет, если записи нет
    # ─────────────────────────────────────────────
    def test_run_calculates_and_saves_when_no_db_record(self):
        """
        Если записи в БД нет, контроллер должен вычислить результат
        и сохранить его в БД.
        """
        # Arrange
        self.ui_mock.get_sides.return_value = (5.0, 5.0, 5.0)
        # БД пуста — записи (5,5,5) нет

        # Act
        result = self.controller.run()

        # Assert
        self.assertIn("Равносторонний", result)
        # Проверяем, что запись появилась в БД
        record = self.db.get(5.0, 5.0, 5.0)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "Равносторонний")
        self.assertEqual(record[1], "")
        # Сервис должен быть вызван
        self.service_mock.send.assert_called_once()


class TestControllerIntegration(unittest.TestCase):
    def setUp(self) -> None:
        """Создаёт зависимости для интеграционных тестов."""
        self.classifier = TriangleClassifier()
        self.db = TriangleDatabase(TEST_DB_PATH)
        self.ui_mock = MagicMock(spec=IUserInput)
        self.service_mock = MagicMock(spec=IExternalService)
        self.controller = Controller(
            self.classifier, self.db, self.ui_mock, self.service_mock
        )

    def tearDown(self) -> None:
        """Очищает ресурсы после каждого теста."""
        self.db.close()
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    # ─────────────────────────────────────────────
    # Интеграционный тест 3: полный сценарий с валидными сторонами
    # ─────────────────────────────────────────────
    def test_integration_valid_triangle_full_flow(self):
        """
        Интеграционный тест: полный сценарий с валидными сторонами.
        Проверяет: вычисление → сохранение в БД → отправка сервису.
        """
        # Arrange
        self.ui_mock.get_sides.return_value = (3.0, 3.0, 3.0)

        # Act
        result = self.controller.run()

        # Assert
        self.assertIn("Равносторонний", result)
        # Проверяем, что запись реально появилась в БД
        record = self.db.get(3.0, 3.0, 3.0)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "Равносторонний")
        self.assertEqual(record[1], "")
        # Проверяем, что сервис получил корректные данные
        self.service_mock.send.assert_called_once_with(result)
        self.assertTrue(self.service_mock.send.return_value)

    # ─────────────────────────────────────────────
    # Интеграционный тест 4: невалидные стороны (ошибка классификации)
    # ─────────────────────────────────────────────
    def test_integration_invalid_triangle_error_flow(self):
        # Arrange: стороны, не образующие треугольник
        self.ui_mock.get_sides.return_value = (1.0, 2.0, 10.0)

        # Act
        result = self.controller.run()

        # Assert
        self.assertIn("Ошибка", result)
        self.assertIn("не существует", result)
        # Проверяем запись в БД
        record = self.db.get(1.0, 2.0, 10.0)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "")  # тип пустой
        self.assertIn("не существует", record[1])
        # Сервис всё равно должен получить результат (с ошибкой)
        self.service_mock.send.assert_called_once()

    # ─────────────────────────────────────────────
    # Интеграционный тест 5: повторный вызов берёт результат из БД (кэш)
    # ─────────────────────────────────────────────
    def test_integration_second_call_uses_db_cache(self):
        self.ui_mock.get_sides.return_value = (4.0, 4.0, 6.0)

        # Act: вызываем дважды
        result1 = self.controller.run()
        result2 = self.controller.run()

        # Assert
        self.assertEqual(result1, result2)
        self.assertIn("Равнобедренный", result1)
        # Сервис вызван дважды (контроллер отправляет результат каждый раз)
        self.assertEqual(self.service_mock.send.call_count, 2)
        # В БД должна быть ровно одна запись
        record = self.db.get(4.0, 4.0, 6.0)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "Равнобедренный")


# Дополнительный юнит-тест для полного покрытия (тест 6, опционально)
class TestDatabaseUnit(unittest.TestCase):

    def setUp(self) -> None:
        self.db = TriangleDatabase(TEST_DB_PATH)

    def tearDown(self) -> None:
        self.db.close()
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    def test_add_and_get_record(self):
        """Проверяет добавление и получение записи."""
        self.db.add(2.0, 2.0, 2.0, "Равносторонний", "")
        record = self.db.get(2.0, 2.0, 2.0)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "Равносторонний")

    def test_delete_record(self):
        """Проверяет удаление записи."""
        self.db.add(7.0, 7.0, 7.0, "Равносторонний", "")
        self.db.delete(7.0, 7.0, 7.0)
        record = self.db.get(7.0, 7.0, 7.0)
        self.assertIsNone(record)

    def test_get_nonexistent_record(self):
        """Проверяет получение несуществующей записи."""
        record = self.db.get(99.0, 99.0, 99.0)
        self.assertIsNone(record)


if __name__ == "__main__":
    unittest.main(verbosity=2)