"""
Тесты для менеджера задач.

Этот модуль содержит тесты для проверки корректности работы всех компонентов.
"""

import unittest
import tempfile
import os
import json
import sys
from pathlib import Path
from datetime import datetime, date, timedelta

# Добавляем корневую директорию проекта в путь импорта, чтобы тесты находили пакет lib
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from lib.models import Task, TaskManager
from lib.validation import validate_task_data, ValidationError, validate_title, validate_description, validate_date
from lib.file_operations import safe_json_load, safe_json_dump, backup_file, format_file_size
from lib.constants import DEFAULT_FILENAME, MESSAGES, format_message


class TestTask(unittest.TestCase):
    """Тесты для класса Task."""

    def test_task_creation(self):
        """Тест создания задачи."""
        task = Task("Тестовая задача", "Описание задачи", "15.12.2024")

        self.assertEqual(task.title, "Тестовая задача")
        self.assertEqual(task.description, "Описание задачи")
        self.assertEqual(task.due_date, "15.12.2024")

    def test_task_str_representation(self):
        """Тест строкового представления задачи."""
        task = Task("Задача 1", "Описание", "01.01.2024")
        expected = "Задача: Задача 1 (Срок: 01.01.2024)"

        self.assertEqual(str(task), expected)

    def test_task_to_dict(self):
        """Тест преобразования задачи в словарь."""
        task = Task("Задача", "Описание", "01.01.2024")
        expected = {
            "title": "Задача",
            "description": "Описание",
            "due_date": "01.01.2024"
        }

        self.assertEqual(task.to_dict(), expected)

    def test_task_from_dict(self):
        """Тест создания задачи из словаря."""
        data = {
            "title": "Задача",
            "description": "Описание",
            "due_date": "01.01.2024"
        }
        task = Task.from_dict(data)

        self.assertEqual(task.title, "Задача")
        self.assertEqual(task.description, "Описание")
        self.assertEqual(task.due_date, "01.01.2024")


class TestTaskManager(unittest.TestCase):
    """Тесты для класса TaskManager."""

    def setUp(self):
        """Подготовка тестового окружения."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.manager = TaskManager(self.temp_file.name)

    def tearDown(self):
        """Очистка после тестов."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_add_task(self):
        """Тест добавления задачи."""
        task = Task("Тест", "Описание", "01.01.2024")
        self.manager.add_task(task)

        self.assertEqual(len(self.manager), 1)
        self.assertEqual(self.manager.get_task(0).title, "Тест")

    def test_delete_task(self):
        """Тест удаления задачи."""
        task = Task("Тест", "Описание", "01.01.2024")
        self.manager.add_task(task)

        result = self.manager.delete_task(0)
        self.assertTrue(result)
        self.assertEqual(len(self.manager), 0)

    def test_delete_invalid_index(self):
        """Тест удаления по неверному индексу."""
        result = self.manager.delete_task(999)
        self.assertFalse(result)

    def test_list_tasks(self):
        """Тест получения списка задач."""
        task1 = Task("Задача 1", "Описание 1", "01.01.2024")
        task2 = Task("Задача 2", "Описание 2", "02.01.2024")

        self.manager.add_task(task1)
        self.manager.add_task(task2)

        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].title, "Задача 1")
        self.assertEqual(tasks[1].title, "Задача 2")

    def test_find_tasks_by_title(self):
        """Тест поиска задач по названию."""
        task1 = Task("Важная задача", "Описание 1", "01.01.2024")
        task2 = Task("Простая задача", "Описание 2", "02.01.2024")

        self.manager.add_task(task1)
        self.manager.add_task(task2)

        found = self.manager.find_tasks_by_title("важная")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].title, "Важная задача")

    def test_get_overdue_tasks(self):
        """Тест получения просроченных задач."""
        overdue_date = (date.today() - timedelta(days=1)).strftime("%d.%m.%Y")
        future_date = (date.today() + timedelta(days=7)).strftime("%d.%m.%Y")

        task_overdue = Task("Просроченная", "Описание", overdue_date)
        task_future = Task("Будущая", "Описание", future_date)

        self.manager.add_task(task_overdue)
        self.manager.add_task(task_future)

        overdue_tasks = self.manager.get_overdue_tasks()
        self.assertEqual(len(overdue_tasks), 1)
        self.assertEqual(overdue_tasks[0].title, "Просроченная")

    def test_clear_all_tasks(self):
        """Тест полного очищения списка задач."""
        self.manager.add_task(Task("Задача 1", "Описание", "01.01.2024"))
        self.manager.add_task(Task("Задача 2", "Описание", "02.01.2024"))

        self.assertGreater(len(self.manager), 0)

        self.manager.clear_all_tasks()

        self.assertEqual(len(self.manager), 0)
        with open(self.temp_file.name, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data, [])


