"""
Модуль для управления товарами в системе заказов.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, List, Tuple
from models import Product
from lib import utils


class ProductManager:
    """Класс для управления товарами."""

    def __init__(self, db_manager):
        """
        Инициализация менеджера товаров.

        Parameters
        ----------
        db_manager : DatabaseManager
            Менеджер базы данных
        """
        self.db_manager = db_manager

    def create_product_form(self, parent, product: Optional[Product] = None) -> 'ProductFormWindow':
        """
        Создать окно формы товара.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет
        product : Optional[Product]
            Товар для редактирования (None для нового)

        Returns
        -------
        ProductFormWindow
            Созданное окно формы
        """
        return ProductFormWindow(parent, self.db_manager, product)

    def show_products_list(self, parent) -> 'ProductsListWindow':
        """
        Показать окно списка товаров.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет

        Returns
        -------
        ProductsListWindow
            Созданное окно списка
        """
        return ProductsListWindow(parent, self.db_manager)

    def validate_product_data(self, name: str, price: str, description: str) -> Tuple[bool, float]:
        """
        Валидация данных товара.

        Parameters
        ----------
        name : str
            Название товара
        price : str
            Цена товара
        description : str
            Описание товара

        Returns
        -------
        tuple[bool, float]
            (валидность данных, цена как float)
        """
        if not name.strip():
            utils.show_error(None, message="Название обязательно для заполнения")
            return False, 0.0

        if not price.strip():
            utils.show_error(None, message="Цена обязательна для заполнения")
            return False, 0.0

        try:
            price_float = float(price.replace(',', '.'))
            if price_float <= 0:
                utils.show_error(None, message="Цена должна быть положительным числом")
                return False, 0.0
        except ValueError:
            utils.show_error(None, message="Некорректный формат цены")
            return False, 0.0

        return True, price_float

    def save_product(self, product_data: Dict[str, str], product: Optional[Product] = None) -> bool:
        """
        Сохранить товар в базу данных.

        Parameters
        ----------
        product_data : Dict[str, str]
            Данные товара
        product : Optional[Product]
            Существующий товар для обновления

        Returns
        -------
        bool
            True если сохранено успешно
        """
        try:
            is_valid, price = self.validate_product_data(
                product_data['name'],
                product_data['price'],
                product_data['description']
            )

            if not is_valid:
                return False

            if product:
                # Обновление существующего товара
                product.name = product_data['name']
                product.price = price
                product.description = product_data.get('description', '')
                self.db_manager.update_product(product)
                utils.show_info(None, message="Товар успешно обновлен")
            else:
                # Создание нового товара
                new_product = Product(
                    name=product_data['name'],
                    price=price,
                    description=product_data.get('description', ''),
                    product_id=None  # ID будет присвоен базой данных
                )
                self.db_manager.add_product(new_product)
                utils.show_info(None, message="Товар успешно добавлен")

            return True
        except Exception as e:
            utils.show_error(None, message=f"Ошибка при сохранении товара: {str(e)}")
            return False


class ProductFormWindow(tk.Toplevel):
    """
    Окно для добавления/редактирования товаров.
    """

    def __init__(self, parent, db_manager, product: Optional[Product] = None):
        """
        Инициализация окна формы товара.
        """
        super().__init__(parent)
        self.db_manager = db_manager
        self.product = product
        self.fields = {}

        title = "Редактировать товар" if product else "Добавить товар"
        self.title(title)
        self.geometry("500x350")
        self.resizable(False, False)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.create_widgets()
        if product:
            self.load_product_data()

    def create_widgets(self) -> None:
        """Создать виджеты формы."""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Поля ввода
        fields_config = [
            ("Название:", "name"),
            ("Цена:", "price"),
            ("Описание:", "description")
        ]

        for i, (label_text, field_name) in enumerate(fields_config):
            # Метка
            label = ttk.Label(main_frame, text=label_text)
            label.grid(row=i, column=0, sticky=tk.W, pady=5)

            # Поле ввода
            if field_name == "description":
                # Для описания используем текстовую область
                text_area = tk.Text(main_frame, height=4, width=37)
                text_area.grid(row=i, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
                self.fields[field_name] = text_area
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=i, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
                self.fields[field_name] = entry

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields_config), column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(button_frame, text="Сохранить", command=self.save_product)
        save_btn.pack(side=tk.LEFT, padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="Отмена", command=self.destroy)
        cancel_btn.pack(side=tk.LEFT)

    def load_product_data(self) -> None:
        """Загрузить данные товара в поля."""
        if self.product:
            self.fields['name'].insert(0, self.product.name)
            self.fields['price'].insert(0, str(self.product.price))
            self.fields['description'].insert('1.0', self.product.description or '')

    def save_product(self) -> None:
        """Сохранить товар."""
        product_data = {
            'name': self.fields['name'].get(),
            'price': self.fields['price'].get(),
            'description': self.fields['description'].get('1.0', tk.END).strip()
        }

        manager = ProductManager(self.db_manager)
        if manager.save_product(product_data, self.product):
            self.destroy()

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()


class ProductsListWindow(tk.Toplevel):
    """
    Окно списка товаров с возможностью поиска и фильтрации.
    """

    def __init__(self, parent, db_manager):
        """
        Инициализация окна списка товаров.
        """
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("Список товаров")
        self.geometry("700x500")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.products = []
        self.filtered_products = []

        self.create_widgets()
        self.load_products()

    def create_widgets(self) -> None:
        """Создать виджеты окна."""
        # Панель инструментов
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(toolbar, text="Добавить", command=self.add_product).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Редактировать", command=self.edit_product).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Удалить", command=self.delete_product).pack(side=tk.LEFT, padx=(0, 5))

        # Поле поиска
        search_frame = ttk.Frame(toolbar)
        search_frame.pack(side=tk.RIGHT)

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_products)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=(5, 0))

        # Таблица товаров
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "name", "price", "description")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Привязка двойного щелчка для редактирования
        self.tree.bind('<Double-1>', lambda event: self.edit_product())

        # Заголовки столбцов
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Название")
        self.tree.heading("price", text="Цена")
        self.tree.heading("description", text="Описание")

        # Ширина столбцов
        self.tree.column("id", width=50)
        self.tree.column("name", width=200)
        self.tree.column("price", width=100)
        self.tree.column("description", width=300)

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

    def load_products(self) -> None:
        """Загрузить список товаров."""
        try:
            self.products = self.db_manager.get_all_products()
            self.filtered_products = self.products.copy()
            self.refresh_table()
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки товаров: {str(e)}")

    def refresh_table(self) -> None:
        """Обновить таблицу товаров."""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Добавляем товары
        for product in self.filtered_products:
            self.tree.insert("", tk.END, values=(
                product.id,
                product.name,
                f"{product.price:.2f}",
                product.description or ""
            ))

    def filter_products(self, *args) -> None:
        """Фильтровать товары по поисковому запросу."""
        query = self.search_var.get().lower()
        self.filtered_products = [
            product for product in self.products
            if query in product.name.lower() or query in (product.description or '').lower()
        ]
        self.refresh_table()

    def add_product(self) -> None:
        """Добавить новый товар."""
        form = ProductFormWindow(self, self.db_manager)
        form.transient(self)
        form.grab_set()
        self.wait_window(form)
        self.load_products()

    def edit_product(self) -> None:
        """Редактировать выбранный товар."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите товар для редактирования")
            return

        item = self.tree.item(selection[0])
        product_id = item['values'][0]

        try:
            product = self.db_manager.get_product(product_id)
            if product:
                form = ProductFormWindow(self, self.db_manager, product)
                form.transient(self)
                form.grab_set()
                self.wait_window(form)
                self.load_products()
        except Exception as e:
            utils.show_error(self, f"Ошибка получения товара: {str(e)}")

    def delete_product(self) -> None:
        """Удалить выбранный товар."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите товар для удаления")
            return

        if not utils.show_question(self, "Удалить товар? Это действие нельзя отменить."):
            return

        item = self.tree.item(selection[0])
        product_id = item['values'][0]

        try:
            self.db_manager.delete_product(product_id)
            utils.show_info(self, "Товар удален")
            self.load_products()
        except Exception as e:
            utils.show_error(self, f"Ошибка удаления товара: {str(e)}")

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()
