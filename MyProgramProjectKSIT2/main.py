"""
Точка входа для приложения "Менеджер задач".

Этот модуль обеспечивает запуск графического интерфейса приложения
и инициализацию всех необходимых компонентов.
"""

import sys
import os
import json
import configparser
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Tuple

import tkinter as tk


# Добавляем корневую директорию в путь для импорта
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

CONFIG_FILE = root_dir / "config.ini"
TASKS_FILE = root_dir / "tasks.json"


@dataclass
class AppConfig:
    show_init_window: bool = True


def load_app_config() -> AppConfig:
    config = configparser.ConfigParser()
    if CONFIG_FILE.exists():
        config.read(CONFIG_FILE, encoding="utf-8")
        show_init = config.getboolean("General", "show_init_window", fallback=True)
    else:
        show_init = True
    return AppConfig(show_init_window=show_init)


def save_app_config(app_config: AppConfig) -> None:
    config = configparser.ConfigParser()
    config["General"] = {
        "show_init_window": str(app_config.show_init_window)
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as config_file:
        config.write(config_file)


def ensure_tasks_file() -> None:
    if not TASKS_FILE.exists():
        with open(TASKS_FILE, "w", encoding="utf-8") as tasks_file:
            json.dump([], tasks_file, ensure_ascii=False, indent=4)


def populate_demo_tasks() -> None:
    base_tasks = [
        ("Познакомиться с приложением", "Изучите интерфейс, добавьте и удалите пару задач для проверки."),
        ("Настроить категории", "Создайте категории и теги, чтобы структурировать список задач."),
        ("Запланировать неделю", "Заполните задачи на текущую неделю и назначьте дедлайны."),
        ("Синхронизировать календарь", "Проверьте синхронизацию задач с календарем или напоминаниями."),
        ("Разобрать входящие задачи", "Просмотрите все новые задачи и распределите их по спискам."),
        ("Проверить архив", "Проверьте завершенные задачи и очистите неактуальные записи."),
        ("Создать шаблоны", "Создайте шаблоны задач для повторяющихся активностей."),
        ("Назначить приоритеты", "Проставьте уровень важности для ключевых задач недели."),
        ("Доработать описание", "Уточните детали в описаниях задач, добавьте ссылки и файлы."),
        ("Назначить сроки", "Пересмотрите дедлайны и убедитесь, что они реалистичны."),
        ("Подготовить презентацию", "Сформируйте список слайдов и материалы для презентации проекта."),
        ("Организовать встречу", "Назначьте встречу с командой и разошлите приглашения."),
        ("Проверить отчеты", "Соберите статистику и подготовьте еженедельный отчет."),
        ("Составить чек-лист", "Создайте чек-лист для запуска нового релиза."),
        ("Настроить уведомления", "Проверьте работу напоминаний и уведомлений для задач."),
        ("Обновить документацию", "Поправьте README, инструкции и пользовательское руководство."),
        ("Проанализировать обратную связь", "Изучите отзывы пользователей и сформируйте список улучшений."),
        ("Спланировать обучение", "Подготовьте материалы для обучения новых сотрудников."),
        ("Проверить интеграции", "Убедитесь, что внешние сервисы подключены и работают корректно."),
        ("Уточнить требования", "Свяжитесь с заказчиком и подтвердите актуальные требования."),
        ("Настроить резервное копирование", "Проверьте, что резервные копии данных создаются по расписанию."),
        ("Подготовить релиз", "Составьте план релиза и определите необходимые проверки."),
        ("Проверить производительность", "Запустите замеры скорости работы приложения."),
        ("Провести ретроспективу", "Организуйте встречу для обсуждения результатов спринта."),
        ("Сформировать дорожную карту", "Определите ключевые этапы развития проекта."),
        ("Продумать маркетинг", "Соберите идеи для продвижения новой функциональности."),
        ("Оценить риски", "Составьте список рисков и план реагирования на них."),
        ("Подготовить FAQ", "Сформируйте список часто задаваемых вопросов для пользователей."),
        ("Обновить контакты", "Актуализируйте список контактов команды и партнеров."),
        ("Запустить опрос", "Создайте форму обратной связи и отправьте пользователям."),
        ("Спланировать отпуск", "Согласуйте график отпусков и найдите замены."),
        ("Проверить лицензии", "Убедитесь, что все используемые инструменты лицензированы."),
        ("Подготовить KPI", "Определите ключевые метрики эффективности команды."),
        ("Согласовать бюджет", "Составьте бюджет проекта и согласуйте с руководством."),
        ("Собрать материалы", "Подготовьте все файлы и документы для будущего мероприятия."),
        ("Проверить безопасность", "Проведите аудит прав доступа и паролей."),
        ("Составить расписание", "Создайте расписание встреч и рабочих сессий на месяц."),
        ("Обновить зависимости", "Проверьте и обновите зависимости проекта."),
        ("Подготовить релиз-ноты", "Опишите изменения и улучшения, которые войдут в релиз."),
        ("Собрать идеи", "Организуйте мозговой штурм и зафиксируйте идеи команды."),
        ("Провести код-ревью", "Запланируйте проверку кода и распределите reviewers."),
        ("Подготовить демо", "Соберите сценарий демонстрации для заказчика."),
        ("Настроить тестирование", "Определите тест-кейсы и подготовьте тестовые данные."),
        ("Проверить уведомления", "Убедитесь, что email и push-уведомления приходят корректно."),
    ]

    demo_tasks = []
    for index, (title, description) in enumerate(base_tasks, start=1):
        due_date = (datetime.now() + timedelta(days=index)).strftime("%d.%m.%Y")
        demo_tasks.append({
            "title": title,
            "description": description,
            "due_date": due_date
        })

    with open(TASKS_FILE, "w", encoding="utf-8") as tasks_file:
        json.dump(demo_tasks, tasks_file, ensure_ascii=False, indent=4)


def show_initialization_window(app_config: AppConfig) -> Tuple[AppConfig, str]:

    dialog = tk.Tk()
    dialog.title("Первый запуск менеджера задач")
    dialog.geometry("420x240")
    dialog.resizable(False, False)

    # Центрирование окна
    dialog.update_idletasks()
    screen_w = dialog.winfo_screenwidth()
    screen_h = dialog.winfo_screenheight()
    size = tuple(int(_) for _ in dialog.geometry().split("+")[0].split("x"))
    x = (screen_w - size[0]) // 2
    y = (screen_h - size[1]) // 2
    dialog.geometry(f"{size[0]}x{size[1]}+{x}+{y}")

    info_text = (
        "Добро пожаловать в Менеджер задач!\n"
        "Перед началом работы вы можете загрузить демонстрационные данные "
        "или продолжить с пустым списком."
    )

    tk.Label(dialog, text=info_text, justify=tk.LEFT, wraplength=380).pack(padx=20, pady=(20, 10))

    checkbox_var = tk.BooleanVar(value=not app_config.show_init_window)

    button_frame = tk.Frame(dialog)
    button_frame.pack(pady=10)

    result = {"action": "continue"}

    def on_continue():
        result["action"] = "continue"
        dialog.destroy()

    def on_demo():
        result["action"] = "demo"
        dialog.destroy()

    continue_button = tk.Button(
        button_frame,
        text="Продолжить запуск",
        width=20,
        bg="#4CAF50",
        fg="white",
        activebackground="#45A049",
        activeforeground="white",
        relief=tk.FLAT,
        command=on_continue
    )
    continue_button.grid(row=0, column=0, padx=10)

    demo_button = tk.Button(
        button_frame,
        text="Заполнить DEMO данными",
        width=22,
        bg="#2196F3",
        fg="white",
        activebackground="#1976D2",
        activeforeground="white",
        relief=tk.FLAT,
        command=on_demo
    )
    demo_button.grid(row=0, column=1, padx=10)

    tk.Checkbutton(
        dialog,
        text="Не показывать это окно при следующих запусках",
        variable=checkbox_var
    ).pack(pady=(15, 10))

    dialog.protocol("WM_DELETE_WINDOW", on_continue)
    continue_button.focus_set()
    dialog.mainloop()

    app_config.show_init_window = not checkbox_var.get()
    return app_config, result["action"]

# Добавляем корневую директорию в путь для импорта
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

def main() -> None:
    """
    Главная функция приложения.

    Выполняет следующие действия:
    1. Проверяет наличие всех необходимых зависимостей
    2. Инициализирует графический интерфейс
    3. Запускает главное окно приложения
    4. Обрабатывает завершение работы приложения
    """
    try:
        # Инициализируем файлы и конфигурацию
        initialize_application()

        # Проверяем наличие зависимостей
        check_dependencies()

        # Импортируем и запускаем GUI
        from gui import main as gui_main

        print("Запуск Менеджера задач v1.0...")
        print("Автор: Мельников Андрей Анатольевич")
        print("=" * 50)

        # Запускаем графический интерфейс
        gui_main()

    except ImportError as e:
        print(f"Ошибка импорта: {e}")
        print("Убедитесь, что все зависимости установлены:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка запуска приложения: {e}")
        sys.exit(1)


def check_dependencies() -> None:
    """
    Проверяет наличие необходимых зависимостей.

    Raises:
        ImportError: Если какая-либо зависимость отсутствует
    """
    required_modules = [
        'tkinter',
        'tkcalendar',
        'json',
        'datetime'
    ]

    missing_modules = []

    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)

    if missing_modules:
        raise ImportError(f"Отсутствуют модули: {', '.join(missing_modules)}")

    # Проверяем версии модулей (если возможно)
    try:
        import tkinter
        import tkcalendar
        print(f"Tkinter версия: {tkinter.TkVersion}")
        print(f"tkcalendar версия: {tkcalendar.__version__}")
    except Exception:
        pass  # Игнорируем ошибки получения версий


