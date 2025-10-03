"""
Библиотека компонентов для менеджера задач.

Этот пакет содержит модули для работы с задачами, валидацией,
графическим интерфейсом и файловыми операциями.
"""

from .constants import *
from .models import Task, TaskManager
from .validation import validate_task_data, ValidationError
from .file_operations import safe_json_load, safe_json_dump

try:  # GUI компоненты могут требовать дополнительных зависимостей (tkcalendar)
    from .gui_components import create_main_window, create_main_frame
    from .gui_handlers import handle_add_task, handle_delete_task
    __gui_available__ = True
except ModuleNotFoundError:  # pragma: no cover - неисправимые внешние зависимости
    create_main_window = None
    create_main_frame = None
    handle_add_task = None
    handle_delete_task = None
    __gui_available__ = False

__version__ = "1.0.0"
__author__ = "Мельников Андрей Анатольевич"
__all__ = [
    # Константы
    'APP_NAME', 'APP_VERSION', 'DEFAULT_FILENAME',
    'MESSAGES', 'COLORS', 'WINDOW_SETTINGS',

    # Модели
    'Task', 'TaskManager',

    # Валидация
    'validate_task_data', 'ValidationError',

    # Файловые операции
    'safe_json_load', 'safe_json_dump',

    # Компоненты GUI
    'create_main_window', 'create_main_frame',

    # Обработчики
    'handle_add_task', 'handle_delete_task',
]

__all__ += ['__gui_available__']
