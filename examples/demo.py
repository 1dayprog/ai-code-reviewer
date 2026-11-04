"""Демо-код с намеренными ошибками для ручного запуска ревьюера."""


def average(numbers):
    # Ошибка логики: деление на ноль, если список пустой
    return sum(numbers) / len(numbers)


def calculate():
    # Уязвимость: eval пользовательского ввода
    expression = input("Введите выражение: ")
    return eval(expression)


def last_item(items):
    # Ошибка логики: выход за границу списка
    return items[len(items)]
