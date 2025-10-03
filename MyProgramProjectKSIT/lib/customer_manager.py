"""
Модуль для управления клиентами в системе заказов.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, List
import re
from models import Customer
from lib import utils


class CustomerManager:
    """Класс для управления клиентами."""

    def __init__(self, db_manager):
        """
        Инициализация менеджера клиентов.

        Parameters
        ----------
        db_manager : DatabaseManager
            Менеджер базы данных
        """
        self.db_manager = db_manager

    def create_customer_form(self, parent, customer: Optional[Customer] = None) -> 'CustomerFormWindow':
        """
        Создать окно формы клиента.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет
        customer : Optional[Customer]
            Клиент для редактирования (None для нового)

        Returns
        -------
        CustomerFormWindow
            Созданное окно формы
        """
        return CustomerFormWindow(parent, self.db_manager, customer)

    def show_customers_list(self, parent) -> 'CustomersListWindow':
        """
        Показать окно списка клиентов.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет

        Returns
        -------
        CustomersListWindow
            Созданное окно списка
        """
        return CustomersListWindow(parent, self.db_manager)

    def validate_customer_data(self, name: str, email: str, phone: str, address: str = "") -> bool:
        """
        Валидация данных клиента.

        Parameters
        ----------
        name : str
            Имя клиента
        email : str
            Email клиента
        phone : str
            Телефон клиента

        Returns
        -------
        bool
            True если данные валидны
        """
        if not name.strip():
            utils.show_error(None, message="Имя обязательно для заполнения")
            return False

        if not email.strip():
            utils.show_error(None, message="Email обязателен для заполнения")
            return False

        if not phone.strip():
            utils.show_error(None, message="Телефон обязателен для заполнения")
            return False

        if not utils.validate_email(email):
            utils.show_error(None, message="Некорректный формат email адреса")
            return False

        if not utils.validate_phone(phone):
            utils.show_error(None, message="Некорректный формат номера телефона")
            return False

        return True

    def save_customer(self, customer_data: Dict[str, str], customer: Optional[Customer] = None) -> bool:
        """
        Сохранить клиента в базу данных.

        Parameters
        ----------
        customer_data : Dict[str, str]
            Данные клиента
        customer : Optional[Customer]
            Существующий клиент для обновления

        Returns
        -------
        bool
            True если сохранено успешно
        """
        try:
            if customer:
                # Обновление существующего клиента
                customer.name = customer_data['name']
                customer.email = customer_data['email']
                customer.phone = customer_data['phone']
                customer.address = customer_data.get('address', '')
                self.db_manager.update_customer(customer)
                utils.show_info(None, message="Клиент успешно обновлен")
            else:
                # Создание нового клиента
                new_customer = Customer(
                    name=customer_data['name'],
                    email=customer_data['email'],
                    phone=customer_data['phone'],
                    address=customer_data.get('address', ''),
                    customer_id=None  # ID будет присвоен базой данных
                )
                self.db_manager.add_customer(new_customer)
                utils.show_info(None, message="Клиент успешно добавлен")

            return True
        except Exception as e:
            utils.show_error(None, message=f"Ошибка при сохранении клиента: {str(e)}")
            return False


class CustomerFormWindow(tk.Toplevel):
    """
    Окно для добавления/редактирования клиентов.
    """

    def __init__(self, parent, db_manager, customer: Optional[Customer] = None):
        """
        Инициализация окна формы клиента.
        """
        super().__init__(parent)
        self.db_manager = db_manager
        self.customer = customer
        self.fields = {}

        title = "Редактировать клиента" if customer else "Добавить клиента"
        self.title(title)
        self.geometry("500x400")
        self.resizable(False, False)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.create_widgets()
        if customer:
            self.load_customer_data()

    def create_widgets(self) -> None:
        """Создать виджеты формы."""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Поля ввода
        fields_config = [
            ("Имя:", "name"),
            ("Email:", "email"),
            ("Телефон:", "phone"),
            ("Адрес:", "address")
        ]

        for i, (label_text, field_name) in enumerate(fields_config):
            # Метка
            label = ttk.Label(main_frame, text=label_text)
            label.grid(row=i, column=0, sticky=tk.W, pady=5)

            # Поле ввода
            entry = ttk.Entry(main_frame, width=40)
            entry.grid(row=i, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
            self.fields[field_name] = entry

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields_config), column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(button_frame, text="Сохранить", command=self.save_customer)
        save_btn.pack(side=tk.LEFT, padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="Отмена", command=self.destroy)
        cancel_btn.pack(side=tk.LEFT)

    def load_customer_data(self) -> None:
        """Загрузить данные клиента в поля."""
        if self.customer:
            self.fields['name'].insert(0, self.customer.name)
            self.fields['email'].insert(0, self.customer.email)
            self.fields['phone'].insert(0, self.customer.phone)
            self.fields['address'].insert(0, self.customer.address or '')

    def save_customer(self) -> None:
        """Сохранить клиента."""
        customer_data = {
            'name': self.fields['name'].get(),
            'email': self.fields['email'].get(),
            'phone': self.fields['phone'].get(),
            'address': self.fields['address'].get()
        }

        manager = CustomerManager(self.db_manager)
        if manager.validate_customer_data(**customer_data):
            if manager.save_customer(customer_data, self.customer):
                self.destroy()

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()


class CustomersListWindow(tk.Toplevel):
    """
    Окно списка клиентов с возможностью поиска и фильтрации.
    """

    def __init__(self, parent, db_manager):
        """
        Инициализация окна списка клиентов.
        """
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("Список клиентов")
        self.geometry("800x600")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.customers = []
        self.filtered_customers = []

        self.create_widgets()
        self.load_customers()

    def create_widgets(self) -> None:
        """Создать виджеты окна."""
        # Панель инструментов
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(toolbar, text="Добавить", command=self.add_customer).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Редактировать", command=self.edit_customer).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Удалить", command=self.delete_customer).pack(side=tk.LEFT, padx=(0, 5))

        # Поле поиска
        search_frame = ttk.Frame(toolbar)
        search_frame.pack(side=tk.RIGHT)

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_customers)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=(5, 0))

        # Таблица клиентов
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "name", "email", "phone", "address")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # Заголовки столбцов
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Имя")
        self.tree.heading("email", text="Email")
        self.tree.heading("phone", text="Телефон")
        self.tree.heading("address", text="Адрес")

        # Ширина столбцов
        self.tree.column("id", width=50)
        self.tree.column("name", width=150)
        self.tree.column("email", width=200)
        self.tree.column("phone", width=120)
        self.tree.column("address", width=200)

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Привязка двойного щелчка для редактирования
        self.tree.bind('<Double-1>', lambda event: self.edit_customer())

    def load_customers(self) -> None:
        """Загрузить список клиентов."""
        try:
            self.customers = self.db_manager.get_all_customers()
            self.filtered_customers = self.customers.copy()
            self.refresh_table()
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки клиентов: {str(e)}")

    def refresh_table(self) -> None:
        """Обновить таблицу клиентов."""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Добавляем клиентов
        for customer in self.filtered_customers:
            self.tree.insert("", tk.END, values=(
                customer.id,
                customer.name,
                customer.email,
                customer.phone,
                customer.address or ""
            ))

    def filter_customers(self, *args) -> None:
        """Фильтровать клиентов по поисковому запросу."""
        query = self.search_var.get().lower()
        self.filtered_customers = [
            customer for customer in self.customers
            if query in customer.name.lower() or query in customer.email.lower()
        ]
        self.refresh_table()

    def add_customer(self) -> None:
        """Добавить нового клиента."""
        form = CustomerFormWindow(self, self.db_manager)
        form.transient(self)
        form.grab_set()
        self.wait_window(form)
        self.load_customers()  # Перезагружаем список после закрытия формы

    def edit_customer(self) -> None:
        """Редактировать выбранного клиента."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите клиента для редактирования")
            return

        item = self.tree.item(selection[0])
        customer_id = item['values'][0]

        try:
            customer = self.db_manager.get_customer(customer_id)
            if customer:
                form = CustomerFormWindow(self, self.db_manager, customer)
                form.transient(self)
                form.grab_set()
                self.wait_window(form)
                self.load_customers()  # Перезагружаем список после закрытия формы
        except Exception as e:
            utils.show_error(self, f"Ошибка получения клиента: {str(e)}")

    def delete_customer(self) -> None:
        """Удалить выбранного клиента."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите клиента для удаления")
            return

        if not utils.show_question(self, "Удалить клиента? Это действие нельзя отменить."):
            return

        item = self.tree.item(selection[0])
        customer_id = item['values'][0]

        try:
            self.db_manager.delete_customer(customer_id)
            utils.show_info(self, "Клиент удален")
            self.load_customers()
        except Exception as e:
            utils.show_error(self, f"Ошибка удаления клиента: {str(e)}")

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()
