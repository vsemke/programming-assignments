"""
Оптимизации и улучшения производительности для менеджера задач.

Этот модуль содержит рекомендации и реализации для улучшения производительности
и читабельности кода проекта.
"""

import functools
import time
from typing import Callable, Any, Dict, List
from contextlib import contextmanager


class PerformanceMonitor:
    """Мониторинг производительности функций."""

    def __init__(self):
        self.measurements: Dict[str, List[float]] = {}

    def measure(self, func_name: str):
        """Декоратор для измерения времени выполнения функций."""
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.perf_counter()
                result = func(*args, **kwargs)
                end_time = time.perf_counter()

                execution_time = end_time - start_time

                if func_name not in self.measurements:
                    self.measurements[func_name] = []
                self.measurements[func_name].append(execution_time)

                return result
            return wrapper
        return decorator

    def get_stats(self) -> Dict[str, Dict[str, float]]:
        """Возвращает статистику по измерениям."""
        stats = {}
        for func_name, times in self.measurements.items():
            if times:
                stats[func_name] = {
                    'count': len(times),
                    'total_time': sum(times),
                    'avg_time': sum(times) / len(times),
                    'min_time': min(times),
                    'max_time': max(times)
                }
        return stats

    def print_stats(self) -> None:
        """Выводит статистику в консоль."""
        stats = self.get_stats()
        print("Статистика производительности:")
        print("-" * 50)

        for func_name, data in stats.items():
            print(f"{func_name}:")
            print(f"  Вызовов: {data['count']}")
            print(f"  Среднее время: {data['avg_time']:.6f} сек")
            print(f"  Общее время: {data['total_time']:.6f} сек")
            print(f"  Мин/Макс: {data['min_time']:.6f}/{data['max_time']:.6f} сек")
            print()


# Глобальный монитор производительности
performance_monitor = PerformanceMonitor()


@contextmanager
def performance_context(context_name: str):
    """Контекстный менеджер для измерения времени выполнения блока кода."""
    start_time = time.perf_counter()
    try:
        yield
    finally:
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        print(f"{context_name}: {execution_time:.6f} сек")


class CodeOptimizations:
    """Класс с рекомендациями по оптимизации кода."""

    @staticmethod
    def optimize_list_operations():
        """Оптимизация операций со списками."""
        recommendations = [
            "Используйте list comprehensions вместо циклов для создания списков",
            "Используйте enumerate() вместо range(len()) для итерации с индексами",
            "Избегайте создания промежуточных списков в больших циклах",
            "Используйте collections.deque для эффективных операций с очередями"
        ]
        return recommendations

    @staticmethod
    def optimize_string_operations():
        """Оптимизация операций со строками."""
        recommendations = [
            "Используйте f-строки вместо % форматирования или .format()",
            "Избегайте конкатенации строк в циклах - используйте .join()",
            "Используйте str.translate() для множественных замен символов",
            "Кешируйте часто используемые строковые операции"
        ]
        return recommendations

    @staticmethod
    def optimize_file_operations():
        """Оптимизация файловых операций."""
        recommendations = [
            "Используйте контекстные менеджеры (with) для работы с файлами",
            "Избегайте частого открытия/закрытия файлов в циклах",
            "Используйте буферизацию для больших файлов",
            "Кешируйте результаты чтения файлов при многократном доступе"
        ]
        return recommendations

    @staticmethod
    def optimize_gui_performance():
        """Оптимизация производительности GUI."""
        recommendations = [
            "Используйте after() вместо рекурсивных вызовов для обновления интерфейса",
            "Избегайте создания виджетов в циклах обновления",
            "Кешируйте часто используемые изображения и ресурсы",
            "Используйте Canvas для сложной графики вместо множества виджетов"
        ]
        return recommendations


def optimize_task_manager(manager_class):
    """Декоратор для оптимизации TaskManager."""
    original_init = manager_class.__init__
    original_add_task = manager_class.add_task
    original_save_to_file = manager_class.save_to_file

    @performance_monitor.measure(f"{manager_class.__name__}.__init__")
    def optimized_init(self, filename="tasks.json"):
        return original_init(self, filename)

    @performance_monitor.measure(f"{manager_class.__name__}.add_task")
    def optimized_add_task(self, task):
        # Предварительная проверка перед добавлением
        if not hasattr(task, 'title') or not task.title.strip():
            raise ValueError("Задача должна иметь название")

        return original_add_task(self, task)

    @performance_monitor.measure(f"{manager_class.__name__}.save_to_file")
    def optimized_save_to_file(self):
        # Оптимизация: сохраняем только если есть изменения
        if not hasattr(self, '_last_save_state'):
            self._last_save_state = None

        current_state = str([task.to_dict() for task in self.tasks])

        if current_state != self._last_save_state:
            result = original_save_to_file(self)
            if result is not None:  # Предполагаем, что метод возвращает результат
                self._last_save_state = current_state
            return result

        return True  # Файл не изменился

    # Заменяем методы
    manager_class.__init__ = optimized_init
    manager_class.add_task = optimized_add_task
    manager_class.save_to_file = optimized_save_to_file

    return manager_class