class TestValidation(unittest.TestCase):
    """Тесты для функций валидации."""

    def test_validate_title_valid(self):
        """Тест валидации корректного названия."""
        result = validate_title("Корректное название")
        self.assertEqual(result, "Корректное название")

    def test_validate_title_empty(self):
        """Тест валидации пустого названия."""
        with self.assertRaises(ValidationError) as context:
            validate_title("")

        self.assertIn("название", str(context.exception).lower())

    def test_validate_title_too_long(self):
        """Тест валидации слишком длинного названия."""
        long_title = "а" * 101  # Больше максимума

        with self.assertRaises(ValidationError) as context:
            validate_title(long_title)

        self.assertIn("превышать", str(context.exception).lower())

    def test_validate_description_valid(self):
        """Тест валидации корректного описания."""
        result = validate_description("Корректное описание задачи")
        self.assertEqual(result, "Корректное описание задачи")

    def test_validate_description_empty(self):
        """Тест валидации пустого описания."""
        with self.assertRaises(ValidationError) as context:
            validate_description("")

        self.assertIn("описание", str(context.exception).lower())

    def test_validate_date_valid(self):
        """Тест валидации корректной даты."""
        result = validate_date("15.12.2024")
        self.assertEqual(result, "15.12.2024")

    def test_validate_date_invalid_format(self):
        """Тест валидации даты в неверном формате."""
        with self.assertRaises(ValidationError) as context:
            validate_date("2024-12-15")

        self.assertIn("формат", str(context.exception).lower())

    def test_validate_date_invalid_date(self):
        """Тест валидации некорректной даты."""
        with self.assertRaises(ValidationError) as context:
            validate_date("32.13.2024")

        self.assertIn("некорректная дата", str(context.exception).lower())

    def test_validate_task_data_valid(self):
        """Тест валидации корректных данных задачи."""
        result = validate_task_data("Задача", "Описание", "15.12.2024")

        self.assertEqual(result['title'], "Задача")
        self.assertEqual(result['description'], "Описание")
        self.assertEqual(result['due_date'], "15.12.2024")

    def test_validate_task_data_invalid(self):
        """Тест валидации некорректных данных задачи."""
        with self.assertRaises(ValidationError):
            validate_task_data("", "Описание", "15.12.2024")


class TestFileOperations(unittest.TestCase):
    """Тесты для файловых операций."""

    def setUp(self):
        """Подготовка тестового окружения."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test.json")
        self.test_data = {"title": "Тест", "description": "Описание"}

    def tearDown(self):
        """Очистка после тестов."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_safe_json_load_existing_file(self):
        """Тест загрузки из существующего файла."""
        with open(self.test_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_data, f)

        result = safe_json_load(self.test_file)
        self.assertEqual(result, self.test_data)

    def test_safe_json_load_nonexistent_file(self):
        """Тест загрузки из несуществующего файла."""
        result = safe_json_load("nonexistent.json")
        self.assertIsNone(result)

    def test_safe_json_dump_success(self):
        """Тест успешного сохранения в файл."""
        result = safe_json_dump(self.test_data, self.test_file)
        self.assertTrue(result)

        # Проверяем содержимое файла
        with open(self.test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)

        self.assertEqual(loaded_data, self.test_data)

    def test_backup_file(self):
        """Тест создания резервной копии."""
        # Создаем оригинальный файл
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("оригинальный контент")

        # Создаем резервную копию
        result = backup_file(self.test_file)
        self.assertTrue(result)

        # Проверяем существование резервной копии
        backup_file_path = self.test_file + ".bak"
        self.assertTrue(os.path.exists(backup_file_path))

        # Проверяем содержимое резервной копии
        with open(backup_file_path, 'r', encoding='utf-8') as f:
            backup_content = f.read()

        self.assertEqual(backup_content, "оригинальный контент")

    def test_format_file_size(self):
        """Тест форматирования размера файла."""
        self.assertEqual(format_file_size(0), "0 Б")
        self.assertEqual(format_file_size(1023), "1023 Б")
        self.assertEqual(format_file_size(1024), "1.0 КБ")
        self.assertEqual(format_file_size(1536), "1.5 КБ")


class TestConstants(unittest.TestCase):
    """Тесты для констант и утилит."""

    def test_format_message(self):
        """Тест форматирования сообщений."""
        message = format_message('tasks_loaded', count=5, filename='test.json')
        expected = 'Загружено 5 задач(и) из файла test.json'

        self.assertEqual(message, expected)

    def test_format_message_no_params(self):
        """Тест форматирования сообщения без параметров."""
        message = format_message('task_added')
        expected = 'Задача успешно добавлена!'

        self.assertEqual(message, expected)


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты."""

    def setUp(self):
        """Подготовка интеграционных тестов."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.manager = TaskManager(self.temp_file.name)

    def tearDown(self):
        """Очистка после тестов."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_full_workflow(self):
        """Тест полного рабочего процесса."""
        # Добавляем задачу
        task = Task("Интеграционный тест", "Описание интеграционного теста", "15.12.2024")
        self.manager.add_task(task)

        # Проверяем сохранение в файл
        self.assertTrue(os.path.exists(self.temp_file.name))

        with open(self.temp_file.name, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['title'], "Интеграционный тест")

        # Создаем новый менеджер и проверяем загрузку
        new_manager = TaskManager(self.temp_file.name)
        self.assertEqual(len(new_manager), 1)
        self.assertEqual(new_manager.get_task(0).title, "Интеграционный тест")

        # Удаляем задачу
        new_manager.delete_task(0)
        self.assertEqual(len(new_manager), 0)

        # Проверяем сохранение после удаления
        with open(self.temp_file.name, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertEqual(len(data), 0)


def run_all_tests():
    """Запускает все тесты."""
    # Создаем тестовый набор
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Добавляем все тестовые классы
    test_classes = [
        TestTask,
        TestTaskManager,
        TestValidation,
        TestFileOperations,
        TestConstants,
        TestIntegration
    ]

    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)

    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    if success:
        print("\n✅ Все тесты прошли успешно!")
    else:
        print("\n❌ Некоторые тесты провалились!")

    exit(0 if success else 1)
