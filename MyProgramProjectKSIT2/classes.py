"""
Классы для работы с задачами.

Этот модуль содержит классы Task и TaskManager, которые теперь используют
компоненты из библиотеки lib для улучшенной функциональности.
"""

from lib.models import Task, TaskManager
from lib.validation import validate_task_data, ValidationError
from lib.constants import DEFAULT_FILENAME

# Экспортируем классы для обратной совместимости
__all__ = ['Task', 'TaskManager']
