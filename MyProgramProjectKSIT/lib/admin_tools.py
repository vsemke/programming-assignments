"""
Модуль для инструментов администрирования системы заказов.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
from datetime import datetime
from lib import utils
from models import Customer, Product, Order


class AdminToolsManager:
    """Класс для управления инструментами администрирования."""

    def __init__(self, db_manager):
        """
        Инициализация менеджера инструментов администрирования.

        Parameters
        ----------
        db_manager : DatabaseManager
            Менеджер базы данных
        """
        self.db_manager = db_manager

    def show_admin_panel(self, parent) -> 'AdminPanel':
        """
        Показать панель администрирования.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет

        Returns
        -------
        AdminPanel
            Созданная панель администрирования
        """
        return AdminPanel(parent, self.db_manager)

    def export_data(self, data_type: str, filename: str) -> bool:
        """
        Экспортировать данные в файл.

        Parameters
        ----------
        data_type : str
            Тип данных для экспорта (customers/products/orders)
        filename : str
            Путь к файлу для экспорта

        Returns
        -------
        bool
            True если экспорт успешен
        """
        try:
            if data_type == 'customers':
                data = self.db_manager.get_all_customers()
                fieldnames = ['id', 'name', 'email', 'phone', 'address']
            elif data_type == 'products':
                data = self.db_manager.get_all_products()
                fieldnames = ['id', 'name', 'price', 'description']
            elif data_type == 'orders':
                data = self.db_manager.get_all_orders()
                fieldnames = ['id', 'customer_id', 'order_date', 'total_amount', 'status']
            else:
                utils.show_error(None, "Неверный тип данных для экспорта")
                return False

            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    if data_type == 'customers':
                        writer.writerow({
                            'id': item.id,
                            'name': item.name,
                            'email': item.email,
                            'phone': item.phone,
                            'address': item.address or ''
                        })
                    elif data_type == 'products':
                        writer.writerow({
                            'id': item.id,
                            'name': item.name,
                            'price': item.price,
                            'description': item.description or ''
                        })
                    elif data_type == 'orders':
                        writer.writerow({
                            'id': item.id,
                            'customer_id': item.customer_id,
                            'order_date': item.order_date.strftime('%Y-%m-%d'),
                            'total_amount': item.total_amount,
                            'status': item.status
                        })

            return True
        except Exception as e:
            utils.show_error(None, f"Ошибка экспорта данных: {str(e)}")
            return False

    def import_data(self, data_type: str, filename: str) -> int:
        """
        Импортировать данные из файла.

        Parameters
        ----------
        data_type : str
            Тип данных для импорта (customers/products)
        filename : str
            Путь к файлу для импорта

        Returns
        -------
        int
            Количество импортированных записей
        """
        count = 0
        try:
            with open(filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    try:
                        if data_type == 'customers':
                            # Проверяем, существует ли клиент с таким email
                            existing = None
                            for customer in self.db_manager.get_all_customers():
                                if customer.email == row['email']:
                                    existing = customer
                                    break
                            
                            if existing:
                                # Обновляем существующего клиента
                                existing.name = row['name']
                                existing.phone = row['phone']
                                existing.address = row.get('address', '')
                                self.db_manager.update_customer(existing)
                            else:
                                # Создаем нового клиента
                                new_customer = Customer(
                                    customer_id=0,
                                    name=row['name'],
                                    email=row['email'],
                                    phone=row['phone'],
                                    address=row.get('address', '')
                                )
                                self.db_manager.add_customer(new_customer)
                            
                            count += 1
                            
                        elif data_type == 'products':
                            # Аналогично для товаров
                            existing = None
                            for product in self.db_manager.get_all_products():
                                if product.name == row['name']:
                                    existing = product
                                    break
                            
                            if existing:
                                existing.price = float(row['price'])
                                existing.description = row.get('description', '')
                                self.db_manager.update_product(existing)
                            else:
                                new_product = Product(
                                    id=0,
                                    name=row['name'],
                                    price=float(row['price']),
                                    description=row.get('description', '')
                                )
                                self.db_manager.add_product(new_product)
                            
                            count += 1
                            
                    except Exception as e:
                        utils.show_warning(None, f"Ошибка импорта строки: {str(e)}")
                        continue

            return count
        except Exception as e:
            utils.show_error(None, f"Ошибка импорта данных: {str(e)}")
            return 0

    def backup_database(self, filename: str) -> bool:
        """
        Создать резервную копию базы данных.

        Parameters
        ----------
        filename : str
            Путь к файлу резервной копии

        Returns
        -------
        bool
            True если резервное копирование успешно
        """
        try:
            # Экспортируем все данные в JSON
            backup_data = {
                'customers': [],
                'products': [],
                'orders': []
            }

            # Получаем всех клиентов
            for customer in self.db_manager.get_all_customers():
                backup_data['customers'].append({
                    'id': customer.id,
                    'name': customer.name,
                    'email': customer.email,
                    'phone': customer.phone,
                    'address': customer.address
                })

            # Получаем все товары
            for product in self.db_manager.get_all_products():
                backup_data['products'].append({
                    'id': product.id,
                    'name': product.name,
                    'price': product.price,
                    'description': product.description
                })

            # Получаем все заказы
            for order in self.db_manager.get_all_orders():
                backup_data['orders'].append({
                    'id': order.id,
                    'customer_id': order.customer_id,
                    'order_date': order.order_date.strftime('%Y-%m-%d'),
                    'total_amount': order.total_amount,
                    'status': order.status
                })

            # Сохраняем в файл
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)

            return True
        except Exception as e:
            utils.show_error(None, f"Ошибка создания резервной копии: {str(e)}")
            return False

    def restore_database(self, filename: str) -> bool:
        """
        Восстановить базу данных из резервной копии.

        Parameters
        ----------
        filename : str
            Путь к файлу резервной копии

        Returns
        -------
        bool
            True если восстановление успешно
        """
        try:
            # Загружаем данные из файла
            with open(filename, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)

            # Очищаем существующие данные
            if utils.show_question(None, "Восстановить базу данных? Все текущие данные будут потеряны!"):
                # Удаляем все данные
                for order in self.db_manager.get_all_orders():
                    self.db_manager.delete_order(order.id)
                for product in self.db_manager.get_all_products():
                    self.db_manager.delete_product(product.id)
                for customer in self.db_manager.get_all_customers():
                    self.db_manager.delete_customer(customer.id)

                # Восстанавливаем клиентов
                for customer_data in backup_data.get('customers', []):
                    customer = Customer(
                        customer_id=int(customer_data['id']) if customer_data['id'] else None,
                        name=customer_data['name'],
                        email=customer_data['email'],
                        phone=customer_data['phone'],
                        address=customer_data.get('address', '')
                    )
                    self.db_manager.add_customer(customer)

                # Восстанавливаем товары
                for product_data in backup_data.get('products', []):
                    product = Product(
                        product_id=int(product_data['id']) if product_data['id'] else None,
                        name=product_data['name'],
                        price=float(product_data['price']),
                        description=product_data.get('description', '')
                    )
                    self.db_manager.add_product(product)

                # Восстанавливаем заказы
                for order_data in backup_data.get('orders', []):
                    order = Order(
                        customer_id=int(order_data['customer_id']),
                        order_id=int(order_data['id']) if order_data['id'] else None,
                        status=order_data['status']
                    )
                    self.db_manager.add_order(order)

                utils.show_info(None, "База данных восстановлена")
                return True

        except Exception as e:
            utils.show_error(None, f"Ошибка восстановления базы данных: {str(e)}")
            return False


class AdminPanel(tk.Toplevel):
    """
    Панель администрирования системы.
    """

    def __init__(self, parent, db_manager):
        """
        Инициализация панели администрирования.
        """
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("Администрирование")
        self.geometry("600x500")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.admin_manager = AdminToolsManager(db_manager)
        self.create_widgets()

    def create_widgets(self) -> None:
        """Создать виджеты панели администрирования."""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Инструменты администрирования", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))

        # Кнопки экспорта/импорта
        data_frame = ttk.LabelFrame(main_frame, text="Работа с данными", padding="10")
        data_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Button(data_frame, text="Экспорт клиентов (CSV)", 
                  command=self.export_customers).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(data_frame, text="Экспорт товаров (CSV)", 
                  command=self.export_products).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(data_frame, text="Экспорт заказов (CSV)", 
                  command=self.export_orders).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(data_frame, text="Импорт клиентов (CSV)", 
                  command=self.import_customers).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(data_frame, text="Импорт товаров (CSV)", 
                  command=self.import_products).pack(fill=tk.X, pady=(15, 5))

        # Резервное копирование
        backup_frame = ttk.LabelFrame(main_frame, text="Резервное копирование", padding="10")
        backup_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Button(backup_frame, text="Создать резервную копию", 
                  command=self.create_backup).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(backup_frame, text="Восстановить из резервной копии", 
                  command=self.restore_backup).pack(fill=tk.X, pady=(0, 5))

        # Информация о системе
        info_frame = ttk.LabelFrame(main_frame, text="Информация о системе", padding="10")
        info_frame.pack(fill=tk.X)

        # Получаем статистику
        try:
            customers_count = len(self.db_manager.get_all_customers())
            products_count = len(self.db_manager.get_all_products())
            orders_count = len(self.db_manager.get_all_orders())
            
            info_text = f"""
