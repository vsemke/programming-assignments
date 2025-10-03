"""
Модели данных для менеджера задач.

Этот модуль содержит классы Task и TaskManager для работы с задачами.
"""

import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from .constants import DEFAULT_FILENAME, MESSAGES, format_message


class Task:
    """
    Представляет отдельную задачу с названием, описанием и датой выполнения.

    Атрибуты:
        title (str): Название задачи
        description (str): Подробное описание задачи
        due_date (str): Срок выполнения задачи
    """

    def __init__(self, title: str, description: str, due_date: str) -> None:
        """
        Инициализирует новый экземпляр Task.

        Args:
            title: Название задачи
            description: Подробное описание задачи
            due_date: Срок выполнения задачи
        """
        self.title = title
        self.description = description
        self.due_date = due_date

    def __str__(self) -> str:
        """Возвращает строковое представление задачи."""
        return f"Задача: {self.title} (Срок: {self.due_date})"

    def __repr__(self) -> str:
        """Возвращает подробное строковое представление задачи."""
        return (f"Task(title='{self.title}', description='{self.description}', "
                f"due_date='{self.due_date}')")

    def to_dict(self) -> Dict[str, str]:
        """
        Преобразует задачу в словарь для сериализации.

        Returns:
            Dict[str, str]: Словарь с данными задачи
        """
        return {
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date
        }

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Task':
        """
        Создает задачу из словаря.

        Args:
            data: Словарь с данными задачи

        Returns:
            Task: Экземпляр задачи
        """
        return cls(data["title"], data["description"], data["due_date"])


class TaskManager:
    """
    Управляет коллекцией задач и обеспечивает сохранение в JSON-файлы.

    Атрибуты:
        filename (str): JSON-файл для хранения задач
        tasks (List[Task]): Список управляемых задач
    """

    def __init__(self, filename: str = DEFAULT_FILENAME) -> None:
        """
        Инициализирует TaskManager с указанным файлом.

        Args:
            filename: JSON-файл для хранения задач (по умолчанию: "tasks.json")
        """
        self.filename = filename
        self.tasks: List[Task] = []
        self.load_from_file()

    def add_task(self, task: Task) -> None:
        """
        Добавляет новую задачу в менеджер и сохраняет в файл.

        Args:
            task: Экземпляр задачи для добавления
        """
        self.tasks.append(task)
        self.save_to_file()

    def delete_task(self, index: int) -> bool:
        """
        Удаляет задачу по индексу и сохраняет в файл.

        Args:
            index: Индекс задачи для удаления

        Returns:
            bool: True если задача удалена, False если индекс недействителен
        """
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save_to_file()
            return True
        return False

    def get_task(self, index: int) -> Optional[Task]:
        """
        Получает задачу по индексу.

        Args:
            index: Индекс задачи для получения

        Returns:
            Task: Экземпляр задачи если индекс действителен, None иначе
        """
        if 0 <= index < len(self.tasks):
            return self.tasks[index]
        return None

    def list_tasks(self) -> List[Task]:
        """
        Получает все задачи.

        Returns:
            List[Task]: Список всех экземпляров Task
        """
        return self.tasks.copy()

    def save_to_file(self) -> None:
        """Сохраняет все задачи в JSON-файл."""
        data = [task.to_dict() for task in self.tasks]

        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        except IOError as e:
            error_msg = format_message('error_save_failed', error=str(e))
            print(f"Ошибка сохранения задач в файл: {error_msg}")

    def load_from_file(self) -> None:
        """Загружает задачи из JSON-файла."""
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.tasks = [Task.from_dict(item) for item in data]

        except FileNotFoundError:
            print(format_message('error_file_not_found'))
            self.tasks = []
        except (json.JSONDecodeError, KeyError) as e:
            error_msg = format_message('error_load_failed', error=str(e))
            print(f"Ошибка загрузки задач из файла: {error_msg}")
            self.tasks = []

    def __len__(self) -> int:
        """Возвращает количество задач."""
        return len(self.tasks)

    def __str__(self) -> str:
        """Возвращает строковое представление менеджера задач."""
        return f"TaskManager с {len(self.tasks)} задачами"

    def clear_all_tasks(self) -> None:
        """Очищает все задачи и сохраняет изменения."""
        self.tasks.clear()
        self.save_to_file()

    def get_tasks_count(self) -> int:
        """Возвращает количество задач."""
        return len(self.tasks)

    def find_tasks_by_title(self, title: str) -> List[Task]:
        """
        Находит задачи по названию.

        Args:
            title: Название для поиска (регистронезависимый)

        Returns:
            List[Task]: Список найденных задач
        """
        return [task for task in self.tasks if title.lower() in task.title.lower()]

    def get_overdue_tasks(self) -> List[Task]:
        """
        Получает просроченные задачи.

        Returns:
            List[Task]: Список просроченных задач
        """
        today = datetime.now().date()
        return [
            task for task in self.tasks
            if datetime.strptime(task.due_date, "%d.%m.%Y").date() < today
        ]
