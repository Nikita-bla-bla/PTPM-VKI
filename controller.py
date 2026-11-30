from calculator import TriangleClassifier
from database import TriangleDatabase
from user_interface import IUserInput
from external_service import IExternalService


class Controller:
    def __init__(self,
                 classifier: TriangleClassifier,
                 db: TriangleDatabase,
                 ui: IUserInput,
                 service: IExternalService):

        self.classifier = classifier
        self.db = db
        self.ui = ui
        self.service = service

    def run(self) -> str:

        #запрашивает входные данные у пользователя
        a, b, c = self.ui.get_sides()

        # проверяет наличие записи в БД
        record = self.db.get(a, b, c)

        if record is not None:
            # запись есть — берёт результат из БД
            triangle_type, error_message = record
        else:
            #записи нет — вычисляет и сохраняет
            triangle_type, error_message = self.classifier.classify(a, b, c)
            self.db.add(a, b, c, triangle_type, error_message)

        if error_message:
            result = f"Ошибка: {error_message}"
        else:
            result = f"Треугольник ({a}, {b}, {c}): {triangle_type}"

        self.service.send(result)
        return result