Количество клиентов: {customers_count}
Количество товаров: {products_count}
Количество заказов: {orders_count}
            """
            
            info_label = tk.Text(info_frame, height=4, wrap=tk.WORD)
            info_label.insert('1.0', info_text.strip())
            info_label.config(state=tk.DISABLED)
            info_label.pack(fill=tk.X)
            
        except Exception as e:
            utils.show_error(self, f"Ошибка получения статистики: {str(e)}")

    def export_customers(self) -> None:
        """Экспортировать клиентов в CSV."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Экспорт клиентов"
        )
        if filename:
            if self.admin_manager.export_data('customers', filename):
                utils.show_info(self, f"Клиенты экспортированы в {filename}")

    def export_products(self) -> None:
        """Экспортировать товары в CSV."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Экспорт товаров"
        )
        if filename:
            if self.admin_manager.export_data('products', filename):
                utils.show_info(self, f"Товары экспортированы в {filename}")

    def export_orders(self) -> None:
        """Экспортировать заказы в CSV."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Экспорт заказов"
        )
        if filename:
            if self.admin_manager.export_data('orders', filename):
                utils.show_info(self, f"Заказы экспортированы в {filename}")

    def import_customers(self) -> None:
        """Импортировать клиентов из CSV."""
        filename = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv")],
            title="Импорт клиентов"
        )
        if filename:
            count = self.admin_manager.import_data('customers', filename)
            if count > 0:
                utils.show_info(self, f"Импортировано {count} клиентов")

    def import_products(self) -> None:
        """Импортировать товары из CSV."""
        filename = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv")],
            title="Импорт товаров"
        )
        if filename:
            count = self.admin_manager.import_data('products', filename)
            if count > 0:
                utils.show_info(self, f"Импортировано {count} товаров")

    def create_backup(self) -> None:
        """Создать резервную копию базы данных."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            title="Создать резервную копию"
        )
        if filename:
            if self.admin_manager.backup_database(filename):
                utils.show_info(self, f"Резервная копия создана: {filename}")

    def restore_backup(self) -> None:
        """Восстановить базу данных из резервной копии."""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json")],
            title="Восстановить из резервной копии"
        )
        if filename:
            if self.admin_manager.restore_database(filename):
                # Обновляем интерфейс после восстановления
                self.destroy()
                # Можно добавить обновление главного окна

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()