def print_welcome_message() -> None:
    """Выводит приветственное сообщение."""
    print("=" * 60)
    print("МЕНЕДЖЕР ЗАДАЧ v1.0")
    print("=" * 60)
    print("Автор: Мельников Андрей Анатольевич")
    print()
    print("Возможности:")
    print("• Управление задачами через графический интерфейс")
    print("• Автоматическое сохранение в JSON формате")
    print("• Поиск и фильтрация задач")
    print("• Статистика производительности")
    print("• Полная русификация интерфейса")
    print()
    print("Для выхода используйте меню Файл -> Выход")
    print("=" * 60)


def setup_environment() -> None:
    """
    Настраивает окружение для корректной работы приложения.

    Устанавливает:
    - Кодировку UTF-8 для корректной работы с русским текстом
    - Обработку сигналов завершения
    """
    # Устанавливаем кодировку UTF-8
    if hasattr(sys, 'getdefaultencoding'):
        if sys.getdefaultencoding() != 'utf-8':
            reload(sys)
            sys.setdefaultencoding('utf-8')

    # Настраиваем обработку сигналов
    import signal
    def signal_handler(signum, frame):
        print("\nПолучен сигнал завершения. Выход...")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


def initialize_application() -> None:
    """Выполняет инициализацию файлов и первоначальные настройки."""
    app_config = load_app_config()

    # Если файл задач отсутствует, создаем пустой
    ensure_tasks_file()

    action = "continue"
    if app_config.show_init_window:
        app_config, action = show_initialization_window(app_config)

    # Сохраняем настройки независимо от выбора, чтобы config.ini существовал
    save_app_config(app_config)

    if action == "demo":
        populate_demo_tasks()
    else:
        ensure_tasks_file()


if __name__ == "__main__":
    # Настраиваем окружение
    setup_environment()

    # Выводим приветственное сообщение
    print_welcome_message()

    # Запускаем приложение
    main()
