
import sqlite3
from typing import Optional


class TriangleDatabase:
    """Класс для работы с БД треугольников."""

    def __init__(self, db_path: str = "triangles.db"):
        """
        Инициализирует соединение с БД и создаёт таблицу, если её нет.

        :param db_path: путь к файлу базы данных
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def _create_table(self) -> None:
        """Создаёт таблицу triangles, если она не существует."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS triangles (
                side1 REAL NOT NULL,
                side2 REAL NOT NULL,
                side3 REAL NOT NULL,
                triangle_type TEXT,
                error_message TEXT,
                PRIMARY KEY (side1, side2, side3)
            )
        """)
        self.conn.commit()

    def add(self, a: float, b: float, c: float,
            triangle_type: str, error_message: str) -> None:

        self.conn.execute(
            """INSERT OR REPLACE INTO triangles
               (side1, side2, side3, triangle_type, error_message)
               VALUES (?, ?, ?, ?, ?)""",
            (a, b, c, triangle_type, error_message)
        )
        self.conn.commit()

    def get(self, a: float, b: float, c: float) -> Optional[tuple[str, str]]:

        cursor = self.conn.execute(
            """SELECT triangle_type, error_message
               FROM triangles
               WHERE side1 = ? AND side2 = ? AND side3 = ?""",
            (a, b, c)
        )
        return cursor.fetchone()

    def delete(self, a: float, b: float, c: float) -> None:

        self.conn.execute(
            """DELETE FROM triangles
               WHERE side1 = ? AND side2 = ? AND side3 = ?""",
            (a, b, c)
        )
        self.conn.commit()

    def close(self) -> None:

        self.conn.close()