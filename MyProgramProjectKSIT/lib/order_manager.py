"""
Модуль для управления заказами в системе заказов.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, List
from datetime import datetime, date
from models import Order, Product, Customer
from lib import utils


class OrderManager:
    """Класс для управления заказами."""

    def __init__(self, db_manager):
        """
        Инициализация менеджера заказов.

        Parameters
        ----------
        db_manager : DatabaseManager
            Менеджер базы данных
        """
        self.db_manager = db_manager

    def create_order_form(self, parent, order: Optional[Order] = None) -> 'OrderFormWindow':
        """
        Создать окно формы заказа.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет
        order : Optional[Order]
            Заказ для редактирования (None для нового)

        Returns
        -------
        OrderFormWindow
            Созданное окно формы
        """
        return OrderFormWindow(parent, self.db_manager, order)

    def show_orders_list(self, parent) -> 'OrdersListWindow':
        """
        Показать окно списка заказов.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет

        Returns
        -------
        OrdersListWindow
            Созданное окно списка
        """
        return OrdersListWindow(parent, self.db_manager)

    def calculate_order_total(self, order_items: List[Dict]) -> float:
        """
        Рассчитать общую стоимость заказа.

        Parameters
        ----------
        order_items : List[Dict]
            Список товаров в заказе

        Returns
        -------
        float
            Общая стоимость
        """
        total = 0.0
        for item in order_items:
            total += item['product'].price * item['quantity']
        return total

    def validate_order_data(self, customer_id: int, order_items: List[Dict], order_date: date) -> bool:
        """
        Валидация данных заказа.

        Parameters
        ----------
        customer_id : int
            ID клиента
        order_items : List[Dict]
            Список товаров в заказе
        order_date : date
            Дата заказа

        Returns
        -------
        bool
            True если данные валидны
        """
        if customer_id <= 0:
            utils.show_error(None, message="Выберите клиента")
            return False

        if not order_items:
            utils.show_error(None, message="Добавьте товары в заказ")
            return False

        if order_date > date.today():
            utils.show_error(None, message="Дата заказа не может быть в будущем")
            return False

        return True

    def save_order(self, order_data: Dict, order: Optional[Order] = None) -> bool:
        """
        Сохранить заказ в базу данных.

        Parameters
        ----------
        order_data : Dict
            Данные заказа
        order : Optional[Order]
            Существующий заказ для обновления

        Returns
        -------
        bool
            True если сохранено успешно
        """
        try:
            if order:
                # Обновление существующего заказа пока не поддерживается
                utils.show_warning(None, message="Обновление заказов пока не поддерживается")
                return False
            else:
                # Создание нового заказа
                # Создаем список товаров из элементов заказа
                products = []
                for item in order_data['items']:
                    # Добавляем товар в список нужное количество раз
                    for _ in range(item['quantity']):
                        products.append(item['product'])
                
                # Создаем заказ с товарами
                new_order = Order(
                    customer_id=order_data['customer_id'],
                    products=products,
                    order_id=None  # ID будет присвоен базой данных
                )
                
                # Сохраняем заказ
                order_id = self.db_manager.add_order(new_order)
                
                if order_id:
                    utils.show_info(None, message="Заказ успешно создан")
                    return True
                else:
                    utils.show_error(None, message="Ошибка при создании заказа")
                    return False
        except Exception as e:
            utils.show_error(None, message=f"Ошибка при сохранении заказа: {str(e)}")
            return False


class OrderFormWindow(tk.Toplevel):
    """
    Окно для создания/редактирования заказов.
    """

    def __init__(self, parent, db_manager, order: Optional[Order] = None):
        """
        Инициализация окна формы заказа.
        """
        super().__init__(parent)
        self.db_manager = db_manager
        self.order = order
        self.order_items = []
        self.customers = []
        self.products = []

        title = "Редактировать заказ" if order else "Создать заказ"
        self.title(title)
        self.geometry("800x600")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.create_widgets()
        self.load_data()
        if order:
            self.load_order_data()

    def create_widgets(self) -> None:
        """Создать виджеты формы."""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Выбор клиента
        customer_frame = ttk.LabelFrame(main_frame, text="Клиент", padding="5")
        customer_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(customer_frame, text="Клиент:").grid(row=0, column=0, sticky=tk.W)
        self.customer_combo = ttk.Combobox(customer_frame, state="readonly", width=50)
        self.customer_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        self.customer_combo.bind('<<ComboboxSelected>>', self.on_customer_selected)

        # Дата заказа
        date_frame = ttk.Frame(customer_frame)
        date_frame.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))

        ttk.Label(date_frame, text="Дата заказа:").pack(side=tk.LEFT)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(date_frame, textvariable=self.date_var, width=15)
        date_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Товары в заказе
        items_frame = ttk.LabelFrame(main_frame, text="Товары в заказе", padding="5")
        items_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Панель инструментов для товаров
        toolbar = ttk.Frame(items_frame)
        toolbar.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(toolbar, text="Добавить товар", command=self.add_product_to_order).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Удалить товар", command=self.remove_product_from_order).pack(side=tk.LEFT, padx=(10, 0))

        # Таблица товаров
        table_frame = ttk.Frame(items_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("product", "quantity", "price", "total")
        self.items_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

        self.items_tree.heading("product", text="Товар")
        self.items_tree.heading("quantity", text="Количество")
        self.items_tree.heading("price", text="Цена")
        self.items_tree.heading("total", text="Сумма")

        self.items_tree.column("product", width=300)
        self.items_tree.column("quantity", width=100)
        self.items_tree.column("price", width=100)
        self.items_tree.column("total", width=100)

        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=v_scrollbar.set)

        self.items_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Общая сумма
        total_frame = ttk.Frame(main_frame)
        total_frame.pack(fill=tk.X, pady=(0, 10))

        self.total_var = tk.StringVar(value="Итого: 0.00")
        total_label = ttk.Label(total_frame, textvariable=self.total_var, font=("Arial", 12, "bold"))
        total_label.pack(anchor=tk.E)

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        save_btn = ttk.Button(button_frame, text="Сохранить", command=self.save_order)
        save_btn.pack(side=tk.RIGHT, padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="Отмена", command=self.destroy)
        cancel_btn.pack(side=tk.RIGHT)

    def load_data(self) -> None:
        """Загрузить данные клиентов и товаров."""
        try:
            self.customers = self.db_manager.get_all_customers()
            self.products = self.db_manager.get_all_products()

            # Заполняем комбобокс клиентов
            customer_values = [f"{c.id}: {c.name}" for c in self.customers]
            self.customer_combo['values'] = customer_values

        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки данных: {str(e)}")

    def load_order_data(self) -> None:
        """Загрузить данные заказа в форму."""
        if not self.order:
            return

        # Устанавливаем клиента
        for customer in self.customers:
            if customer.id == self.order.customer_id:
                customer_text = f"{customer.id}: {customer.name}"
                self.customer_combo.set(customer_text)
                break

        # Устанавливаем дату
        self.date_var.set(self.order.order_date.strftime("%Y-%m-%d"))

        # Загружаем товары в заказе
        try:
            order_items = self.db_manager.get_order_items(self.order.id)
            for item in order_items:
                product = next((p for p in self.products if p.id == item['product_id']), None)
                if product:
                    self.order_items.append({
                        'product': product,
                        'quantity': item['quantity']
                    })

            self.refresh_items_table()
            self.update_total()
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки товаров заказа: {str(e)}")

    def refresh_items_table(self) -> None:
        """Обновить таблицу товаров в заказе."""
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)

        for item in self.order_items:
            product = item['product']
            quantity = item['quantity']
            total = product.price * quantity

            self.items_tree.insert("", tk.END, values=(
                product.name,
                quantity,
                f"{product.price:.2f}",
                f"{total:.2f}"
            ))

    def update_total(self) -> None:
        """Обновить общую сумму заказа."""
        total = sum(item['product'].price * item['quantity'] for item in self.order_items)
        self.total_var.set(f"Итого: {total:.2f}")

    def add_product_to_order(self) -> None:
        """Добавить товар в заказ."""
        if not self.products:
            utils.show_warning(self, "Нет доступных товаров")
            return

        # Создаем окно выбора товара
        product_window = tk.Toplevel(self)
        product_window.title("Выбрать товар")
        product_window.geometry("400x400")
        utils.center_window(product_window)

        # Список товаров
        list_frame = ttk.Frame(product_window, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("name", "price")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)

        tree.heading("name", text="Название")
        tree.heading("price", text="Цена")
        tree.column("name", width=250)
        tree.column("price", width=100)

        for product in self.products:
            tree.insert("", tk.END, values=(product.name, f"{product.price:.2f}"))

        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=v_scrollbar.set)

        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        # Поле количества
        quantity_frame = ttk.Frame(product_window, padding="10")
        quantity_frame.pack(fill=tk.X)

        ttk.Label(quantity_frame, text="Количество:").grid(row=0, column=0, sticky=tk.W)
        quantity_var = tk.StringVar(value="1")
        quantity_entry = ttk.Entry(quantity_frame, textvariable=quantity_var, width=10)
        quantity_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))

        # Кнопки
        button_frame = ttk.Frame(quantity_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=(10, 0))

        def add_selected_product():
            selection = tree.selection()
            if not selection:
                utils.show_warning(product_window, "Выберите товар")
                return

            try:
                quantity = int(quantity_var.get())
                if quantity <= 0:
                    utils.show_warning(product_window, "Количество должно быть положительным")
                    return
            except ValueError:
                utils.show_warning(product_window, "Некорректное количество")
                return

            item = tree.item(selection[0])
            product_name = item['values'][0]

            # Находим продукт
            product = next((p for p in self.products if p.name == product_name), None)
            if product:
                # Проверяем, не добавлен ли уже этот товар
                existing_item = next((item for item in self.order_items if item['product'].id == product.id), None)
                if existing_item:
                    utils.show_warning(product_window, "Этот товар уже добавлен в заказ")
                else:
                    self.order_items.append({
                        'product': product,
                        'quantity': quantity
                    })
                    self.refresh_items_table()
                    self.update_total()
                    product_window.destroy()

        ttk.Button(button_frame, text="Добавить", command=add_selected_product).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Отмена", command=product_window.destroy).pack(side=tk.LEFT)

        product_window.transient(self)
        product_window.grab_set()

    def remove_product_from_order(self) -> None:
        """Удалить товар из заказа."""
        selection = self.items_tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите товар для удаления")
            return

        # Находим индекс выбранного товара
        for item in self.items_tree.get_children():
            if item in selection:
                # Находим соответствующий элемент в order_items
                item_values = self.items_tree.item(item)['values']
                product_name = item_values[0]

                # Удаляем из списка
                self.order_items = [oi for oi in self.order_items if oi['product'].name != product_name]
                break

        self.refresh_items_table()
        self.update_total()

    def on_customer_selected(self, event=None) -> None:
        """Обработчик выбора клиента."""
        pass  # Заглушка для будущего функционала

    def save_order(self) -> None:
        """Сохранить заказ."""
        # Получаем ID выбранного клиента
        customer_text = self.customer_combo.get()
        if not customer_text:
            utils.show_error(self, "Выберите клиента")
            return

        try:
            customer_id = int(customer_text.split(':')[0])
        except (ValueError, IndexError):
            utils.show_error(self, "Ошибка выбора клиента")
            return

        # Получаем дату заказа
        try:
            order_date = datetime.strptime(self.date_var.get(), "%Y-%m-%d").date()
        except ValueError:
            utils.show_error(self, "Некорректная дата заказа")
            return

        # Рассчитываем общую сумму
        total_amount = sum(item['product'].price * item['quantity'] for item in self.order_items)

        order_data = {
            'customer_id': customer_id,
            'order_date': order_date,
            'total_amount': total_amount,
            'items': self.order_items
        }

        manager = OrderManager(self.db_manager)
        if manager.validate_order_data(customer_id, self.order_items, order_date):
            if manager.save_order(order_data, self.order):
                self.destroy()

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()


class OrdersListWindow(tk.Toplevel):
    """
    Окно списка заказов с возможностью фильтрации и сортировки.
    """

    def __init__(self, parent, db_manager):
        """
        Инициализация окна списка заказов.
        """
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("Список заказов")
        self.geometry("1000x600")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.orders = []
        self.filtered_orders = []

        self.create_widgets()
        self.load_orders()

    def create_widgets(self) -> None:
        """Создать виджеты окна."""
        # Панель инструментов
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(toolbar, text="Создать заказ", command=self.create_order).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Редактировать", command=self.edit_order).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Удалить", command=self.delete_order).pack(side=tk.LEFT, padx=(0, 5))

        # Фильтры
        filter_frame = ttk.LabelFrame(toolbar, text="Фильтры")
        filter_frame.pack(side=tk.RIGHT, padx=(20, 0))

        ttk.Label(filter_frame, text="Клиент:").pack(side=tk.LEFT)
        self.customer_filter = ttk.Combobox(filter_frame, state="readonly", width=20)
        self.customer_filter.pack(side=tk.LEFT, padx=(5, 10))
        self.customer_filter.bind('<<ComboboxSelected>>', self.apply_filters)

        ttk.Label(filter_frame, text="Статус:").pack(side=tk.LEFT)
        self.status_filter = ttk.Combobox(filter_frame, state="readonly", width=15,
                                        values=["Все", "pending", "processing", "completed", "cancelled"])
        self.status_filter.set("Все")
        self.status_filter.pack(side=tk.LEFT, padx=(5, 0))
        self.status_filter.bind('<<ComboboxSelected>>', self.apply_filters)

        # Таблица заказов
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "customer", "date", "total", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("id", text="ID", command=lambda: self.sort_by_column("id"))
        self.tree.heading("customer", text="Клиент", command=lambda: self.sort_by_column("customer"))
        self.tree.heading("date", text="Дата", command=lambda: self.sort_by_column("date"))
        self.tree.heading("total", text="Сумма", command=lambda: self.sort_by_column("total"))
        self.tree.heading("status", text="Статус", command=lambda: self.sort_by_column("status"))

        self.tree.column("id", width=60)
        self.tree.column("customer", width=200)
        self.tree.column("date", width=100)
        self.tree.column("total", width=100)
        self.tree.column("status", width=100)

        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Привязка двойного щелчка для редактирования
        self.tree.bind('<Double-1>', lambda event: self.edit_order())

    def load_orders(self) -> None:
        """Загрузить список заказов."""
        try:
            self.orders = self.db_manager.get_all_orders()
            self.load_customers_for_filter()
            self.filtered_orders = self.orders.copy()
            self.refresh_table()
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки заказов: {str(e)}")

    def load_customers_for_filter(self) -> None:
        """Загрузить клиентов для фильтра."""
        try:
            customers = self.db_manager.get_all_customers()
            customer_values = ["Все"] + [f"{c.id}: {c.name}" for c in customers]
            self.customer_filter['values'] = customer_values
            self.customer_filter.set("Все")
        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки клиентов: {str(e)}")

    def refresh_table(self) -> None:
        """Обновить таблицу заказов."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for order in self.filtered_orders:
            # Получаем имя клиента
            customer_name = "Неизвестен"
            for customer in self.db_manager.get_all_customers():
                if customer.id == order.customer_id:
                    customer_name = customer.name
                    break

            self.tree.insert("", tk.END, values=(
                order.id,
                customer_name,
                order.order_date.strftime("%Y-%m-%d"),
                f"{order.total_amount:.2f}",
                order.status
            ))

    def apply_filters(self, event=None) -> None:
        """Применить фильтры к списку заказов."""
        self.filtered_orders = self.orders.copy()

        # Фильтр по клиенту
        customer_filter = self.customer_filter.get()
        if customer_filter != "Все":
            try:
                customer_id = int(customer_filter.split(':')[0])
                self.filtered_orders = [o for o in self.filtered_orders if o.customer_id == customer_id]
            except (ValueError, IndexError):
                pass

        # Фильтр по статусу
        status_filter = self.status_filter.get()
        if status_filter != "Все":
            self.filtered_orders = [o for o in self.filtered_orders if o.status == status_filter]

        self.refresh_table()

    def sort_by_column(self, column: str) -> None:
        """Сортировать по столбцу."""
        reverse = getattr(self, '_sort_reverse', False)
        self._sort_reverse = not reverse

        if column == "id":
            self.filtered_orders.sort(key=lambda x: x.id, reverse=reverse)
        elif column == "customer":
            customers = {c.id: c.name for c in self.db_manager.get_all_customers()}
            self.filtered_orders.sort(key=lambda x: customers.get(x.customer_id, ""), reverse=reverse)
        elif column == "date":
            self.filtered_orders.sort(key=lambda x: x.order_date, reverse=reverse)
        elif column == "total":
            self.filtered_orders.sort(key=lambda x: x.total_amount, reverse=reverse)
        elif column == "status":
            self.filtered_orders.sort(key=lambda x: x.status, reverse=reverse)

        self.refresh_table()

    def create_order(self) -> None:
        """Создать новый заказ."""
        form = OrderFormWindow(self, self.db_manager)
        form.transient(self)
        form.grab_set()
        self.wait_window(form)
        self.load_orders()

    def edit_order(self) -> None:
        """Редактировать выбранный заказ."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите заказ для редактирования")
            return

        item = self.tree.item(selection[0])
        order_id = item['values'][0]

        try:
            order = self.db_manager.get_order(order_id)
            if order:
                form = OrderFormWindow(self, self.db_manager, order)
                form.transient(self)
                form.grab_set()
                self.wait_window(form)
                self.load_orders()
        except Exception as e:
            utils.show_error(self, f"Ошибка получения заказа: {str(e)}")

    def delete_order(self) -> None:
        """Удалить выбранный заказ."""
        selection = self.tree.selection()
        if not selection:
            utils.show_warning(self, "Выберите заказ для удаления")
            return

        if not utils.show_question(self, "Удалить заказ? Это действие нельзя отменить."):
            return

        item = self.tree.item(selection[0])
        order_id = item['values'][0]

        try:
            self.db_manager.delete_order(order_id)
            utils.show_info(self, "Заказ удален")
            self.load_orders()
        except Exception as e:
            utils.show_error(self, f"Ошибка удаления заказа: {str(e)}")

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()
