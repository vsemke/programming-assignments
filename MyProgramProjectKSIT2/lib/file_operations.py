"""
Операции с файлами для менеджера задач.

Этот модуль содержит функции для работы с файлами и сериализации данных.
"""

import json
import os
from typing import Dict, Any, List
from .constants import get_json_dump_kwargs, format_message


def ensure_directory_exists(file_path: str) -> None:
    """
    Обеспечивает существование директории для файла.

    Args:
        file_path: Путь к файлу
    """
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)


def safe_json_load(file_path: str, default_value: Any = None) -> Any:
    """
    Безопасно загружает данные из JSON-файла.

    Args:
        file_path: Путь к JSON-файлу
        default_value: Значение по умолчанию при ошибке

    Returns:
        Any: Загруженные данные или значение по умолчанию
    """
    try:
        if not os.path.exists(file_path):
            return default_value

        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Ошибка чтения файла {file_path}: {e}")
        return default_value


def safe_json_dump(data: Any, file_path: str) -> bool:
    """
    Безопасно сохраняет данные в JSON-файл.

    Args:
        data: Данные для сохранения
        file_path: Путь к файлу для сохранения

    Returns:
        bool: True если сохранение успешно, False иначе
    """
    try:
        ensure_directory_exists(file_path)

        with open(file_path, 'w', encoding='utf-8') as file:
            dump_kwargs = get_json_dump_kwargs().copy()
            dump_kwargs.pop('encoding', None)  # open() already handles encoding
            json.dump(data, file, **dump_kwargs)
        return True
    except IOError as e:
        print(f"Ошибка записи файла {file_path}: {e}")
        return False


def backup_file(file_path: str, backup_suffix: str = ".bak") -> bool:
    """
    Создает резервную копию файла.

    Args:
        file_path: Путь к файлу для резервного копирования
        backup_suffix: Суффикс для резервного файла

    Returns:
        bool: True если резервная копия создана, False иначе
    """
    if not os.path.exists(file_path):
        return False

    try:
        backup_path = file_path + backup_suffix
        with open(file_path, 'rb') as original:
            with open(backup_path, 'wb') as backup:
                backup.write(original.read())
        return True
    except IOError as e:
        print(f"Ошибка создания резервной копии {file_path}: {e}")
        return False


def get_file_size(file_path: str) -> int:
    """
    Получает размер файла в байтах.

    Args:
        file_path: Путь к файлу

    Returns:
        int: Размер файла в байтах, 0 если файл не существует
    """
    try:
        return os.path.getsize(file_path)
    except OSError:
        return 0


def is_file_empty(file_path: str) -> bool:
    """
    Проверяет, пуст ли файл.

    Args:
        file_path: Путь к файлу

    Returns:
        bool: True если файл пуст или не существует
    """
    return get_file_size(file_path) == 0


def validate_json_file(file_path: str) -> bool:
    """
    Проверяет корректность JSON-файла.

    Args:
        file_path: Путь к JSON-файлу

    Returns:
        bool: True если файл корректен или не существует
    """
    if not os.path.exists(file_path):
        return True

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            json.load(file)
        return True
    except (json.JSONDecodeError, IOError):
        return False


def format_file_size(size_bytes: int) -> str:
    """
    Форматирует размер файла в читаемый вид.

    Args:
        size_bytes: Размер в байтах

    Returns:
        str: Отформатированный размер файла
    """
    if size_bytes == 0:
        return "0 Б"

    size_names = ["Б", "КБ", "МБ", "ГБ"]
    i = 0
    size_value = float(size_bytes)
    while size_value >= 1024 and i < len(size_names) - 1:
        size_value /= 1024.0
        i += 1

    if size_value.is_integer():
        if i == 0:
            size_str = f"{int(size_value)}"
        else:
            size_str = f"{int(size_value)}.0"
    else:
        size_str = f"{size_value:.1f}"

    return f"{size_str} {size_names[i]}"
