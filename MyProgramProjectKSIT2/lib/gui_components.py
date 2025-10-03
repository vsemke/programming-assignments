"""
Компоненты графического интерфейса для менеджера задач.

Этот модуль содержит функции для создания и настройки виджетов GUI.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
from tkcalendar import DateEntry
from typing import Tuple, Dict, Any
from .constants import (
    COLORS, WINDOW_SETTINGS, TASK_COLUMNS, INPUT_FIELDS,
    DATE_PATTERN, DATE_LOCALE
)


def create_main_window() -> tk.Tk:
    """
    Создает главное окно приложения.

    Returns:
        tk.Tk: Главное окно приложения
    """
    root = tk.Tk()
    root.title(WINDOW_SETTINGS['title'])
    geometry = f"{WINDOW_SETTINGS['width']}x{WINDOW_SETTINGS['height']}"
    root.geometry(geometry)
    root.update_idletasks()
    root.resizable(*WINDOW_SETTINGS['resizable'])

    # Настраиваем веса сетки для адаптивного дизайна
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)

    # Центрируем окно
    center_window(root, WINDOW_SETTINGS['width'], WINDOW_SETTINGS['height'])

    return root


def create_main_frame(parent: tk.Tk) -> ttk.Frame:
    """
    Создает основной фрейм приложения.

    Args:
        parent: Родительский виджет

    Returns:
        ttk.Frame: Основной фрейм
    """
    main_frame = ttk.Frame(parent, padding="10")
    main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    # Настраиваем веса для адаптивного дизайна
    main_frame.grid_rowconfigure(1, weight=1)
    main_frame.grid_columnconfigure(1, weight=1)

    return main_frame


def create_input_section(parent: ttk.Frame) -> Tuple[ttk.Entry, scrolledtext.ScrolledText, DateEntry]:
    """
    Создает секцию ввода данных задачи.

    Args:
        parent: Родительский фрейм

    Returns:
        Tuple[ttk.Entry, scrolledtext.ScrolledText, DateEntry]: Кортеж виджетов ввода
    """
    input_frame = ttk.LabelFrame(parent, text="Добавить новую задачу", padding="10")
    input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
    input_frame.grid_columnconfigure(1, weight=1)

    # Поле названия
    ttk.Label(input_frame, text=INPUT_FIELDS['title']['label']).grid(
        row=0, column=0, sticky=tk.W, pady=2
    )
    title_entry = ttk.Entry(input_frame, width=INPUT_FIELDS['title']['width'])
    title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)

    # Поле описания
    ttk.Label(input_frame, text=INPUT_FIELDS['description']['label']).grid(
        row=1, column=0, sticky=(tk.W, tk.N), pady=2
    )
    description_text = scrolledtext.ScrolledText(
        input_frame,
        height=INPUT_FIELDS['description']['height'],
        width=INPUT_FIELDS['description']['width']
    )
    description_text.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)

    # Поле даты
    ttk.Label(input_frame, text=INPUT_FIELDS['date']['label']).grid(
        row=2, column=0, sticky=tk.W, pady=2
    )
    date_entry = DateEntry(
        input_frame,
        width=INPUT_FIELDS['date']['width'],
        background=COLORS['primary_bg'],
        foreground=COLORS['primary_fg'],
        borderwidth=2,
        date_pattern=DATE_PATTERN,
        locale=DATE_LOCALE
    )
    date_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)

    return title_entry, description_text, date_entry


def create_task_list_section(parent: ttk.Frame) -> ttk.Treeview:
    """
    Создает секцию списка задач.

    Args:
        parent: Родительский фрейм

    Returns:
        ttk.Treeview: Виджет дерева задач
    """
    list_frame = ttk.LabelFrame(parent, text="Список задач", padding="10")
    list_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
    list_frame.grid_rowconfigure(0, weight=1)
    list_frame.grid_columnconfigure(0, weight=1)

    # Создаем Treeview для отображения задач
    columns = ('title', 'description', 'due_date')
    task_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

    # Настраиваем заголовки колонок
    for col_id, config in TASK_COLUMNS.items():
        task_tree.heading(col_id, text=config['text'])
        task_tree.column(col_id, width=config['width'], minwidth=config['minwidth'])

    # Создаем полосу прокрутки
    scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=task_tree.yview)
    task_tree.configure(yscrollcommand=scrollbar.set)

    # Размещаем виджеты в сетке
    task_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

    return task_tree


def create_buttons_section(parent: ttk.Frame) -> Tuple[tk.Button, tk.Button, tk.Button, tk.Button]:
    """
    Создает секцию кнопок управления.

    Args:
        parent: Родительский фрейм

    Returns:
        Tuple[tk.Button, tk.Button, tk.Button, tk.Button]: Кнопки (добавить, удалить, обновить, очистить)
    """
    button_frame = ttk.Frame(parent)
    button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10))

    # Кнопка добавления задачи
    add_button = tk.Button(
        button_frame,
        text="Добавить задачу",
        width=20,
        bg="#4CAF50",
        fg="white",
        activebackground="#45A049",
        activeforeground="white",
        relief=tk.FLAT,
        pady=5
    )
    add_button.grid(row=0, column=0, padx=(0, 10), ipadx=5)

    # Кнопка удаления задачи
    delete_button = tk.Button(
        button_frame,
        text="Удалить задачу",
        width=20,
        bg="#F44336",
        fg="white",
        activebackground="#D32F2F",
        activeforeground="white",
        relief=tk.FLAT,
        pady=5
    )
    delete_button.grid(row=0, column=1, padx=10, ipadx=5)

    # Кнопка обновления списка
    refresh_button = tk.Button(
        button_frame,
        text="Обновить список",
        width=20,
        bg="#2196F3",
        fg="white",
        activebackground="#1976D2",
        activeforeground="white",
        relief=tk.FLAT,
        pady=5
    )
    refresh_button.grid(row=0, column=2, padx=(10, 0), ipadx=5)

    clear_button = tk.Button(
        button_frame,
        text="Очистить список задач",
        width=24,
        bg="#FF9800",
        fg="white",
        activebackground="#FB8C00",
        activeforeground="white",
        relief=tk.FLAT,
        pady=5
    )
    clear_button.grid(row=0, column=3, padx=(10, 0), ipadx=5)

    return add_button, delete_button, refresh_button, clear_button


def create_help_section(parent: ttk.Frame) -> ttk.LabelFrame:
    """
    Создает раздел с подсказками и горячими клавишами.

    Args:
        parent: Родительский фрейм

    Returns:
        ttk.LabelFrame: Фрейм с подсказками
    """
    help_frame = ttk.LabelFrame(parent, text="Помощь и горячие клавиши", padding="10")
    help_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

    shortcuts = [
        ("Ctrl+N", "Добавить задачу"),
        ("Ctrl+D", "Удалить выбранную задачу"),
        ("F5", "Обновить список задач"),
        ("Ctrl+Q", "Закрыть приложение"),
        ("Ctrl+E", "Открыть задачу для редактирования"),
        ("Ctrl+Shift+C", "Очистить список задач"),
        ("Двойной щелчок", "Редактировать выбранную задачу")
    ]

    for row_index, (shortcut, description) in enumerate(shortcuts):
        ttk.Label(help_frame, text=shortcut, font=("Arial", 10, "bold"), width=18, anchor=tk.W).grid(
            row=row_index, column=0, sticky=tk.W, pady=2
        )
        ttk.Label(help_frame, text=description, anchor=tk.W).grid(
            row=row_index, column=1, sticky=tk.W, pady=2
        )

    return help_frame


def configure_styles() -> None:
    """Настраивает стили виджетов."""
    style = ttk.Style()

    # Стиль для кнопок
    style.configure('Accent.TButton', background=COLORS['primary_bg'])

    # Стиль для рамок
    style.configure('Card.TLabelframe', background='white', borderwidth=1)

    # Стиль для рамок с заголовками
    style.configure('Card.TLabelframe.Label', background=COLORS['primary_bg'],
                   foreground=COLORS['primary_fg'])


def show_message(message: str, title: str = "Сообщение", message_type: str = "info") -> None:
    """
    Показывает сообщение пользователю.

    Args:
        message: Текст сообщения
        title: Заголовок окна сообщения
        message_type: Тип сообщения ('info', 'warning', 'error')
    """
    import tkinter.messagebox as messagebox

    if message_type == 'error':
        messagebox.showerror(title, message)
    elif message_type == 'warning':
        messagebox.showwarning(title, message)
    else:
        messagebox.showinfo(title, message)


def show_confirmation(message: str, title: str = "Подтверждение") -> bool:
    """
    Показывает диалог подтверждения.

    Args:
        message: Текст вопроса
        title: Заголовок диалога

    Returns:
        bool: True если пользователь подтвердил, False иначе
    """
    import tkinter.messagebox as messagebox
    return messagebox.askyesno(title, message)


def center_window(window: tk.Tk, width: int = None, height: int = None) -> None:
    """
    Центрирует окно на экране.

    Args:
        window: Окно для центрирования
        width: Ширина окна (если None, используется текущая)
        height: Высота окна (если None, используется текущая)
    """
    window.update_idletasks()

    if width is None or width <= 1:
        width = window.winfo_width()
        if width <= 1:
            width = window.winfo_reqwidth()
    if height is None or height <= 1:
        height = window.winfo_height()
        if height <= 1:
            height = window.winfo_reqheight()

    # Получаем размеры экрана
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    # Вычисляем координаты для центрирования
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2

    window.geometry(f"{width}x{height}+{x}+{y}")


def set_window_icon(window: tk.Tk, icon_path: str = None) -> None:
    """
    Устанавливает иконку окна.

    Args:
        window: Окно для настройки
        icon_path: Путь к файлу иконки
    """
    if icon_path and hasattr(window, 'iconbitmap'):
        try:
            window.iconbitmap(icon_path)
        except tk.TclError:
            pass  # Игнорируем ошибки с иконкой


def create_tooltip(widget: tk.Widget, text: str) -> None:
    """
    Создает подсказку для виджета.

    Args:
        widget: Виджет для которого создается подсказка
        text: Текст подсказки
    """
    def show_tooltip(event):
        tooltip = tk.Toplevel()
        tooltip.wm_overrideredirect(True)
        tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")

        label = ttk.Label(tooltip, text=text, background="#ffffe0",
                         relief="solid", borderwidth=1)
        label.pack()

        def hide_tooltip():
            tooltip.destroy()

        widget.tooltip = tooltip
        tooltip.after(3000, hide_tooltip)

    def hide_tooltip(event):
        if hasattr(widget, 'tooltip'):
            widget.tooltip.destroy()
            delattr(widget, 'tooltip')

    widget.bind("<Enter>", show_tooltip)
    widget.bind("<Leave>", hide_tooltip)


def validate_numeric_input(char: str) -> bool:
    """
    Валидирует ввод числовых значений.

    Args:
        char: Введенный символ

    Returns:
        bool: True если символ допустим
    """
    return char.isdigit() or char == ""


def create_menu_bar(parent: tk.Tk, about_command: callable = None) -> tk.Menu:
    """
    Создает меню приложения.

    Args:
        parent: Главное окно
        about_command: Функция для обработки события "О программе"

    Returns:
        tk.Menu: Меню приложения
    """
    menubar = tk.Menu(parent)
    parent.config(menu=menubar)

    # Меню "Файл"
    file_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Файл", menu=file_menu)
    file_menu.add_command(label="Выход", command=parent.quit)

    # Меню "Справка"
    help_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Справка", menu=help_menu)
    if about_command:
        help_menu.add_command(label="О программе", command=about_command)
    else:
        help_menu.add_command(label="О программе", command=lambda: create_about_dialog(parent))

    return menubar


def create_about_dialog(parent: tk.Tk) -> None:
    """
    Создает диалоговое окно 'О программе'.

    Args:
        parent: Родительское окно
    """
    from .constants import APP_NAME, APP_VERSION, APP_AUTHOR

    about_text = f"""
{APP_NAME} v{APP_VERSION}

