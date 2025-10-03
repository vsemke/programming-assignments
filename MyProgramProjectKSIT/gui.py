"""
Графический интерфейс пользователя с использованием Tkinter.
Модульная архитектура с разделением логики по отдельным модулям.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# Добавляем текущую директорию в путь для импорта модулей
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from models import Customer, Product, Order
from db import DatabaseManager
from lib import customer_manager, product_manager, order_manager, analytics, admin_tools, dialogs, utils, data_operations


class MainApplication(tk.Tk):
    """
    Главное окно приложения системы управления заказами.

    Предоставляет интерфейс для управления клиентами, товарами, заказами,
    аналитикой и администрированием системы.
    """

    def __init__(self):
        """
        Инициализация главного приложения.
        """
        super().__init__()

        self.title("Система управления заказами")
        self.geometry("1200x800")
        self.resizable(True, True)

        # Инициализируем менеджер базы данных
        self.db_manager = DatabaseManager()

        # Центрируем окно
        utils.center_window(self)

        # Создаем менеджеры для различных модулей
        self.customer_mgr = customer_manager.CustomerManager(self.db_manager)
        self.product_mgr = product_manager.ProductManager(self.db_manager)
        self.order_mgr = order_manager.OrderManager(self.db_manager)
        self.analytics_mgr = analytics.AnalyticsManager(self.db_manager)
        self.admin_mgr = admin_tools.AdminToolsManager(self.db_manager)

        # Создаем интерфейс
        self.create_menu()
        self.create_widgets()

        # Настраиваем обработчик закрытия
        self.protocol("WM_DELETE_WINDOW", self._confirm_exit)

    def create_menu(self) -> None:
        """
        Создать главное меню приложения.
        """
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)

        # Экспорт/импорт данных
        #file_menu.add_command(
        #    label="Экспорт данных...", 
        #    command=lambda: self.show_export_dialog()
        #)
        #file_menu.add_command(
        #    label="Импорт данных...", 
        #    command=lambda: self.show_import_dialog()
        #)
        #file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self._confirm_exit)

        # Меню "Управление"
        manage_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Управление", menu=manage_menu)

        manage_menu.add_command(label="Клиенты", command=self.show_customers)
        manage_menu.add_command(label="Товары", command=self.show_products)
        manage_menu.add_command(label="Заказы", command=self.show_orders)

        # Меню "Аналитика"
        analytics_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Аналитика", menu=analytics_menu)

        analytics_menu.add_command(label="Панель аналитики", command=self.show_analytics)

        # Меню "Администрирование"
        admin_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Администрирование", menu=admin_menu)

        admin_menu.add_command(label="Инструменты администрирования", command=self.show_admin_panel)

        # Меню "Справка"
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)

        help_menu.add_command(label="О программе", command=dialogs.show_about_dialog)

    def create_widgets(self) -> None:
        """
        Создать основные виджеты главного окна.
        """
        # Основной фрейм
        self.main_frame = ttk.Frame(self, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Панель инструментов
        self.create_toolbar()

        # Основная область для отображения контента
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # Создаем стартовую страницу
        self.show_welcome_page()

    def create_toolbar(self) -> None:
        """
        Создать панель инструментов.
        """
        toolbar = ttk.Frame(self.main_frame, relief=tk.RAISED, borderwidth=1)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        # Быстрые кнопки действий
        buttons_frame = ttk.Frame(toolbar)
        buttons_frame.pack(padx=5, pady=5)

        ttk.Button(
            buttons_frame, 
            text="Клиенты", 
            command=self.show_customers,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            buttons_frame, 
            text="Товары", 
            command=self.show_products,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            buttons_frame, 
            text="Заказы", 
            command=self.show_orders,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            buttons_frame, 
            text="Аналитика", 
            command=self.show_analytics,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))

    def show_welcome_page(self) -> None:
        """
        Показать приветственную страницу.
        """
        # Очищаем контент-фрейм
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Создаем приветственную страницу
        welcome_frame = ttk.Frame(self.content_frame)
        welcome_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(
            welcome_frame,
            text="Система управления заказами",
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=(50, 20))

        # Описание
        desc_label = ttk.Label(
            welcome_frame,
            text="Добро пожаловать в систему управления заказами!\n\n"
                 "Используйте меню или кнопки выше для работы с:\n"
                 "• Управлением клиентами\n"
                 "• Каталогом товаров\n"
                 "• Созданием и отслеживанием заказов\n"
                 "• Анализом данных и отчетностью\n"
                 "• Администрированием системы",
            justify=tk.CENTER,
            font=("Arial", 12)
        )
        desc_label.pack(pady=(0, 50))

        # Статистика
        try:
            customers_count = len(self.db_manager.get_all_customers())
            products_count = len(self.db_manager.get_all_products())
            orders_count = len(self.db_manager.get_all_orders())

            stats_frame = ttk.LabelFrame(welcome_frame, text="Текущая статистика", padding="20")
            stats_frame.pack(fill=tk.X, padx=50)

            stats_text = f"""
