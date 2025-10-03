"""
Обработчики событий графического интерфейса для менеджера задач.

Этот модуль содержит функции для обработки действий пользователя.
"""

import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date
from typing import Callable, Optional, TYPE_CHECKING
from .models import Task, TaskManager
from .validation import validate_task_data, ValidationError, truncate_text
from .constants import MESSAGES, format_message

if TYPE_CHECKING:
    from .gui_components import TaskManagerGUI


def handle_add_task(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает добавление новой задачи.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    try:
        # Получаем данные из формы
        title = gui_instance.title_entry.get().strip()
        description = gui_instance.description_text.get("1.0", tk.END).strip()
        due_date = gui_instance.date_entry.get()

        # Валидируем данные
        validated_data = validate_task_data(title, description, due_date)

        # Создаем задачу и добавляем в менеджер
        task = Task(
            validated_data['title'],
            validated_data['description'],
            validated_data['due_date']
        )

        gui_instance.task_manager.add_task(task)

        # Очищаем форму
        clear_input_form(gui_instance)

        # Обновляем список задач
        refresh_task_list(gui_instance)

        # Показываем сообщение об успехе (асинхронно)
        gui_instance.root.after(
            100,
            lambda: show_message(
                format_message('task_added'),
                "Успех"
            )
        )

    except ValidationError as e:
        show_error(
            e.message,
            f"Ошибка валидации - {e.field.title() if e.field else 'Общая'}"
        )
    except Exception as e:
        error_msg = format_message('error_add_failed', error=str(e))
        show_error(error_msg, "Ошибка добавления")


def handle_delete_task(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает удаление выбранной задачи.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    # Получаем выбранный элемент
    selection = gui_instance.task_tree.selection()

    if not selection:
        show_warning(
            format_message('error_no_selection'),
            "Предупреждение"
        )
        return

    # Получаем индекс выбранного элемента
    item = selection[0]
    index = gui_instance.task_tree.index(item)

    # Показываем подтверждение удаления
    confirm_msg = format_message('error_delete_confirm')
    if not show_confirmation(confirm_msg, "Подтверждение удаления"):
        return

    try:
        # Удаляем задачу из менеджера
        if gui_instance.task_manager.delete_task(index):
            # Обновляем список задач
            refresh_task_list(gui_instance)

            # Показываем сообщение об успехе (асинхронно)
            gui_instance.root.after(
                100,
                lambda: show_message(
                    format_message('task_deleted'),
                    "Успех"
                )
            )
        else:
            show_error(
                format_message('error_invalid_index'),
                "Ошибка удаления"
            )

    except Exception as e:
        error_msg = format_message('error_delete_failed', error=str(e))
        show_error(error_msg, "Ошибка удаления")


def handle_refresh_tasks(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает обновление списка задач.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    try:
        refresh_task_list(gui_instance)
    except Exception as e:
        show_error(f"Ошибка обновления списка: {str(e)}", "Ошибка")


def handle_clear_all_tasks(gui_instance: 'TaskManagerGUI') -> None:
    """Очищает все задачи после подтверждения пользователя."""
    if not show_confirmation("Вы уверены, что хотите удалить все задачи?", "Очистить список задач"):
        return

    try:
        gui_instance.task_manager.clear_all_tasks()
        refresh_task_list(gui_instance)
        gui_instance.root.after(100, lambda: show_message("Все задачи были удалены.", "Список очищен"))
    except Exception as e:
        show_error(f"Не удалось очистить список задач: {str(e)}", "Ошибка очистки")


def handle_window_close(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает закрытие окна приложения.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    # Сохраняем задачи перед выходом
    try:
        gui_instance.task_manager.save_to_file()
    except Exception as e:
        show_error(f"Ошибка сохранения при выходе: {str(e)}", "Ошибка")
    finally:
        gui_instance.root.destroy()


def refresh_task_list(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обновляет отображение списка задач.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    # Очищаем существующие элементы
    for item in gui_instance.task_tree.get_children():
        gui_instance.task_tree.delete(item)

    # Добавляем текущие задачи
    for task in gui_instance.task_manager.list_tasks():
        # Обрезаем описание для отображения
        display_description = truncate_text(task.description, 50)

        gui_instance.task_tree.insert('', tk.END, values=(
            task.title,
            display_description,
            task.due_date
        ))


def clear_input_form(gui_instance: 'TaskManagerGUI') -> None:
    """
    Очищает форму ввода данных.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    gui_instance.title_entry.delete(0, tk.END)
    gui_instance.description_text.delete("1.0", tk.END)
    gui_instance.date_entry.set_date(date.today())


def load_tasks_on_startup(gui_instance: 'TaskManagerGUI') -> None:
    """
    Загружает задачи при запуске приложения.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    try:
        # Обновляем отображение задач
        refresh_task_list(gui_instance)

        # Показываем статус загрузки
        task_count = len(gui_instance.task_manager)
        if task_count > 0:
            filename = gui_instance.task_manager.filename
            status_msg = format_message('tasks_loaded', count=task_count, filename=filename)
            gui_instance.root.after(
                500,
                lambda: show_message(status_msg, "Загрузка завершена")
            )

    except Exception as e:
        show_error(f"Ошибка загрузки задач: {str(e)}", "Ошибка загрузки")


def show_message(message: str, title: str = "Сообщение") -> None:
    """Показывает информационное сообщение."""
    messagebox.showinfo(title, message)


def show_error(message: str, title: str = "Ошибка") -> None:
    """Показывает сообщение об ошибке."""
    messagebox.showerror(title, message)


def show_warning(message: str, title: str = "Предупреждение") -> None:
    """Показывает предупреждающее сообщение."""
    messagebox.showwarning(title, message)


def show_confirmation(message: str, title: str = "Подтверждение") -> bool:
    """Показывает диалог подтверждения."""
    return messagebox.askyesno(title, message)


def setup_double_click_handler(gui_instance: 'TaskManagerGUI') -> None:
    """
    Настраивает обработчик двойного щелчка по задачам.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    gui_instance.task_tree.bind('<Double-1>', lambda e: handle_task_double_click(gui_instance, e))


def bind_keyboard_shortcuts(gui_instance: 'TaskManagerGUI') -> None:
    """
    Назначает горячие клавиши для приложения.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    gui_instance.root.bind('<Control-n>', lambda e: handle_add_task(gui_instance))
    gui_instance.root.bind('<Control-d>', lambda e: handle_delete_task(gui_instance))
    gui_instance.root.bind('<F5>', lambda e: handle_refresh_tasks(gui_instance))
    gui_instance.root.bind('<Control-q>', lambda e: handle_window_close(gui_instance))
    gui_instance.root.bind('<Control-e>', lambda e: handle_task_double_click(gui_instance, e))
    gui_instance.root.bind('<Control-Shift-c>', lambda e: handle_clear_all_tasks(gui_instance))


def setup_event_handlers(gui_instance: 'TaskManagerGUI') -> None:
    """
    Настраивает обработчики событий для GUI.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    # Назначаем обработчики для кнопок
    gui_instance.add_button.config(command=lambda: handle_add_task(gui_instance))
    gui_instance.delete_button.config(command=lambda: handle_delete_task(gui_instance))
    gui_instance.refresh_button.config(command=lambda: handle_refresh_tasks(gui_instance))
    gui_instance.clear_button.config(command=lambda: handle_clear_all_tasks(gui_instance))

    # Назначаем обработчик закрытия окна
    gui_instance.root.protocol("WM_DELETE_WINDOW", lambda: handle_window_close(gui_instance))

    # Назначаем горячие клавиши
    bind_keyboard_shortcuts(gui_instance)


def handle_task_double_click(gui_instance: 'TaskManagerGUI', event: tk.Event) -> None:
    """
    Обрабатывает двойной щелчок по задаче для редактирования.

    Args:
        gui_instance: Экземпляр GUI приложения
        event: Событие двойного щелчка
    """
    # Получаем выбранный элемент
    selection = gui_instance.task_tree.selection()

    if selection:
        item = selection[0]
        index = gui_instance.task_tree.index(item)
        task = gui_instance.task_manager.get_task(index)

        if task:
            # Заполняем форму данными задачи для редактирования
            gui_instance.title_entry.delete(0, tk.END)
            gui_instance.title_entry.insert(0, task.title)
            gui_instance.description_text.delete("1.0", tk.END)
            gui_instance.description_text.insert("1.0", task.description)
            
            # Устанавливаем дату
            try:
                date_obj = datetime.strptime(task.due_date, "%d.%m.%Y").date()
                gui_instance.date_entry.set_date(date_obj)
            except ValueError:
                # Если дата в неправильном формате, устанавливаем текущую
                gui_instance.date_entry.set_date(datetime.now().date())
            
            # Сохраняем индекс редактируемой задачи
            gui_instance.editing_task_index = index
            
            # Изменяем кнопку на "Обновить задачу"
            gui_instance.add_button.config(text="Обновить задачу", command=lambda: handle_update_task(gui_instance))
            
            # Показываем сообщение пользователю
            gui_instance.root.after(100, lambda: show_message("Задача загружена для редактирования. Нажмите 'Обновить задачу' для сохранения изменений.", "Редактирование"))


def handle_update_task(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает обновление редактируемой задачи.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    if not hasattr(gui_instance, 'editing_task_index'):
        return
    
    try:
        # Получаем данные из формы
        title = gui_instance.title_entry.get().strip()
        description = gui_instance.description_text.get("1.0", tk.END).strip()
        due_date = gui_instance.date_entry.get()

        # Валидируем данные
        validated_data = validate_task_data(title, description, due_date)

        # Получаем редактируемую задачу
        task = gui_instance.task_manager.get_task(gui_instance.editing_task_index)
        if task:
            # Обновляем данные задачи
            task.title = validated_data['title']
            task.description = validated_data['description']
            task.due_date = validated_data['due_date']
            
            # Сохраняем изменения
            gui_instance.task_manager.save_to_file()
            
            # Очищаем форму
            clear_input_form(gui_instance)
            
            # Обновляем список задач
            refresh_task_list(gui_instance)
            
            # Возвращаем кнопку в режим добавления
            gui_instance.add_button.config(text="Добавить задачу", command=lambda: handle_add_task(gui_instance))
            
            # Удаляем флаг редактирования
            if hasattr(gui_instance, 'editing_task_index'):
                delattr(gui_instance, 'editing_task_index')
            
            # Показываем сообщение об успехе
            gui_instance.root.after(100, lambda: show_message("Задача успешно обновлена!", "Успех"))
        
    except ValidationError as e:
        show_error(
            e.message,
            f"Ошибка валидации - {e.field.title() if e.field else 'Общая'}"
        )
    except Exception as e:
        error_msg = format_message('error_add_failed', error=str(e))
        show_error(error_msg, "Ошибка обновления")


def auto_save_tasks(gui_instance: 'TaskManagerGUI', interval_ms: int = 30000) -> None:
    """
    Настраивает автосохранение задач.

    Args:
        gui_instance: Экземпляр GUI приложения
        interval_ms: Интервал автосохранения в миллисекундах
    """
    def auto_save():
        try:
            gui_instance.task_manager.save_to_file()
        except Exception as e:
            print(f"Ошибка автосохранения: {e}")
        finally:
            # Планируем следующее автосохранение
            gui_instance.root.after(interval_ms, auto_save)

    # Запускаем автосохранение
    gui_instance.root.after(interval_ms, auto_save)


def handle_about_dialog(gui_instance: 'TaskManagerGUI') -> None:
    """
    Обрабатывает событие открытия диалога 'О программе'.

    Args:
        gui_instance: Экземпляр GUI приложения
    """
    from .gui_components import create_about_dialog
    create_about_dialog(gui_instance.root)


def export_tasks_to_text(gui_instance: 'TaskManagerGUI', filename: str = "tasks_export.txt") -> None:
    """
    Экспортирует задачи в текстовый файл.

    Args:
        gui_instance: Экземпляр GUI приложения
        filename: Имя файла для экспорта
    """
    try:
        tasks = gui_instance.task_manager.list_tasks()

        with open(filename, 'w', encoding='utf-8') as file:
            file.write("Мои задачи\n")
            file.write("=" * 50 + "\n\n")

            for i, task in enumerate(tasks, 1):
                file.write(f"Задача #{i}\n")
                file.write(f"Название: {task.title}\n")
                file.write(f"Описание: {task.description}\n")
                file.write(f"Срок: {task.due_date}\n")
                file.write("-" * 30 + "\n")

        show_message(f"Задачи экспортированы в файл {filename}", "Экспорт завершен")

    except Exception as e:
        show_error(f"Ошибка экспорта: {str(e)}", "Ошибка экспорта")