Автор: {APP_AUTHOR}

Описание:
Мощное приложение для управления задачами с графическим интерфейсом.

Возможности:
• Добавление и редактирование задач
• Сохранение данных в JSON формате
• Удобный календарь для выбора дат
• Автоматическое сохранение изменений
• Поиск и фильтрация задач
• Статистика производительности

Создано с использованием:
• Python 3.8+
• Tkinter для графического интерфейса
• tkcalendar для работы с датами
• JSON для хранения данных
    """

    # Создаем модальное окно
    about_window = tk.Toplevel(parent)
    about_window.title("О программе")
    about_window.geometry("600x500")
    about_window.resizable(False, False)
    about_window.transient(parent)
    about_window.grab_set()

    # Центрируем окно относительно родительского
    parent_x = parent.winfo_x()
    parent_y = parent.winfo_y()
    parent_width = parent.winfo_width()
    parent_height = parent.winfo_height()

    about_width = 600
    about_height = 500
    x = parent_x + (parent_width - about_width) // 2
    y = parent_y + (parent_height - about_height) // 2

    about_window.geometry(f"{about_width}x{about_height}+{x}+{y}")

    # Создаем текстовый виджет с информацией
    text_widget = tk.Text(
        about_window,
        wrap=tk.WORD,
        padx=20,
        pady=20,
        font=("Arial", 10)
    )
    text_widget.pack(fill=tk.BOTH, expand=True)
    text_widget.insert(tk.END, about_text)
    text_widget.config(state=tk.DISABLED)  # Делаем текст только для чтения

    # Создаем рамку с кнопкой OK
    button_frame = tk.Frame(about_window)
    button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

    ok_button = tk.Button(
        button_frame,
        text="OK",
        command=about_window.destroy,
        width=10,
        bg="#4CAF50",
        fg="white",
        font=("Arial", 10, "bold")
    )
    ok_button.pack()

    # Делаем кнопку OK активной по умолчанию
    about_window.bind("<Return>", lambda e: about_window.destroy())
    about_window.bind("<Escape>", lambda e: about_window.destroy())
    ok_button.focus_set()

    # Запрещаем закрытие окна через крестик
    about_window.protocol("WM_DELETE_WINDOW", lambda: None)