Количество клиентов: {customers_count}
Количество товаров: {products_count}
Количество заказов: {orders_count}
            """

            stats_label = ttk.Label(stats_frame, text=stats_text, font=("Arial", 11))
            stats_label.pack()

        except Exception as e:
            error_label = ttk.Label(
                welcome_frame,
                text=f"Ошибка загрузки статистики: {str(e)}",
                foreground="red"
            )
            error_label.pack(pady=20)

    def show_customers(self) -> None:
        """
        Показать управление клиентами.
        """
        # Очищаем контент-фрейм
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Создаем интерфейс управления клиентами
        customers_frame = ttk.Frame(self.content_frame)
        customers_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(
            customers_frame,
            text="Управление клиентами",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Кнопки действий
        buttons_frame = ttk.Frame(customers_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Button(
            buttons_frame,
            text="Добавить клиента",
            command=self.add_customer
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            buttons_frame,
            text="Управление клиентами",
            command=self.view_all_customers
        ).pack(side=tk.LEFT)

        # Область для отображения списка клиентов
        list_frame = ttk.LabelFrame(customers_frame, text="Клиенты", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем таблицу клиентов
        columns = ("id", "name", "email", "phone", "address")
        self.customers_tree = ttk.Treeview(list_frame, columns=columns, show="headings")

        self.customers_tree.heading("id", text="ID")
        self.customers_tree.heading("name", text="Имя")
        self.customers_tree.heading("email", text="Email")
        self.customers_tree.heading("phone", text="Телефон")
        self.customers_tree.heading("address", text="Адрес")

        self.customers_tree.column("id", width=50)
        self.customers_tree.column("name", width=200)
        self.customers_tree.column("email", width=250)
        self.customers_tree.column("phone", width=150)
        self.customers_tree.column("address", width=200)

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.customers_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.customers_tree.xview)
        self.customers_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.customers_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Загружаем клиентов
        self.load_customers()

    def show_products(self) -> None:
        """
        Показать управление товарами.
        """
        # Очищаем контент-фрейм
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Создаем интерфейс управления товарами
        products_frame = ttk.Frame(self.content_frame)
        products_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(
            products_frame,
            text="Управление товарами",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Кнопки действий
        buttons_frame = ttk.Frame(products_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Button(
            buttons_frame,
            text="Добавить товар",
            command=self.add_product
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            buttons_frame,
            text="Управление товарами",
            command=self.view_all_products
        ).pack(side=tk.LEFT)

        # Область для отображения списка товаров
        list_frame = ttk.LabelFrame(products_frame, text="Товары", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем таблицу товаров
        columns = ("id", "name", "price", "description")
        self.products_tree = ttk.Treeview(list_frame, columns=columns, show="headings")

        self.products_tree.heading("id", text="ID")
        self.products_tree.heading("name", text="Название")
        self.products_tree.heading("price", text="Цена")
        self.products_tree.heading("description", text="Описание")

        self.products_tree.column("id", width=50)
        self.products_tree.column("name", width=250)
        self.products_tree.column("price", width=100)
        self.products_tree.column("description", width=300)

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.products_tree.xview)
        self.products_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.products_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Загружаем товары
        self.load_products()

    def show_orders(self) -> None:
        """
        Показать управление заказами.
        """
        # Очищаем контент-фрейм
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Создаем интерфейс управления заказами
        orders_frame = ttk.Frame(self.content_frame)
        orders_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(
            orders_frame,
            text="Управление заказами",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Кнопки действий
        buttons_frame = ttk.Frame(orders_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Button(
            buttons_frame,
            text="Создать заказ",
            command=self.create_order
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            buttons_frame,
            text="Просмотр и управление заказами",
            command=self.view_all_orders
        ).pack(side=tk.LEFT)

        # Область для отображения списка заказов
        list_frame = ttk.LabelFrame(orders_frame, text="Заказы", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем таблицу заказов
        columns = ("id", "customer", "date", "total", "status")
        self.orders_tree = ttk.Treeview(list_frame, columns=columns, show="headings")

        self.orders_tree.heading("id", text="ID")
        self.orders_tree.heading("customer", text="Клиент")
        self.orders_tree.heading("date", text="Дата")
        self.orders_tree.heading("total", text="Сумма")
        self.orders_tree.heading("status", text="Статус")

        self.orders_tree.column("id", width=50)
        self.orders_tree.column("customer", width=250)
        self.orders_tree.column("date", width=100)
        self.orders_tree.column("total", width=100)
        self.orders_tree.column("status", width=100)

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.orders_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.orders_tree.xview)
        self.orders_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.orders_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Загружаем заказы
        self.load_orders()

    def show_analytics(self) -> None:
        """
        Показать аналитику.
        """
        try:
            analytics_window = self.analytics_mgr.show_analytics_dashboard(self)
            analytics_window.transient(self)
            analytics_window.grab_set()
        except Exception as e:
            utils.show_error(self, f"Ошибка открытия аналитики: {str(e)}")

    def show_admin_panel(self) -> None:
        """
        Показать панель администрирования.
        """
        try:
            admin_window = self.admin_mgr.show_admin_panel(self)
            admin_window.transient(self)
            admin_window.grab_set()
        except Exception as e:
            utils.show_error(self, f"Ошибка открытия панели администрирования: {str(e)}")

    def load_customers(self) -> None:
        """Загрузить список клиентов в таблицу."""
        try:
            customers = self.db_manager.get_all_customers()

            # Очищаем таблицу
            for item in self.customers_tree.get_children():
                self.customers_tree.delete(item)

            # Добавляем клиентов
            for customer in customers:
                self.customers_tree.insert("", tk.END, values=(
                    customer.id,
                    customer.name,
                    customer.email,
                    customer.phone,
                    customer.address or ""
                ))
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки клиентов: {str(e)}")

    def load_products(self) -> None:
        """Загрузить список товаров в таблицу."""
        try:
            products = self.db_manager.get_all_products()

            # Очищаем таблицу
            for item in self.products_tree.get_children():
                self.products_tree.delete(item)

            # Добавляем товары
            for product in products:
                self.products_tree.insert("", tk.END, values=(
                    product.id,
                    product.name,
                    f"{product.price:.2f}",
                    product.description or ""
                ))
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки товаров: {str(e)}")

    def load_orders(self) -> None:
        """Загрузить список заказов в таблицу."""
        try:
            orders = self.db_manager.get_all_orders()

            # Очищаем таблицу
            for item in self.orders_tree.get_children():
                self.orders_tree.delete(item)

            # Добавляем заказы
            for order in orders:
                # Получаем имя клиента
                customer_name = "Неизвестен"
                for customer in self.db_manager.get_all_customers():
                    if customer.id == order.customer_id:
                        customer_name = customer.name
                        break

                self.orders_tree.insert("", tk.END, values=(
                    order.id,
                    customer_name,
                    order.order_date.strftime("%Y-%m-%d"),
                    f"{order.total_amount:.2f}",
                    order.status
                ))
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки заказов: {str(e)}")

    def add_customer(self) -> None:
        """Добавить нового клиента."""
        try:
            form = self.customer_mgr.create_customer_form(self)
            form.transient(self)
            form.grab_set()
            self.wait_window(form)
            self.load_customers()
        except Exception as e:
            utils.show_error(self, f"Ошибка создания формы клиента: {str(e)}")

    def view_all_customers(self) -> None:
        """Посмотреть всех клиентов."""
        try:
            list_window = self.customer_mgr.show_customers_list(self)
            list_window.transient(self)
            list_window.grab_set()
        except Exception as e:
            utils.show_error(self, f"Ошибка открытия списка клиентов: {str(e)}")

    def add_product(self) -> None:
        """Добавить новый товар."""
        try:
            form = self.product_mgr.create_product_form(self)
            form.transient(self)
            form.grab_set()
            self.wait_window(form)
            self.load_products()
        except Exception as e:
            utils.show_error(self, f"Ошибка создания формы товара: {str(e)}")

    def view_all_products(self) -> None:
        """Посмотреть все товары."""
        try:
            list_window = self.product_mgr.show_products_list(self)
            list_window.transient(self)
            list_window.grab_set()
        except Exception as e:
            utils.show_error(self, f"Ошибка открытия списка товаров: {str(e)}")

    def create_order(self) -> None:
        """Создать новый заказ."""
        try:
            form = self.order_mgr.create_order_form(self)
            form.transient(self)
            form.grab_set()
            self.wait_window(form)
            self.load_orders()
        except Exception as e:
            utils.show_error(self, f"Ошибка создания формы заказа: {str(e)}")

    def view_all_orders(self) -> None:
        """Посмотреть все заказы."""
        try:
            list_window = self.order_mgr.show_orders_list(self)
            list_window.transient(self)
            list_window.grab_set()
        except Exception as e:
            utils.show_error(self, f"Ошибка открытия списка заказов: {str(e)}")

    def _confirm_exit(self) -> None:
        """
        Подтвердить выход из приложения.
        """
        if dialogs.confirm_exit_dialog():
            self.quit()
            
    def show_export_dialog(self) -> None:
        """
        Показать диалог экспорта данных.
        """
        # Создаем диалоговое окно для выбора типа данных
        dialog = tk.Toplevel(self)
        dialog.title("Экспорт данных")
        dialog.transient(self)
        dialog.grab_set()
        
        # Центрируем окно
        dialog.geometry("300x200")
        dialog.resizable(False, False)
        utils.center_window(dialog)
        
        # Метка с инструкцией
        label = ttk.Label(
            dialog, 
            text="Выберите тип данных для экспорта:",
            padding=10
        )
        label.pack(pady=10)
        
        # Переменная для хранения выбранного типа
        selected_type = tk.StringVar(value="customers")
        
        # Радиокнопки для выбора типа данных
        ttk.Radiobutton(
            dialog, 
            text="Клиенты", 
            variable=selected_type, 
            value="customers"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Radiobutton(
            dialog, 
            text="Товары", 
            variable=selected_type, 
            value="products"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Radiobutton(
            dialog, 
            text="Заказы", 
            variable=selected_type, 
            value="orders"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        # Кнопка подтверждения
        def on_export():
            entity_type = selected_type.get()
            dialog.destroy()
            data_operations.export_data_dialog(self, self.db_manager, entity_type)
            
        ttk.Button(
            dialog, 
            text="Экспорт", 
            command=on_export
        ).pack(pady=20)
        
        # Кнопка отмены
        ttk.Button(
            dialog, 
            text="Отмена", 
            command=dialog.destroy
        ).pack(pady=5)
        
    def show_import_dialog(self) -> None:
        """
        Показать диалог импорта данных.
        """
        # Создаем диалоговое окно для выбора типа данных
        dialog = tk.Toplevel(self)
        dialog.title("Импорт данных")
        dialog.transient(self)
        dialog.grab_set()
        
        # Центрируем окно
        dialog.geometry("300x200")
        dialog.resizable(False, False)
        utils.center_window(dialog)
        
        # Метка с инструкцией
        label = ttk.Label(
            dialog, 
            text="Выберите тип данных для импорта:",
            padding=10
        )
        label.pack(pady=10)
        
        # Переменная для хранения выбранного типа
        selected_type = tk.StringVar(value="customers")
        
        # Радиокнопки для выбора типа данных
        ttk.Radiobutton(
            dialog, 
            text="Клиенты", 
            variable=selected_type, 
            value="customers"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Radiobutton(
            dialog, 
            text="Товары", 
            variable=selected_type, 
            value="products"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Radiobutton(
            dialog, 
            text="Заказы", 
            variable=selected_type, 
            value="orders"
        ).pack(anchor=tk.W, padx=20, pady=5)
        
        # Кнопка подтверждения
        def on_import():
            entity_type = selected_type.get()
            dialog.destroy()
            data_operations.import_data_dialog(self, self.db_manager, entity_type)
            
        ttk.Button(
            dialog, 
            text="Импорт", 
            command=on_import
        ).pack(pady=20)
        
        # Кнопка отмены
        ttk.Button(
            dialog, 
            text="Отмена", 
            command=dialog.destroy
        ).pack(pady=5)


# Точка входа в приложение
if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
