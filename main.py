from calculator import TriangleClassifier
from database import TriangleDatabase
from user_interface import ConsoleUserInput
from external_service import EmailService
from controller import Controller


def main() -> None:
    print("=== Программа «Классификация треугольников» ===")

    #зависимости
    classifier = TriangleClassifier()
    db = TriangleDatabase(db_path="triangles.db")
    ui = ConsoleUserInput()
    service = EmailService()

    # Создаёт и запускаем контроллер
    controller = Controller(classifier, db, ui, service)
    result = controller.run()

    print(f"\n✅ Результат: {result}")

    db.close()

if __name__ == "__main__":
    main()