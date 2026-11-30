
from abc import ABC, abstractmethod


class IExternalService(ABC):
    @abstractmethod
    def send(self, data: str) -> bool:
        ...

class EmailService(IExternalService):

    def send(self, data: str) -> bool:

        print(f"[EmailService] 📧 Отправка данных на сервер: {data}")
        return True