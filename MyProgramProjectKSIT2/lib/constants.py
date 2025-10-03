"""
Константы и настройки приложения для менеджера задач.

Этот модуль содержит все константы, настройки и конфигурацию приложения.
"""

import json
from typing import Dict, Any

# Константы приложения
APP_NAME = "Менеджер задач"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Мельников Андрей Анатольевич"
DEFAULT_FILENAME = "tasks.json"
WINDOW_TITLE = "Менеджер задач"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 900

# Цвета интерфейса
COLORS = {
    'primary_bg': 'darkblue',
    'primary_fg': 'white',
    'error_bg': '#ffebee',
    'success_bg': '#e8f5e8',
    'warning_bg': '#fff3e0'
}

# Настройки даты
DATE_PATTERN = 'dd.mm.yyyy'
DATE_LOCALE = 'ru_RU'

# Настройки валидации
MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 1000
MIN_TITLE_LENGTH = 1
MIN_DESCRIPTION_LENGTH = 1

# Сообщения об ошибках и успехе
MESSAGES = {
    'task_added': 'Задача успешно добавлена!',
    'task_deleted': 'Задача успешно удалена!',
    'tasks_loaded': 'Загружено {count} задач(и) из файла {filename}',
    'error_title_empty': 'Пожалуйста, введите название задачи.',
    'error_description_empty': 'Пожалуйста, введите описание задачи.',
    'error_delete_confirm': 'Вы уверены, что хотите удалить выбранную задачу?',
    'error_no_selection': 'Пожалуйста, выберите задачу для удаления.',
    'error_save_failed': 'Не удалось сохранить задачи: {error}',
    'error_load_failed': 'Не удалось загрузить задачи: {error}',
    'error_add_failed': 'Не удалось добавить задачу: {error}',
    'error_delete_failed': 'Не удалось удалить задачу: {error}',
    'error_invalid_index': 'Неверный индекс задачи',
    'error_file_not_found': 'Файл задач не найден, будет создан новый'
}

# Настройки JSON
JSON_SETTINGS = {
    'indent': 4,
    'ensure_ascii': False,
    'encoding': 'utf-8'
}

# Настройки окна
WINDOW_SETTINGS = {
    'title': WINDOW_TITLE,
    'width': WINDOW_WIDTH,
    'height': WINDOW_HEIGHT,
    'resizable': (True, True)
}

# Настройки колонок таблицы задач
TASK_COLUMNS = {
    'title': {'width': 300, 'minwidth': 200, 'text': 'Название'},
    'description': {'width': 500, 'minwidth': 300, 'text': 'Описание'},
    'due_date': {'width': 150, 'minwidth': 120, 'text': 'Срок выполнения'}
}

# Настройки полей ввода
INPUT_FIELDS = {
    'title': {'width': 70, 'label': 'Название:'},
    'description': {'width': 70, 'height': 6, 'label': 'Описание:'},
    'date': {'width': 18, 'label': 'Срок выполнения:'}
}

def format_message(message_key: str, **kwargs) -> str:
    """
    Форматирует сообщение с параметрами.

    Args:
        message_key: Ключ сообщения из словаря MESSAGES
        **kwargs: Параметры для форматирования

    Returns:
        str: Отформатированное сообщение
    """
    message = MESSAGES.get(message_key, message_key)
    try:
        return message.format(**kwargs)
    except KeyError:
        return message

def get_json_dump_kwargs() -> Dict[str, Any]:
    """
    Возвращает параметры для json.dump().

    Returns:
        Dict[str, Any]: Параметры для json.dump()
    """
    return {
        'indent': JSON_SETTINGS['indent'],
        'ensure_ascii': JSON_SETTINGS['ensure_ascii'],
        'encoding': JSON_SETTINGS['encoding']
    }

def get_window_geometry() -> str:
    """
    Возвращает геометрию окна.

    Returns:
        str: Геометрия окна в формате "ширинаxвысота"
    """
    return f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
