"""
main.py
Точка входа в программу. Инициализирует базу данных, запускает GUI и
интегрирует анализ данных.

Импортируются модули: models, db, gui, analysis. Добавляются функции сортировки
заказов с использованием лямбда-выражений. В GUI добавляется меню "Аналитика".

Все публичные функции снабжены docstrings в формате numpydoc.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog
from typing import Callable, List, Optional

# Явно импортируем модули проекта
import models  # noqa: F401
from db import DatabaseManager
from gui import MainApplication
from models import DiscountOrder, Order

# Аналитика
from analysis import (
    build_customer_graph,
    get_top_customers_by_orders,
    plot_orders_over_time,
)


def sort_orders(orders: List[Order], key_func: Optional[Callable[[Order], object]] = None, reverse: bool = False) -> List[Order]:
    """Отсортировать список заказов пользовательской сортировкой.

    Parameters
    ----------
    orders : list of Order
        Список заказов для сортировки.
    key_func : callable, optional
        Ключ сортировки. Если не указан, сортируется по дате заказа.
    reverse : bool, optional
        Обратный порядок сортировки (по умолчанию False).

    Returns
    -------
    list of Order
        Отсортированный список заказов.
    """
    try:
        if key_func is None:
            key_func = lambda o: getattr(o, "date", None)
        return sorted(orders or [], key=key_func, reverse=reverse)
    except Exception:
        return orders or []


def get_sorted_orders_from_db(db_manager: DatabaseManager, by: str = "date", reverse: bool = False) -> List[Order]:
    """Получить заказы из БД и отсортировать по выбранному полю.

    Parameters
    ----------
    db_manager : DatabaseManager
        Менеджер базы данных.
    by : {"date", "total"}
        Поле сортировки: по дате заказа или по общей стоимости.
    reverse : bool, optional
        Обратный порядок (по умолчанию False).

    Returns
    -------
    list of Order
        Отсортированные заказы.
    """
    try:
        orders = db_manager.get_all_orders()
        if by == "total":
            return sort_orders(orders, key_func=lambda o: getattr(o, "total_cost", 0.0), reverse=reverse)
        # default: date
        return sort_orders(orders, key_func=lambda o: getattr(o, "date", None), reverse=reverse)
    except Exception:
        return []


def _attach_analytics_menu(app: MainApplication, db_manager: DatabaseManager) -> None:
    """Добавить в главное окно GUI меню "Аналитика" с действиями.

    Parameters
    ----------
    app : MainApplication
        Экземпляр главного окна.
    db_manager : DatabaseManager
        Менеджер базы данных, используемый для анализа.
    """
    try:
        # Получаем существующий menubar
        menu_name = app["menu"]
        menubar = app.nametowidget(menu_name) if menu_name else tk.Menu(app)
        if not menu_name:
            app.config(menu=menubar)

        analytics_menu = tk.Menu(menubar, tearoff=0)

        def _show_top_customers() -> None:
            try:
                n = simpledialog.askinteger("Топ клиентов", "Сколько клиентов показать?", initialvalue=5, minvalue=1)
                if not n:
                    return
                df = get_top_customers_by_orders(db_manager, top_n=int(n), use_custom_sort=True)
                if df.empty:
                    messagebox.showinfo("Топ клиентов", "Нет данных для отображения")
                    return
                messagebox.showinfo("Топ клиентов", df.to_string(index=False))
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка аналитики: {e}")

        def _show_orders_over_time() -> None:
            try:
                ax = plot_orders_over_time(db_manager)
                if ax is None:
                    messagebox.showinfo("Динамика заказов", "Нет данных для отображения")
                    return
                import matplotlib.pyplot as plt  # локальный импорт для показа
                plt.tight_layout()
                plt.show()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка построения графика: {e}")

        def _show_customer_graph() -> None:
            try:
                G = build_customer_graph(db_manager, mode="products")
                num_nodes = G.number_of_nodes()
                num_edges = G.number_of_edges()
                messagebox.showinfo("Граф клиентов", f"Узлов: {num_nodes}\nРёбер: {num_edges}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка построения графа: {e}")

        analytics_menu.add_command(label="Топ клиентов по заказам", command=_show_top_customers)
        analytics_menu.add_command(label="Динамика заказов по датам", command=_show_orders_over_time)
        analytics_menu.add_command(label="Граф связей клиентов (товары)", command=_show_customer_graph)

        menubar.add_cascade(label="Аналитика", menu=analytics_menu)
    except Exception:
        # Не прерываем запуск приложения при ошибках интеграции меню
        pass


def main() -> None:
    """Главная функция запуска приложения.

    Последовательность:
    1) Проверка инициализации БД и показ диалога выбора режима
    2) Сохранение выбранного режима в конфиг
    3) Создание и запуск GUI
    4) Интеграция аналитических действий и пользовательской сортировки
    """
    try:
        import os
        import sys
        
        # Добавляем текущую директорию в путь для импорта модулей
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)
            
        from lib.database_initializer import show_database_initialization_dialog
        from db import DatabaseManager
        
        def check_database_files_exist(db_type):
            """Проверяет существование файлов базы данных."""
            if db_type == "sqlite":
                return os.path.exists("data/database.db")
            else:  # file mode
                # Проверяем хотя бы один из файлов
                return (os.path.exists("data/customers.json") or 
                       os.path.exists("data/customers.csv") or
                       os.path.exists("data/products.json") or 
                       os.path.exists("data/products.csv"))
        
        # Проверяем существование и корректность конфигурационного файла
        config_path = os.path.join("data", "config.ini")
        from lib.config_manager import is_config_valid
        
        config_valid = is_config_valid(config_path)
        
        # Проверяем файлы базы данных, если конфиг корректен
        db_files_exist = False
        if config_valid:
            from lib.config_manager import get_config_manager
            config_manager = get_config_manager()
            db_type = config_manager.get_database_type()
            db_files_exist = check_database_files_exist(db_type)
        
        # Показываем диалог инициализации только если:
        # 1. Конфиг некорректен/отсутствует ИЛИ
        # 2. Файлы базы данных отсутствуют
        if not config_valid or not db_files_exist:
            if not config_valid:
                print("Конфигурационный файл отсутствует или некорректен.")
            if not db_files_exist:
                print("Файлы базы данных отсутствуют или повреждены.")
            print("Показываем диалог инициализации.")
            
            # Показываем диалог инициализации
            db_manager = show_database_initialization_dialog()
            
            if db_manager is None:
                print("Инициализация отменена. Приложение будет закрыто.")
                return
            
        else:
            # Конфиг и файлы БД существуют - запускаем приложение напрямую
            print(f"Конфигурация корректна, файлы БД существуют. Запускаем приложение.")
            
            # Получаем настройки из конфига
            db_type = config_manager.get_database_type()
            
            # Используем сохраненный режим
            db_path = os.path.join("data", "database.db") if db_type == "sqlite" else None
            db_manager = DatabaseManager(db_path=db_path)
            
            print(f"Загружена конфигурация: тип БД = {db_type}, fallback = {db_manager.fallback_mode}")

        app = MainApplication()

        # Подменяем менеджер БД приложения на единый экземпляр
        try:
            app.db_manager = db_manager
        except Exception:
            pass

        # Подключаем меню аналитики
        _attach_analytics_menu(app, db_manager)

        # Пример использования пользовательской сортировки (можно расширить по требованию)
        _ = get_sorted_orders_from_db(db_manager, by="date", reverse=False)

        app.mainloop()
    except Exception as e:
        # Глобальная обработка ошибок
        try:
            # Пытаемся показать пользователю окно ошибки, если GUI возможен
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Критическая ошибка", f"Приложение завершилось с ошибкой: {e}")
            root.destroy()
        except Exception:
            print(f"Критическая ошибка: {e}")


if __name__ == "__main__":
    main()

