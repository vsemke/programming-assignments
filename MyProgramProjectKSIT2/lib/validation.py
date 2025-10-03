"""
Валидация данных для менеджера задач.

Этот модуль содержит функции для проверки корректности данных задач.
"""

import re
from datetime import datetime, date
from typing import Optional, Tuple, Dict, Any
from .constants import (
    MAX_TITLE_LENGTH, MAX_DESCRIPTION_LENGTH,
    MIN_TITLE_LENGTH, MIN_DESCRIPTION_LENGTH,
    MESSAGES, format_message
)


class ValidationError(Exception):
    """Исключение для ошибок валидации."""

    def __init__(self, message: str, field: str = ""):
        self.field = field
        self.message = message
        super().__init__(message)


def validate_title(title: str) -> str:
    """
    Валидирует название задачи.

    Args:
        title: Название для проверки

    Returns:
        str: Валидное название

    Raises:
        ValidationError: Если название некорректно
    """
    if not title:
        raise ValidationError(
            format_message('error_title_empty'),
            field='title'
        )

    title = title.strip()

    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError(
            f"Название должно содержать минимум {MIN_TITLE_LENGTH} символ",
            field='title'
        )

    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError(
            f"Название не должно превышать {MAX_TITLE_LENGTH} символов",
            field='title'
        )

    return title


def validate_description(description: str) -> str:
    """
    Валидирует описание задачи.

    Args:
        description: Описание для проверки

    Returns:
        str: Валидное описание

    Raises:
        ValidationError: Если описание некорректно
    """
    if not description:
        raise ValidationError(
            format_message('error_description_empty'),
            field='description'
        )

    description = description.strip()

    if len(description) < MIN_DESCRIPTION_LENGTH:
        raise ValidationError(
            f"Описание должно содержать минимум {MIN_DESCRIPTION_LENGTH} символ",
            field='description'
        )

    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise ValidationError(
            f"Описание не должно превышать {MAX_DESCRIPTION_LENGTH} символов",
            field='description'
        )

    return description


def validate_date(date_str: str) -> str:
    """
    Валидирует дату в формате DD.MM.YYYY.

    Args:
        date_str: Дата для проверки

    Returns:
        str: Валидная дата

    Raises:
        ValidationError: Если дата некорректна
    """
    if not date_str:
        raise ValidationError("Дата не может быть пустой", field='date')

    # Проверка формата DD.MM.YYYY
    date_pattern = r'^\d{2}\.\d{2}\.\d{4}$'
    if not re.match(date_pattern, date_str):
        raise ValidationError(
            "Дата должна быть в формате DD.MM.YYYY",
            field='date'
        )

    try:
        # Проверка корректности даты
        day, month, year = map(int, date_str.split('.'))
        datetime(year, month, day)

        # Проверка диапазона года
        current_year = datetime.now().year
        if year < current_year - 10 or year > current_year + 50:
            raise ValidationError(
                f"Год должен быть в диапазоне {current_year - 10}-{current_year + 50}",
                field='date'
            )

    except ValueError as e:
        raise ValidationError(f"Некорректная дата: {str(e)}", field='date')

    return date_str


def validate_task_data(title: str, description: str, due_date: str) -> Dict[str, str]:
    """
    Валидирует все данные задачи.

    Args:
        title: Название задачи
        description: Описание задачи
        due_date: Срок выполнения

    Returns:
        Dict[str, str]: Валидированные данные

    Raises:
        ValidationError: Если какие-либо данные некорректны
    """
    try:
        validated_title = validate_title(title)
        validated_description = validate_description(description)
        validated_date = validate_date(due_date)

        return {
            'title': validated_title,
            'description': validated_description,
            'due_date': validated_date
        }

    except ValidationError as e:
        # Повторно вызываем исключение для сохранения контекста
        raise ValidationError(e.message, e.field)


def is_valid_email(email: str) -> bool:
    """
    Проверяет корректность email адреса.

    Args:
        email: Email для проверки

    Returns:
        bool: True если email корректен
    """
    if not email:
        return False

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email.strip()))


def sanitize_filename(filename: str) -> str:
    """
    Очищает имя файла от недопустимых символов.

    Args:
        filename: Исходное имя файла

    Returns:
        str: Очищенное имя файла
    """
    # Заменяем недопустимые символы на подчеркивания
    invalid_chars = '<>:"/\\|?*'
    sanitized = filename

    for char in invalid_chars:
        sanitized = sanitized.replace(char, '_')

    # Убираем множественные подчеркивания
    while '__' in sanitized:
        sanitized = sanitized.replace('__', '_')

    # Убираем ведущие и завершающие подчеркивания
    return sanitized.strip('_')


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Обрезает текст до указанной длины с добавлением суффикса.

    Args:
        text: Исходный текст
        max_length: Максимальная длина
        suffix: Суффикс для добавления

    Returns:
        str: Обрезанный текст
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def is_date_in_past(date_str: str) -> bool:
    """
    Проверяет, находится ли дата в прошлом.

    Args:
        date_str: Дата в формате DD.MM.YYYY

    Returns:
        bool: True если дата в прошлом
    """
    try:
        task_date = datetime.strptime(date_str, "%d.%m.%Y").date()
        return task_date < date.today()
    except ValueError:
        return False


def is_date_today_or_future(date_str: str) -> bool:
    """
    Проверяет, находится ли дата сегодня или в будущем.

    Args:
        date_str: Дата в формате DD.MM.YYYY

    Returns:
        bool: True если дата сегодня или в будущем
    """
    try:
        task_date = datetime.strptime(date_str, "%d.%m.%Y").date()
        return task_date >= date.today()
    except ValueError:
        return False


def validate_task_index(index: int, max_index: int) -> bool:
    """
    Проверяет корректность индекса задачи.

    Args:
        index: Индекс для проверки
        max_index: Максимальный допустимый индекс

    Returns:
        bool: True если индекс корректен
    """
    return 0 <= index <= max_index
