from abc import ABC, abstractmethod


class IUserInput(ABC): #получает данные от пользователя

    @abstractmethod
    def get_sides(self) -> tuple[float, float, float]: # запрашивает данные пользователя
        ...

class ConsoleUserInput(IUserInput):
    def get_sides(self) -> tuple[float, float, float]:

        print("\n=== Введите данные о треугольнике ===")
        a = float(input("Введите длину стороны a: "))
        b = float(input("Введите длину стороны b: "))
        c = float(input("Введите длину стороны c: "))
        return a, b, c