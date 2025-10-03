# db.py
# Операции с базой данных SQLite с fallback на CSV/JSON

import sqlite3
import json
import csv
import os
import re
from datetime import datetime
from typing import List, Dict, Any, Optional, Union

from models import Customer, Product, Order, DiscountOrder, Entity


class DatabaseManager:
    """
    Менеджер базы данных с поддержкой SQLite и fallback на CSV/JSON.
    
    Предоставляет CRUD операции для клиентов, товаров и заказов
    с автоматическим переключением на файловое хранение при недоступности SQLite.
    
    Attributes
    ----------
    db_path : str
        Путь к файлу базы данных SQLite
    fallback_mode : bool
        Флаг использования fallback режима
    data_dir : str
        Директория для хранения файлов данных
    """
    
    def __init__(self, db_path: str = "data/database.db", data_dir: str = "data"):
        """
        Инициализация менеджера базы данных.
        
        Parameters
        ----------
        db_path : str, optional
            Путь к файлу базы данных (по умолчанию "data/database.db")
        data_dir : str, optional
            Директория для хранения файлов данных (по умолчанию "data")
        """
        self.db_path = db_path
        self.data_dir = data_dir
        self.fallback_mode = False
        self._conn = None
        
        # Создаем директорию для данных если не существует
        os.makedirs(data_dir, exist_ok=True)
        
        # Пытаемся инициализировать SQLite
        try:
            self._init_sqlite()
        except Exception as e:
            print(f"SQLite недоступен, переключаемся на fallback режим: {e}")
            self.fallback_mode = True
    
    @property
    def conn(self):
        """Возвращает активное соединение с базой данных."""
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
        return self._conn
    
    @property
    def cursor(self):
        """Возвращает курсор для выполнения SQL-запросов."""
        return self.conn.cursor()
    
    def close(self):
        """Закрывает соединение с базой данных, если оно открыто."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
    
    def __del__(self):
        """Деструктор, закрывающий соединение с базой данных."""
        self.close()
    
    def check_database_initialized(self) -> bool:
        """
        Проверяет, инициализирована ли база данных.
        
        Returns
        -------
        bool
            True если база данных инициализирована, иначе False
        """
        try:
            cursor = self.conn.cursor()
            # Проверяем существование всех необходимых таблиц
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name IN ('customers', 'products', 'orders', 'order_products')
            """)
            tables = cursor.fetchall()
            return len(tables) == 4  # Должны быть все 4 таблицы
        except sqlite3.Error:
            return False
        finally:
            if 'cursor' in locals():
                cursor.close()
    
    def _init_sqlite(self) -> None:
        """
        Инициализация SQLite базы данных.
        
        Создает таблицы для клиентов, товаров и заказов.
        
        Raises
        ------
        sqlite3.Error
            При ошибках создания базы данных
        """
        try:
            cursor = self.conn.cursor()
            
            # Создание таблицы клиентов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT NOT NULL,
                    address TEXT DEFAULT ''
                )
            ''')
            
            # Создание таблицы товаров
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL CHECK(price >= 0),
                    description TEXT DEFAULT ''
                )
            ''')
            
            # Создание таблицы заказов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY,
                    customer_id INTEGER NOT NULL,
                    order_date TEXT NOT NULL,
                    total_amount REAL NOT NULL,
                    status TEXT DEFAULT 'pending',
                    FOREIGN KEY (customer_id) REFERENCES customers(id)
                )
            ''')
            
            # Создание таблицы товаров в заказе
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_products (
                    order_id INTEGER,
                    product_id INTEGER,
                    PRIMARY KEY (order_id, product_id),
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            ''')
            
            # Создание индексов для ускорения поиска
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_orders_customer_id 
                ON orders(customer_id)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_order_products_order_id 
                ON order_products(order_id)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_order_products_product_id 
                ON order_products(product_id)
            ''')
            
            self.conn.commit()
            
        except sqlite3.Error as e:
            self.conn.rollback()
            print(f"Ошибка при инициализации базы данных: {e}")
            raise
    
    def _validate_email(self, email: str) -> bool:
        """
        Валидация email адреса с использованием регулярных выражений.
        
        Parameters
        ----------
        email : str
            Email адрес для валидации
            
        Returns
        -------
        bool
            True если email корректен, False иначе
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _validate_phone(self, phone: str) -> bool:
        """
        Валидация номера телефона с использованием регулярных выражений.
        
        Parameters
        ----------
        phone : str
            Номер телефона для валидации
            
        Returns
        -------
        bool
            True если номер корректен, False иначе
        """
        cleaned_phone = re.sub(r'[^\d+\-\(\)\s]', '', phone.strip())
        pattern = r'^[\+]?[0-9\s\-\(\)]{7,20}$'
        return bool(re.match(pattern, cleaned_phone))
    
    # ==================== CUSTOMER OPERATIONS ====================
    
    def add_customer(self, customer: Customer) -> bool:
        """
        Добавить клиента в базу данных.
        
        Parameters
        ----------
        customer : Customer
            Объект клиента для добавления
            
        Returns
        -------
        bool
            True если клиент успешно добавлен, False иначе
            
        Raises
        ------
        ValueError
            При некорректных данных клиента
        """
        try:
            # Валидация данных
            if not self._validate_email(customer.email):
                raise ValueError("Некорректный формат email адреса")
            
            if not self._validate_phone(customer.phone):
                raise ValueError("Некорректный формат номера телефона")
            
            if self.fallback_mode:
                return self._add_customer_fallback(customer)
            else:
                return self._add_customer_sqlite(customer)
                
        except Exception as e:
            print(f"Ошибка добавления клиента: {e}")
            return False
    
    def _add_customer_sqlite(self, customer: Customer) -> bool:
        """Добавить клиента в SQLite базу данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO customers (name, email, phone, address)
                    VALUES (?, ?, ?, ?)
                ''', (customer.name, customer.email, 
                      customer.phone, customer.address))
                conn.commit()
                return True
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                print(f"Клиент с email {customer.email} уже существует")
            else:
                print(f"Ошибка целостности данных: {e}")
            return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite: {e}")
            return False
    
    def _add_customer_fallback(self, customer: Customer) -> bool:
        """Добавить клиента в fallback хранилище."""
        try:
            customers_file = os.path.join(self.data_dir, "customers.json")
            
            # Загружаем существующих клиентов
            customers = self._load_json_file(customers_file, [])
            
            # Проверяем на дубликаты
            for existing in customers:
                if existing.get('email') == customer.email:
                    print(f"Клиент с email {customer.email} уже существует")
                    return False
            
            # Генерируем новый ID
            max_id = max([c.get('id', 0) for c in customers], default=0)
            customer_dict = customer.to_dict()
            customer_dict['id'] = max_id + 1
            
            # Добавляем нового клиента
            customers.append(customer_dict)
            
            # Сохраняем
            return self._save_json_file(customers_file, customers)
            
        except Exception as e:
            print(f"Ошибка fallback добавления клиента: {e}")
            return False
    
    def get_customer(self, customer_id: int) -> Optional[Customer]:
        """
        Получить клиента по ID.
        
        Parameters
        ----------
        customer_id : int
            ID клиента
            
        Returns
        -------
        Optional[Customer]
            Объект клиента или None если не найден
        """
        try:
            if self.fallback_mode:
                return self._get_customer_fallback(customer_id)
            else:
                return self._get_customer_sqlite(customer_id)
        except Exception as e:
            print(f"Ошибка получения клиента: {e}")
            return None
    
    def _get_customer_sqlite(self, customer_id: int) -> Optional[Customer]:
        """Получить клиента из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, name, email, phone, address
                    FROM customers WHERE id = ?
                ''', (customer_id,))
                
                row = cursor.fetchone()
                if row:
                    return Customer(
                        customer_id=row[0],
                        name=row[1],
                        email=row[2],
                        phone=row[3],
                        address=row[4]
                    )
                return None
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении клиента: {e}")
            return None
    
    def _get_customer_fallback(self, customer_id: int) -> Optional[Customer]:
        """Получить клиента из fallback хранилища."""
        try:
            customers_file = os.path.join(self.data_dir, "customers.json")
            customers = self._load_json_file(customers_file, [])
            
            for customer_data in customers:
                if customer_data.get('id') == customer_id:
                    return Customer(
                        customer_id=customer_data['id'],
                        name=customer_data['name'],
                        email=customer_data['email'],
                        phone=customer_data['phone'],
                        address=customer_data.get('address', '')
                    )
            return None
        except Exception as e:
            print(f"Ошибка fallback получения клиента: {e}")
            return None
    
    def get_all_customers(self) -> List[Customer]:
        """
        Получить всех клиентов.
        
        Returns
        -------
        List[Customer]
            Список всех клиентов
        """
        try:
            if self.fallback_mode:
                return self._get_all_customers_fallback()
            else:
                return self._get_all_customers_sqlite()
        except Exception as e:
            print(f"Ошибка получения всех клиентов: {e}")
            return []
    
    def _get_all_customers_sqlite(self) -> List[Customer]:
        """Получить всех клиентов из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, name, email, phone, address
                    FROM customers ORDER BY id
                ''')
                
                customers = []
                for row in cursor.fetchall():
                    customers.append(Customer(
                        customer_id=row[0],
                        name=row[1],
                        email=row[2],
                        phone=row[3],
                        address=row[4]
                    ))
                return customers
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении всех клиентов: {e}")
            return []
    
    def _get_all_customers_fallback(self) -> List[Customer]:
        """Получить всех клиентов из fallback хранилища."""
        try:
            customers_file = os.path.join(self.data_dir, "customers.json")
            customers_data = self._load_json_file(customers_file, [])
            
            customers = []
            for customer_data in customers_data:
                customers.append(Customer(
                    customer_id=customer_data['id'],
                    name=customer_data['name'],
                    email=customer_data['email'],
                    phone=customer_data['phone'],
                    address=customer_data.get('address', '')
                ))
            return customers
        except Exception as e:
            print(f"Ошибка fallback получения всех клиентов: {e}")
            return []
    
    def update_customer(self, customer: Customer) -> bool:
        """
        Обновить данные клиента.
        
        Parameters
        ----------
        customer : Customer
            Объект клиента с обновленными данными
            
        Returns
        -------
        bool
            True если клиент успешно обновлен, False иначе
        """
        try:
            # Валидация данных
            if not self._validate_email(customer.email):
                raise ValueError("Некорректный формат email адреса")
            
            if not self._validate_phone(customer.phone):
                raise ValueError("Некорректный формат номера телефона")
            
            if self.fallback_mode:
                return self._update_customer_fallback(customer)
            else:
                return self._update_customer_sqlite(customer)
                
        except Exception as e:
            print(f"Ошибка обновления клиента: {e}")
            return False
    
    def _update_customer_sqlite(self, customer: Customer) -> bool:
        """Обновить клиента в SQLite базе данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE customers 
                    SET name = ?, email = ?, phone = ?, address = ?
                    WHERE id = ?
                ''', (customer.name, customer.email, customer.phone, 
                      customer.address, customer.id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True
                return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при обновлении клиента: {e}")
            return False
    
    def _update_customer_fallback(self, customer: Customer) -> bool:
        """Обновить клиента в fallback хранилище."""
        try:
            customers_file = os.path.join(self.data_dir, "customers.json")
            customers = self._load_json_file(customers_file, [])
            
            for i, existing in enumerate(customers):
                if existing.get('id') == customer.id:
                    customers[i] = customer.to_dict()
                    return self._save_json_file(customers_file, customers)
            return False
        except Exception as e:
            print(f"Ошибка fallback обновления клиента: {e}")
            return False
    
    def delete_customer(self, customer_id: int) -> bool:
        """
        Удалить клиента по ID.
        
        Parameters
        ----------
        customer_id : int
            ID клиента для удаления
            
        Returns
        -------
        bool
            True если клиент успешно удален, False иначе
        """
        try:
            if self.fallback_mode:
                return self._delete_customer_fallback(customer_id)
            else:
                return self._delete_customer_sqlite(customer_id)
        except Exception as e:
            print(f"Ошибка удаления клиента: {e}")
            return False
    
    def _delete_customer_sqlite(self, customer_id: int) -> bool:
        """Удалить клиента из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM customers WHERE id = ?', (customer_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True
                return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при удалении клиента: {e}")
            return False
    
    def _delete_customer_fallback(self, customer_id: int) -> bool:
        """Удалить клиента из fallback хранилища."""
        try:
            customers_file = os.path.join(self.data_dir, "customers.json")
            customers = self._load_json_file(customers_file, [])
            
            original_count = len(customers)
            customers = [c for c in customers if c.get('id') != customer_id]
            
            if len(customers) < original_count:
                return self._save_json_file(customers_file, customers)
            return False
        except Exception as e:
            print(f"Ошибка fallback удаления клиента: {e}")
            return False
    
    # ==================== PRODUCT OPERATIONS ====================
    
    def add_product(self, product: Product) -> bool:
        """
        Добавить товар в базу данных.
        
        Parameters
        ----------
        product : Product
            Объект товара для добавления
            
        Returns
        -------
        bool
            True если товар успешно добавлен, False иначе
        """
        try:
            if self.fallback_mode:
                return self._add_product_fallback(product)
            else:
                return self._add_product_sqlite(product)
        except Exception as e:
            print(f"Ошибка добавления товара: {e}")
            return False
    
    def _add_product_sqlite(self, product: Product) -> bool:
        """Добавить товар в SQLite базу данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO products (name, price, description)
                    VALUES (?, ?, ?)
                ''', (product.name, product.price, product.description))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при добавлении товара: {e}")
            return False
    
    def _add_product_fallback(self, product: Product) -> bool:
        """Добавить товар в fallback хранилище."""
        try:
            products_file = os.path.join(self.data_dir, "products.json")
            products = self._load_json_file(products_file, [])
            
            # Генерируем новый ID
            max_id = max([p.get('id', 0) for p in products], default=0)
            product_dict = product.to_dict()
            product_dict['id'] = max_id + 1
            
            products.append(product_dict)
            return self._save_json_file(products_file, products)
        except Exception as e:
            print(f"Ошибка fallback добавления товара: {e}")
            return False
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """
        Получить товар по ID.
        
        Parameters
        ----------
        product_id : int
            ID товара
            
        Returns
        -------
        Optional[Product]
            Объект товара или None если не найден
        """
        try:
            if self.fallback_mode:
                return self._get_product_fallback(product_id)
            else:
                return self._get_product_sqlite(product_id)
        except Exception as e:
            print(f"Ошибка получения товара: {e}")
            return None
    
    def _get_product_sqlite(self, product_id: int) -> Optional[Product]:
        """Получить товар из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, name, price, description
                    FROM products WHERE id = ?
                ''', (product_id,))
                
                row = cursor.fetchone()
                if row:
                    return Product(
                        product_id=row[0],
                        name=row[1],
                        price=row[2],
                        description=row[3]
                    )
                return None
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении товара: {e}")
            return None
    
    def _get_product_fallback(self, product_id: int) -> Optional[Product]:
        """Получить товар из fallback хранилища."""
        try:
            products_file = os.path.join(self.data_dir, "products.json")
            products = self._load_json_file(products_file, [])
            
            for product_data in products:
                if product_data.get('id') == product_id:
                    return Product(
                        product_id=product_data['id'],
                        name=product_data['name'],
                        price=product_data['price'],
                        description=product_data.get('description', '')
                    )
            return None
        except Exception as e:
            print(f"Ошибка fallback получения товара: {e}")
            return None
    
    def get_all_products(self) -> List[Product]:
        """
        Получить все товары.
        
        Returns
        -------
        List[Product]
            Список всех товаров
        """
        try:
            if self.fallback_mode:
                return self._get_all_products_fallback()
            else:
                return self._get_all_products_sqlite()
        except Exception as e:
            print(f"Ошибка получения всех товаров: {e}")
            return []
    
    def _get_all_products_sqlite(self) -> List[Product]:
        """Получить все товары из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, name, price, description
                    FROM products ORDER BY id
                ''')
                
                products = []
                for row in cursor.fetchall():
                    products.append(Product(
                        product_id=row[0],
                        name=row[1],
                        price=row[2],
                        description=row[3]
                    ))
                return products
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении всех товаров: {e}")
            return []
    
    def _get_all_products_fallback(self) -> List[Product]:
        """Получить все товары из fallback хранилища."""
        try:
            products_file = os.path.join(self.data_dir, "products.json")
            products_data = self._load_json_file(products_file, [])
            
            products = []
            for product_data in products_data:
                products.append(Product(
                    product_id=product_data['id'],
                    name=product_data['name'],
                    price=product_data['price'],
                    description=product_data.get('description', '')
                ))
            return products
        except Exception as e:
            print(f"Ошибка fallback получения всех товаров: {e}")
            return []
    
    def update_product(self, product: Product) -> bool:
        """
        Обновить данные товара.
        
        Parameters
        ----------
        product : Product
            Объект товара с обновленными данными
            
        Returns
        -------
        bool
            True если товар успешно обновлен, False иначе
        """
        try:
            if self.fallback_mode:
                return self._update_product_fallback(product)
            else:
                return self._update_product_sqlite(product)
        except Exception as e:
            print(f"Ошибка обновления товара: {e}")
            return False
    
    def _update_product_sqlite(self, product: Product) -> bool:
        """Обновить товар в SQLite базе данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE products 
                    SET name = ?, price = ?, description = ?
                    WHERE id = ?
                ''', (product.name, product.price, product.description, product.id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True
                return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при обновлении товара: {e}")
            return False
    
    def _update_product_fallback(self, product: Product) -> bool:
        """Обновить товар в fallback хранилище."""
        try:
            products_file = os.path.join(self.data_dir, "products.json")
            products = self._load_json_file(products_file, [])
            
            for i, existing in enumerate(products):
                if existing.get('id') == product.id:
                    products[i] = product.to_dict()
                    return self._save_json_file(products_file, products)
            return False
        except Exception as e:
            print(f"Ошибка fallback обновления товара: {e}")
            return False
    
    def delete_product(self, product_id: int) -> bool:
        """
        Удалить товар по ID.
        
        Parameters
        ----------
        product_id : int
            ID товара для удаления
            
        Returns
        -------
        bool
            True если товар успешно удален, False иначе
        """
        try:
            if self.fallback_mode:
                return self._delete_product_fallback(product_id)
            else:
                return self._delete_product_sqlite(product_id)
        except Exception as e:
            print(f"Ошибка удаления товара: {e}")
            return False
    
    def _delete_product_sqlite(self, product_id: int) -> bool:
        """Удалить товар из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True
                return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при удалении товара: {e}")
            return False
    
    def _delete_product_fallback(self, product_id: int) -> bool:
        """Удалить товар из fallback хранилища."""
        try:
            products_file = os.path.join(self.data_dir, "products.json")
            products = self._load_json_file(products_file, [])
            
            original_count = len(products)
            products = [p for p in products if p.get('id') != product_id]
            
            if len(products) < original_count:
                return self._save_json_file(products_file, products)
            return False
        except Exception as e:
            print(f"Ошибка fallback удаления товара: {e}")
            return False
    
    # ==================== ORDER OPERATIONS ====================
    
    def add_order(self, order: Union[Order, DiscountOrder]) -> Optional[int]:
        """
        Добавить заказ в базу данных.
        
        Parameters
        ----------
        order : Union[Order, DiscountOrder]
            Объект заказа для добавления
            
        Returns
        -------
        Optional[int]
            ID созданного заказа или None при ошибке
        """
        try:
            if self.fallback_mode:
                return self._add_order_fallback(order)
            else:
                return self._add_order_sqlite(order)
        except Exception as e:
            print(f"Ошибка добавления заказа: {e}")
            return None
    
    def _add_order_sqlite(self, order: Union[Order, DiscountOrder]) -> Optional[int]:
        """Добавить заказ в SQLite базу данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Добавляем заказ
                discount_percent = getattr(order, 'discount_percent', 0.0)
                cursor.execute('''
                    INSERT INTO orders (customer_id, order_date, total_amount)
                    VALUES (?, ?, ?)
                ''', (order.customer_id, order.date.isoformat(), 
                      order.total_cost))
                
                # Получаем ID только что вставленного заказа
                order_id = cursor.lastrowid
                
                # Добавляем связи заказ-товар
                for product in order.products:
                    cursor.execute('''
                        INSERT INTO order_products (order_id, product_id)
                        VALUES (?, ?)
                    ''', (order_id, product.id))
                
                conn.commit()
                return order_id
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при добавлении заказа: {e}")
            return None
    
    def _add_order_fallback(self, order: Union[Order, DiscountOrder]) -> Optional[int]:
        """Добавить заказ в fallback хранилище."""
        try:
            orders_file = os.path.join(self.data_dir, "orders.json")
            orders = self._load_json_file(orders_file, [])
            
            # Генерируем новый ID
            max_id = max([o.get('id', 0) for o in orders], default=0)
            order_dict = order.to_dict()
            order_dict['id'] = max_id + 1
            
            orders.append(order_dict)
            if self._save_json_file(orders_file, orders):
                return order_dict['id']
            return None
        except Exception as e:
            print(f"Ошибка fallback добавления заказа: {e}")
            return None
    
    def get_order(self, order_id: int) -> Optional[Union[Order, DiscountOrder]]:
        """
        Получить заказ по ID.
        
        Parameters
        ----------
        order_id : int
            ID заказа
            
        Returns
        -------
        Optional[Union[Order, DiscountOrder]]
            Объект заказа или None если не найден
        """
        try:
            if self.fallback_mode:
                return self._get_order_fallback(order_id)
            else:
                return self._get_order_sqlite(order_id)
        except Exception as e:
            print(f"Ошибка получения заказа: {e}")
            return None
    
    def _get_order_sqlite(self, order_id: int) -> Optional[Union[Order, DiscountOrder]]:
        """Получить заказ из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Получаем данные заказа
                cursor.execute('''
                    SELECT id, customer_id, order_date, total_amount, status
                    FROM orders WHERE id = ?
                ''', (order_id,))
                
                row = cursor.fetchone()
                if not row:
                    return None
                
                # Получаем товары заказа
                cursor.execute('''
                    SELECT p.id, p.name, p.price, p.description
                    FROM products p
                    JOIN order_products op ON p.id = op.product_id
                    WHERE op.order_id = ?
                ''', (order_id,))
                
                products = []
                for product_row in cursor.fetchall():
                    products.append(Product(
                        product_id=product_row[0],
                        name=product_row[1],
                        price=product_row[2],
                        description=product_row[3]
                    ))
                
                # Создаем объект заказа
                order = Order(
                    customer_id=row[1],
                    products=products,
                    order_id=row[0]
                )
                
                # Устанавливаем дату
                order._date = datetime.fromisoformat(row[2])
                return order
                
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении заказа: {e}")
            return None
    
    def _get_order_fallback(self, order_id: int) -> Optional[Union[Order, DiscountOrder]]:
        """Получить заказ из fallback хранилища."""
        try:
            orders_file = os.path.join(self.data_dir, "orders.json")
            orders = self._load_json_file(orders_file, [])
            
            for order_data in orders:
                if order_data.get('id') == order_id:
                    # Восстанавливаем товары
                    products = []
                    for product_data in order_data.get('products', []):
                        products.append(Product(
                            product_id=product_data['id'],
                            name=product_data['name'],
                            price=product_data['price'],
                            description=product_data.get('description', '')
                        ))
                    
                    # Создаем заказ
                    order = Order(
                        customer_id=order_data['customer_id'],
                        products=products,
                        order_id=order_data['id']
                    )
                    
                    # Устанавливаем дату
                    order._date = datetime.fromisoformat(order_data['date'])
                    return order
            return None
        except Exception as e:
            print(f"Ошибка fallback получения заказа: {e}")
            return None
    
    def get_all_orders(self) -> List[Union[Order, DiscountOrder]]:
        """
        Получить все заказы.
        
        Returns
        -------
        List[Union[Order, DiscountOrder]]
            Список всех заказов
        """
        try:
            if self.fallback_mode:
                return self._get_all_orders_fallback()
            else:
                return self._get_all_orders_sqlite()
        except Exception as e:
            print(f"Ошибка получения всех заказов: {e}")
            return []
    
    def _get_all_orders_sqlite(self) -> List[Union[Order, DiscountOrder]]:
        """Получить все заказы из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id FROM orders ORDER BY id
                ''')
                
                orders = []
                for row in cursor.fetchall():
                    order = self._get_order_sqlite(row[0])
                    if order:
                        orders.append(order)
                return orders
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при получении всех заказов: {e}")
            return []
    
    def _get_all_orders_fallback(self) -> List[Union[Order, DiscountOrder]]:
        """Получить все заказы из fallback хранилища."""
        try:
            orders_file = os.path.join(self.data_dir, "orders.json")
            orders_data = self._load_json_file(orders_file, [])
            
            orders = []
            for order_data in orders_data:
                # Восстанавливаем товары
                products = []
                for product_data in order_data.get('products', []):
                    products.append(Product(
                        product_id=product_data['id'],
                        name=product_data['name'],
                        price=product_data['price'],
                        description=product_data.get('description', '')
                    ))
                
                # Создаем заказ
                order = Order(
                    customer_id=order_data['customer_id'],
                    products=products,
                    order_id=order_data['id']
                )
                
                # Устанавливаем дату
                order._date = datetime.fromisoformat(order_data['date'])
                orders.append(order)
            return orders
        except Exception as e:
            print(f"Ошибка fallback получения всех заказов: {e}")
            return []
    
    def get_order_items(self, order_id: int) -> List[dict]:
        """
        Получить товары в заказе.
        
        Parameters
        ----------
        order_id : int
            ID заказа
            
        Returns
        -------
        List[dict]
            Список товаров в заказе с информацией о продуктах
        """
        try:
            if not self.fallback_mode:
                return self._get_order_items_sqlite(order_id)
            else:
                return self._get_order_items_fallback(order_id)
        except Exception as e:
            print(f"Ошибка получения товаров заказа: {e}")
            return []
    
    def _get_order_items_sqlite(self, order_id: int) -> List[dict]:
        """Получить товары заказа из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT op.product_id, p.name, p.price, p.description
                    FROM order_products op
                    JOIN products p ON op.product_id = p.id
                    WHERE op.order_id = ?
                ''', (order_id,))
                
                items = []
                for row in cursor.fetchall():
                    items.append({
                        'product_id': row[0],
                        'name': row[1],
                        'price': row[2],
                        'description': row[3],
                        'quantity': 1  # По умолчанию количество 1
                    })
                return items
        except Exception as e:
            print(f"Ошибка SQLite при получении товаров заказа: {e}")
            return []
    
    def _get_order_items_fallback(self, order_id: int) -> List[dict]:
        """Получить товары заказа из fallback хранилища."""
        try:
            # В файловом режиме товары заказа хранятся в самом заказе
            order = self.get_order(order_id)
            if order and hasattr(order, 'products'):
                items = []
                for product in order.products:
                    items.append({
                        'product_id': product.id,
                        'name': product.name,
                        'price': product.price,
                        'description': product.description,
                        'quantity': 1  # По умолчанию количество 1
                    })
                return items
            return []
        except Exception as e:
            print(f"Ошибка fallback получения товаров заказа: {e}")
            return []

    def delete_order(self, order_id: int) -> bool:
        """
        Удалить заказ по ID.
        
        Parameters
        ----------
        order_id : int
            ID заказа для удаления
            
        Returns
        -------
        bool
            True если заказ успешно удален, False иначе
        """
        try:
            if self.fallback_mode:
                return self._delete_order_fallback(order_id)
            else:
                return self._delete_order_sqlite(order_id)
        except Exception as e:
            print(f"Ошибка удаления заказа: {e}")
            return False
    
    def _delete_order_sqlite(self, order_id: int) -> bool:
        """Удалить заказ из SQLite базы данных."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Удаляем связи заказ-товар
                cursor.execute('DELETE FROM order_products WHERE order_id = ?', (order_id,))
                
                # Удаляем заказ
                cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True
                return False
        except sqlite3.Error as e:
            print(f"Ошибка SQLite при удалении заказа: {e}")
            return False
    
    def _delete_order_fallback(self, order_id: int) -> bool:
        """Удалить заказ из fallback хранилища."""
        try:
            orders_file = os.path.join(self.data_dir, "orders.json")
            orders = self._load_json_file(orders_file, [])
            
            original_count = len(orders)
            orders = [o for o in orders if o.get('id') != order_id]
            
            if len(orders) < original_count:
                return self._save_json_file(orders_file, orders)
            return False
        except Exception as e:
            print(f"Ошибка fallback удаления заказа: {e}")
            return False
    
    # ==================== UTILITY FUNCTIONS ====================
    
    def _load_json_file(self, file_path: str, default: Any = None) -> Any:
        """
        Загрузить данные из JSON файла.
        
        Parameters
        ----------
        file_path : str
            Путь к JSON файлу
        default : Any, optional
            Значение по умолчанию если файл не существует
            
        Returns
        -------
        Any
            Загруженные данные или значение по умолчанию
        """
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return default if default is not None else []
        except Exception as e:
            print(f"Ошибка загрузки JSON файла {file_path}: {e}")
            return default if default is not None else []
    
    def _save_json_file(self, file_path: str, data: Any) -> bool:
        """
        Сохранить данные в JSON файл.
        
        Parameters
        ----------
        file_path : str
            Путь к JSON файлу
        data : Any
            Данные для сохранения
            
        Returns
        -------
        bool
            True если данные успешно сохранены, False иначе
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения JSON файла {file_path}: {e}")
            return False
    
    def export_to_csv(self, entity_type: str, file_path: str) -> bool:
        """
        Экспортировать данные в CSV файл.
        
        Parameters
        ----------
        entity_type : str
            Тип сущности ('customers', 'products', 'orders')
        file_path : str
            Путь к CSV файлу
            
        Returns
        -------
        bool
            True если экспорт успешен, False иначе
        """
        try:
            if entity_type == 'customers':
                data = self.get_all_customers()
                fieldnames = ['id', 'name', 'email', 'phone', 'address']
            elif entity_type == 'products':
                data = self.get_all_products()
                fieldnames = ['id', 'name', 'price', 'description']
            elif entity_type == 'orders':
                data = self.get_all_orders()
                fieldnames = ['id', 'customer_id', 'date', 'total_cost', 'product_count', 'discount_percent']
            else:
                raise ValueError(f"Неизвестный тип сущности: {entity_type}")
            
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    row_data = item.to_dict()
                    if entity_type == 'orders':
                        row_data['product_count'] = item.get_product_count()
                        row_data['date'] = item.date.isoformat()
                        # Добавляем discount_percent для DiscountOrder
                        if hasattr(item, 'discount_percent'):
                            row_data['discount_percent'] = item.discount_percent
                        else:
                            row_data['discount_percent'] = 0.0
                        # Удаляем поле products, так как его нет в fieldnames
                        row_data.pop('products', None)
                    writer.writerow(row_data)
            
            return True
        except Exception as e:
            print(f"Ошибка экспорта в CSV: {e}")
            return False
    
    def import_from_csv(self, entity_type: str, file_path: str) -> int:
        """
        Импортировать данные из CSV файла.
        
        Parameters
        ----------
        entity_type : str
            Тип сущности ('customers', 'products', 'orders')
        file_path : str
            Путь к CSV файлу
            
        Returns
        -------
        int
            Количество успешно импортированных записей
        """
        try:
            imported_count = 0
            
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    try:
                        if entity_type == 'customers':
                            customer = Customer(
                                customer_id=int(row['id']),
                                name=row['name'],
                                email=row['email'],
                                phone=row['phone'],
                                address=row.get('address', '')
                            )
                            if self.add_customer(customer):
                                imported_count += 1
                        
                        elif entity_type == 'products':
                            product = Product(
                                product_id=int(row['id']),
                                name=row['name'],
                                price=float(row['price']),
                                description=row.get('description', '')
                            )
                            if self.add_product(product):
                                imported_count += 1
                        
                        elif entity_type == 'orders':
                            # Для заказов нужна более сложная логика
                            # Пока пропускаем
                            pass
                    
                    except Exception as e:
                        print(f"Ошибка импорта строки: {e}")
                        continue
            
            return imported_count
        except Exception as e:
            print(f"Ошибка импорта из CSV: {e}")
            return 0
    
    def get_database_stats(self) -> Dict[str, int]:
        """
        Получить статистику базы данных.
        
        Returns
        -------
        Dict[str, int]
            Словарь со статистикой
        """
        try:
            stats = {
                'customers': len(self.get_all_customers()),
                'products': len(self.get_all_products()),
                'orders': len(self.get_all_orders()),
                'fallback_mode': self.fallback_mode
            }
            return stats
        except Exception as e:
            print(f"Ошибка получения статистики: {e}")
            return {'customers': 0, 'products': 0, 'orders': 0, 'fallback_mode': True}
    
    
