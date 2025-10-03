"""
Графический интерфейс для менеджера задач.

Этот модуль предоставляет графический интерфейс пользователя для управления задачами,
используя компоненты из библиотеки lib.
"""

import tkinter as tk
from typing import TYPE_CHECKING

from lib.models import TaskManager
from lib.gui_components import (
    create_main_window, create_main_frame,
    create_input_section, create_task_list_section,
    create_buttons_section, create_help_section,
    configure_styles, center_window
)
from lib.gui_handlers import (
    handle_add_task, handle_delete_task, handle_refresh_tasks,
    handle_window_close, load_tasks_on_startup, setup_event_handlers,
    setup_double_click_handler, auto_save_tasks, handle_about_dialog
)
from lib.constants import WINDOW_SETTINGS

if TYPE_CHECKING:
    pass


class TaskManagerGUI:
    """
    Графический интерфейс приложения для управления задачами.

    Предоставляет удобный интерфейс для добавления, просмотра и удаления задач
    с автоматическим сохранением через TaskManager.
    """

    def __init__(self, root: tk.Tk) -> None:
        """
        Инициализирует GUI приложение.

        Args:
            root: Главное окно Tkinter
        """
        self.root = root
        self.task_manager = TaskManager()  # Автоматически загружает из tasks.json

        # Настраиваем окно
        self.setup_window()

        # Создаем виджеты
        self.create_widgets()

        # Загружаем задачи при запуске
        load_tasks_on_startup(self)

        # Настраиваем обработчики событий
        setup_event_handlers(self)

        # Настраиваем двойной щелчок по задачам
        setup_double_click_handler(self)

        # Настраиваем автосохранение (каждые 30 секунд)
        auto_save_tasks(self, interval_ms=30000)

    def setup_window(self) -> None:
        """Настраивает свойства главного окна."""
        self.root.title(WINDOW_SETTINGS['title'])
        self.root.geometry(f"{WINDOW_SETTINGS['width']}x{WINDOW_SETTINGS['height']}")
        self.root.minsize(WINDOW_SETTINGS['width'], WINDOW_SETTINGS['height'])
        self.root.resizable(*WINDOW_SETTINGS['resizable'])

        # Центрируем окно на экране
        center_window(self.root, WINDOW_SETTINGS['width'], WINDOW_SETTINGS['height'])

        # Настраиваем веса сетки для адаптивного дизайна
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Настраиваем стили

    def create_widgets(self) -> None:
        """Создает и размещает все виджеты GUI."""
        # Создаем основной фрейм
        main_frame = create_main_frame(self.root)
        
        # Создаем секцию ввода данных
        self.title_entry, self.description_text, self.date_entry = create_input_section(main_frame)
        
        # Создаем секцию списка задач
        self.task_tree = create_task_list_section(main_frame)
        
        # Создаем секцию кнопок
        (self.add_button,
         self.delete_button,
         self.refresh_button,
         self.clear_button) = create_buttons_section(main_frame)

        # Создаем секцию помощи
        self.help_frame = create_help_section(main_frame)
        
        # Создаем меню с обработчиком 'О программе'
        from lib.gui_components import create_menu_bar
        create_menu_bar(self.root, lambda: handle_about_dialog(self))

    def run(self) -> None:
        """Запускает GUI приложение."""
        self.root.mainloop()


def main() -> None:
    """Главная функция для запуска приложения."""
    root = create_main_window()
    app = TaskManagerGUI(root)
    app.run()


if __name__ == "__main__":
    main()
