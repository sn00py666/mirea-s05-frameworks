"""Проверка значений и безопасный консольный ввод."""

from datetime import date

CATEGORIES = ("hardware", "software", "network")
STATUSES = ("new", "in_progress", "resolved", "cancelled")
PRIORITIES = {"high": 0, "medium": 1, "low": 2}


def require_int(value: int, label: str, minimum: int = 1) -> int:
    """Проверить целое число, исключив bool и значения меньше minimum."""
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label}: нужно целое число не меньше {minimum}")
    return value


def input_int(prompt: str, minimum: int = 1) -> int:
    """Повторять ввод целого числа до корректного значения."""
    while True:
        try:
            return require_int(int(input(prompt)), "Число", minimum)
        except ValueError as error:
            print(f"Ошибка ввода: {error}")


def input_choice(prompt: str, choices: tuple[str, ...]) -> str:
    """Повторять ввод до выбора допустимого варианта."""
    while True:
        value = input(prompt).strip().lower()
        if value in choices:
            return value
        print("Допустимые значения: " + ", ".join(choices))


def input_date(prompt: str) -> date:
    """Прочитать календарную дату ISO с обработкой неверного формата."""
    while True:
        raw = input(prompt).strip()
        try:
            result = date.fromisoformat(raw)
            if result.isoformat() != raw:
                raise ValueError
            return result
        except ValueError:
            print("Введите существующую дату в формате ГГГГ-ММ-ДД")