def create_memory_efficient_task_list(max_tasks: int = 1000):
    """Создает оптимизированный список задач."""
    from collections import deque

    class MemoryEfficientTaskList(deque):
        """Оптимизированный список задач с ограничением размера."""

        def __init__(self, max_size: int = max_tasks):
            super().__init__(maxlen=max_size)

        def add_task(self, task):
            """Добавляет задачу в список."""
            self.append(task)

        def get_recent_tasks(self, count: int = 10) -> List:
            """Получает последние N задач."""
            return list(self)[-count:] if self else []

        def clear_old_tasks(self, keep_recent: int = 100) -> None:
            """Очищает старые задачи, оставляя только недавние."""
            if len(self) > keep_recent:
                # Оставляем только последние keep_recent задач
                recent_tasks = list(self)[-keep_recent:]
                self.clear()
                self.extend(recent_tasks)

    return MemoryEfficientTaskList()


def optimize_json_operations():
    """Оптимизации для работы с JSON."""
    import json

    # Предкомпилированные настройки для быстрого доступа
    FAST_JSON_SETTINGS = {
        'indent': 4,
        'ensure_ascii': False,
        'separators': (',', ': ')
    }

    class OptimizedJSONEncoder(json.JSONEncoder):
        """Оптимизированный энкодер JSON."""

        def __init__(self, **kwargs):
            # Устанавливаем значения по умолчанию для лучшей производительности
            kwargs.setdefault('ensure_ascii', False)
            kwargs.setdefault('separators', (',', ': '))
            super().__init__(**kwargs)

    def fast_json_dumps(obj, **kwargs) -> str:
        """Быстрое преобразование объекта в JSON."""
        kwargs.update(FAST_JSON_SETTINGS)
        return json.dumps(obj, cls=OptimizedJSONEncoder, **kwargs)

    def fast_json_loads(json_str: str):
        """Быстрое парсинг JSON строки."""
        return json.loads(json_str)

    return fast_json_dumps, fast_json_loads


# Функции для оптимизации импорта модулей
def lazy_import(module_name: str, attr_name: str = None):
    """Ленивый импорт модулей для ускорения запуска."""
    def import_func():
        module = __import__(module_name, fromlist=[attr_name] if attr_name else [])
        return getattr(module, attr_name) if attr_name else module

    return import_func


# Оптимизированные импорты для часто используемых модулей
TKINTER_LAZY = lazy_import('tkinter')
TTK_LAZY = lazy_import('tkinter.ttk')
MESSAGEBOX_LAZY = lazy_import('tkinter.messagebox')
JSON_LAZY = lazy_import('json')


def get_optimized_imports():
    """Возвращает словарь с оптимизированными импортами."""
    return {
        'tk': TKINTER_LAZY,
        'ttk': TTK_LAZY,
        'messagebox': MESSAGEBOX_LAZY,
        'json': JSON_LAZY
    }


# Утилиты для профилирования памяти
def get_memory_usage():
    """Получает текущее использование памяти (если доступно)."""
    try:
        import psutil
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024  # В МБ
    except ImportError:
        return 0.0


def profile_memory_usage(func: Callable) -> Callable:
    """Декоратор для профилирования использования памяти."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        initial_memory = get_memory_usage()

        try:
            result = func(*args, **kwargs)
        except Exception as e:
            raise e
        finally:
            final_memory = get_memory_usage()
            memory_used = final_memory - initial_memory

            if memory_used > 0:
                print(f"Функция {func.__name__} использовала {memory_used:.2f} МБ памяти")

        return result

    return wrapper


# Рекомендации по оптимизации проекта
OPTIMIZATION_RECOMMENDATIONS = {
    'производительность': [
        "Используйте декораторы @performance_monitor.measure для критичных функций",
        "Кешируйте результаты часто вызываемых функций с помощью functools.lru_cache",
        "Избегайте глобальных переменных в часто вызываемом коде",
        "Используйте генераторы вместо списков для больших наборов данных"
    ],
    'память': [
        "Ограничивайте размер списков задач для предотвращения утечек памяти",
        "Используйте weakref для ссылок на большие объекты",
        "Регулярно очищайте кеш и временные данные",
        "Мониторьте использование памяти в продакшене"
    ],
    'gui': [
        "Используйте виртуальную прокрутку для больших списков",
        "Кешируйте изображения и ресурсы",
        "Избегайте частого пересоздания виджетов",
        "Используйте after() для отложенных операций"
    ]
}


def print_optimization_report():
    """Выводит отчет с рекомендациями по оптимизации."""
    print("Отчет по оптимизации проекта 'Менеджер задач'")
    print("Разработчик: Мельников Андрей Анатольевич")
    print("=" * 60)

    for category, recommendations in OPTIMIZATION_RECOMMENDATIONS.items():
        print(f"\n{category.upper()}:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")

    print("\n" + "=" * 60)
    print("Используйте PerformanceMonitor для анализа производительности")
    print("Рекомендуется регулярное профилирование памяти")


if __name__ == "__main__":
    print_optimization_report()

    # Пример использования мониторинга производительности
    monitor = PerformanceMonitor()

    @monitor.measure("test_function")
    def test_function():
        time.sleep(0.1)
        return "test"

    # Выполняем функцию несколько раз
    for _ in range(5):
        test_function()

    # Выводим статистику
    monitor.print_stats()
