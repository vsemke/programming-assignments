"""
Модуль для инициализации базы данных и заполнения тестовыми данными.
"""
import os
import random
from db import DatabaseManager
from models import Customer, Product, Order, DiscountOrder
from datetime import datetime, timedelta

def init_database(db_manager, test_data=False):
    """
    Инициализирует базу данных и опционально заполняет тестовыми данными.
    
    Args:
        db_manager: Экземпляр DatabaseManager
        test_data: Если True, заполняет базу тестовыми данными
    """
    # Инициализируем базу данных через DatabaseManager
    # (это создаст все необходимые таблицы)
    print(f"Инициализация базы данных. Режим fallback: {db_manager.fallback_mode}")
    
    if test_data:
        print("Заполнение тестовыми данными...")
        _populate_test_data_universal(db_manager)
    else:
        print("Создание пустой базы данных...")

def _create_tables(db_manager):
    """Создает необходимые таблицы в базе данных."""
    try:
        with db_manager.conn:
            cursor = db_manager.conn.cursor()
            
            # Таблица клиентов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT NOT NULL,
                    address TEXT DEFAULT ''
                )
            ''')
            
            # Таблица товаров
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL CHECK(price >= 0),
                    description TEXT DEFAULT ''
                )
            ''')
            
            # Таблица заказов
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
            
            # Таблица товаров в заказе
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_products (
                    order_id INTEGER,
                    product_id INTEGER,
                    PRIMARY KEY (order_id, product_id),
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            ''')
            
    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
        raise

def _populate_test_data(db_manager):
    """Заполняет базу данных расширенными тестовыми данными."""
    try:
        print("Создание тестовых данных...")
        
        # Генерируем 30 клиентов
        customers = _generate_customers(30)
        
        # Генерируем 100 товаров
        products = _generate_products(100)
        
        # Добавляем клиентов и товары в базу
        with db_manager.conn:
            cursor = db_manager.conn.cursor()
            
            # Очищаем таблицы перед заполнением
            cursor.execute("DELETE FROM order_products")
            cursor.execute("DELETE FROM orders")
            cursor.execute("DELETE FROM customers")
            cursor.execute("DELETE FROM products")
            
            print("Добавление клиентов...")
            # Добавляем клиентов
            for i, customer in enumerate(customers, 1):
                cursor.execute(
                    "INSERT INTO customers (name, email, phone, address) VALUES (?, ?, ?, ?)",
                    (customer['name'], customer['email'], customer['phone'], customer['address'])
                )
                if i % 10 == 0:
                    print(f"Добавлено {i} клиентов...")
            
            print("Добавление товаров...")
            # Добавляем товары
            for i, product in enumerate(products, 1):
                cursor.execute(
                    "INSERT INTO products (name, price, description) VALUES (?, ?, ?)",
                    (product['name'], product['price'], product['description'])
                )
                if i % 20 == 0:
                    print(f"Добавлено {i} товаров...")
            
            print("Создание заказов...")
            # Создаем тестовые заказы с разными статусами
            orders = _generate_orders(50, 30)  # 50 заказов для 30 клиентов
            
            # Добавляем заказы
            for i, order in enumerate(orders, 1):
                cursor.execute(
                    "INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, ?, ?, ?)",
                    order
                )
                if i % 10 == 0:
                    print(f"Добавлено {i} заказов...")
            
            print("Добавление товаров в заказы...")
            # Добавляем товары в заказы
            order_items = _generate_order_items(50, 100)  # для 50 заказов и 100 товаров
            
            for i, item in enumerate(order_items, 1):
                cursor.execute(
                    "INSERT INTO order_products (order_id, product_id) VALUES (?, ?)",
                    item
                )
                if i % 50 == 0:
                    print(f"Добавлено {i} товаров в заказы...")
            
            print("Тестовые данные успешно созданы!")
            
    except Exception as e:
        print(f"Ошибка при заполнении тестовыми данными: {e}")
        raise

def _transliterate_russian(text):
    """Транслитерация русского текста в латиницу для email."""
    translit_dict = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo', 'ж': 'zh',
        'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o',
        'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'kh', 'ц': 'ts',
        'ч': 'ch', 'ш': 'sh', 'щ': 'sch', 'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'
    }
    
    result = ""
    for char in text.lower():
        result += translit_dict.get(char, char)
    return result

def _generate_customers(count):
    """Генерирует список клиентов."""
    first_names = [
        "Александр", "Алексей", "Андрей", "Антон", "Артем", "Борис", "Вадим", "Валентин", "Василий", "Виктор",
        "Владимир", "Вячеслав", "Геннадий", "Георгий", "Григорий", "Дмитрий", "Евгений", "Егор", "Иван", "Игорь",
        "Анна", "Елена", "Ирина", "Мария", "Наталья", "Ольга", "Светлана", "Татьяна", "Юлия", "Екатерина"
    ]
    
    last_names = [
        "Иванов", "Петров", "Сидоров", "Козлов", "Новиков", "Морозов", "Петухов", "Волков", "Соловьев", "Васильев",
        "Зайцев", "Павлов", "Семенов", "Голубев", "Виноградов", "Богданов", "Воробьев", "Федоров", "Михайлов", "Беляев",
        "Тарасов", "Белов", "Комаров", "Орлов", "Киселев", "Макаров", "Андреев", "Ковалев", "Ильин", "Гусев"
    ]
    
    streets = [
        "ул. Ленина", "ул. Пушкина", "пр. Мира", "ул. Гагарина", "ул. Советская", "ул. Молодежная", "ул. Центральная",
        "ул. Школьная", "ул. Садовая", "ул. Новая", "ул. Строителей", "ул. Рабочая", "ул. Победы", "ул. Космонавтов",
        "ул. Лесная", "ул. Полевая", "ул. Речная", "ул. Горная", "ул. Солнечная", "ул. Цветочная"
    ]
    
    customers = []
    for i in range(count):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        name = f"{last_name} {first_name}"
        
        # Генерируем email на основе имени с транслитерацией
        last_name_translit = _transliterate_russian(last_name)
        first_name_translit = _transliterate_russian(first_name)
        email = f"{last_name_translit}.{first_name_translit}{i+1}@example.com"
        
        # Генерируем телефон
        phone = f"+7916{random.randint(1000000, 9999999)}"
        
        # Генерируем адрес
        street = random.choice(streets)
        house_num = random.randint(1, 150)
        apartment = random.randint(1, 200) if random.choice([True, False]) else None
        address = f"{street}, {house_num}"
        if apartment:
            address += f", кв. {apartment}"
        
        customers.append({
            'name': name,
            'email': email,
            'phone': phone,
            'address': address
        })
    
    return customers

def _generate_products(count):
    """Генерирует список товаров."""
    categories = {
        "Электроника": [
            ("Ноутбук", 45000, 85000, "Производительный ноутбук для работы и развлечений"),
            ("Смартфон", 15000, 120000, "Современный смартфон с отличными характеристиками"),
            ("Планшет", 20000, 60000, "Удобный планшет для работы и отдыха"),
            ("Наушники", 2000, 25000, "Качественные наушники с отличным звуком"),
            ("Монитор", 12000, 45000, "Монитор с высоким разрешением"),
            ("Клавиатура", 1500, 8000, "Эргономичная клавиатура"),
            ("Мышь", 800, 5000, "Точная компьютерная мышь"),
            ("Веб-камера", 3000, 15000, "HD веб-камера для видеозвонков"),
            ("Колонки", 2500, 20000, "Мощные колонки для компьютера"),
            ("Роутер", 3500, 12000, "Беспроводной роутер")
        ],
        "Бытовая техника": [
            ("Холодильник", 25000, 80000, "Энергоэффективный холодильник"),
            ("Стиральная машина", 20000, 60000, "Автоматическая стиральная машина"),
            ("Микроволновка", 5000, 15000, "Компактная микроволновая печь"),
            ("Пылесос", 8000, 25000, "Мощный пылесос для дома"),
            ("Утюг", 2000, 8000, "Паровой утюг с керамической подошвой"),
            ("Чайник", 1500, 6000, "Электрический чайник из нержавеющей стали"),
            ("Тостер", 2500, 7000, "Тостер на 2 ломтика"),
            ("Блендер", 3000, 12000, "Мощный блендер для коктейлей"),
            ("Кофеварка", 5000, 25000, "Автоматическая кофеварка"),
            ("Мультиварка", 4000, 15000, "Многофункциональная мультиварка")
        ],
        "Мебель": [
            ("Стул офисный", 5000, 20000, "Эргономичный офисный стул"),
            ("Стол письменный", 8000, 25000, "Удобный письменный стол"),
            ("Шкаф", 15000, 50000, "Вместительный шкаф для одежды"),
            ("Кровать", 20000, 60000, "Комфортная кровать"),
            ("Диван", 25000, 80000, "Мягкий диван для гостиной"),
            ("Кресло", 10000, 30000, "Удобное кресло"),
            ("Комод", 8000, 25000, "Комод с выдвижными ящиками"),
            ("Тумба", 5000, 15000, "Прикроватная тумба"),
            ("Полка", 2000, 8000, "Настенная полка"),
            ("Стеллаж", 6000, 20000, "Книжный стеллаж")
        ],
        "Спорт и отдых": [
            ("Велосипед", 15000, 50000, "Горный велосипед"),
            ("Самокат", 5000, 15000, "Складной самокат"),
            ("Ролики", 3000, 12000, "Роликовые коньки"),
            ("Мяч футбольный", 1000, 3000, "Профессиональный футбольный мяч"),
            ("Ракетка теннисная", 2000, 8000, "Теннисная ракетка"),
            ("Гантели", 2500, 10000, "Набор гантелей"),
            ("Коврик для йоги", 1500, 4000, "Нескользящий коврик для йоги"),
            ("Скакалка", 500, 2000, "Скакалка для фитнеса"),
            ("Эспандер", 800, 3000, "Эспандер для тренировок"),
            ("Фитбол", 1200, 4000, "Мяч для фитнеса")
        ]
    }
    
    products = []
    items_per_category = count // len(categories)
    
    for category, items in categories.items():
        for i in range(items_per_category):
            base_item = random.choice(items)
            
            # Добавляем вариации к названию
            variations = ["", "Pro", "Lite", "Max", "Plus", "Premium", "Standard", "Deluxe"]
            brand_prefixes = ["", "TechCorp ", "SmartDevice ", "ProGear ", "EliteHome ", "MegaTech "]
            
            name = random.choice(brand_prefixes) + base_item[0]
            if random.choice([True, False]):
                name += " " + random.choice(variations)
            
            # Генерируем цену в диапазоне
            min_price, max_price = base_item[1], base_item[2]
            price = random.randint(min_price, max_price)
            
            # Генерируем описание
            description = base_item[3]
            
            products.append({
                'name': name.strip(),
                'price': float(price),
                'description': description
            })
    
    # Добавляем оставшиеся товары случайным образом
    remaining = count - len(products)
    for _ in range(remaining):
        category = random.choice(list(categories.keys()))
        base_item = random.choice(categories[category])
        
        variations = ["", "Pro", "Lite", "Max", "Plus", "Premium", "Standard", "Deluxe"]
        brand_prefixes = ["", "TechCorp ", "SmartDevice ", "ProGear ", "EliteHome ", "MegaTech "]
        
        name = random.choice(brand_prefixes) + base_item[0]
        if random.choice([True, False]):
            name += " " + random.choice(variations)
        
        min_price, max_price = base_item[1], base_item[2]
        price = random.randint(min_price, max_price)
        description = base_item[3]
        
        products.append({
            'name': name.strip(),
            'price': float(price),
            'description': description
        })
    
    return products

def _generate_orders(order_count, customer_count):
    """Генерирует заказы с русскими статусами."""
    statuses = [
        "новый",
        "в обработке", 
        "подтвержден",
        "собирается",
        "в доставке",
        "доставлен",
        "завершен",
        "отменен",
        "возврат"
    ]
    
    # Веса для статусов (более реалистичное распределение)
    status_weights = [0.1, 0.15, 0.1, 0.1, 0.15, 0.2, 0.15, 0.03, 0.02]
    
    orders = []
    today = datetime.now()
    
    for i in range(order_count):
        # Случайный клиент
        customer_id = random.randint(1, customer_count)
        
        # Случайная дата в последние 90 дней
        days_ago = random.randint(0, 90)
        order_date = today - timedelta(days=days_ago)
        
        # Случайная сумма заказа
        total_amount = random.randint(1000, 150000)
        
        # Статус с учетом весов
        status = random.choices(statuses, weights=status_weights)[0]
        
        orders.append((customer_id, order_date.isoformat(), float(total_amount), status))
    
    return orders

def _generate_order_items(order_count, product_count):
    """Генерирует товары для заказов."""
    order_items = []
    
    for order_id in range(1, order_count + 1):
        # Каждый заказ содержит от 1 до 5 товаров
        items_in_order = random.randint(1, 5)
        
        # Выбираем случайные товары для заказа
        selected_products = random.sample(range(1, product_count + 1), items_in_order)
        
        for product_id in selected_products:
            order_items.append((order_id, product_id))
    
    return order_items

def _populate_test_data_universal(db_manager):
    """Заполняет базу данных тестовыми данными для любого типа БД."""
    try:
        print("Создание тестовых данных...")
        
        # Генерируем данные
        customers_data = _generate_customers(30)
        products_data = _generate_products(100)
        
        # Добавляем клиентов
        print("Добавление клиентов...")
        for i, customer_data in enumerate(customers_data, 1):
            from models import Customer
            customer = Customer(
                customer_id=None,  # ID будет присвоен автоматически
                name=customer_data['name'],
                email=customer_data['email'],
                phone=customer_data['phone'],
                address=customer_data['address']
            )
            db_manager.add_customer(customer)
            if i % 10 == 0:
                print(f"Добавлено {i} клиентов...")
        
        # Добавляем товары
        print("Добавление товаров...")
        for i, product_data in enumerate(products_data, 1):
            from models import Product
            product = Product(
                name=product_data['name'],
                price=product_data['price'],
                description=product_data['description'],
                product_id=None  # ID будет присвоен автоматически
            )
            db_manager.add_product(product)
            if i % 20 == 0:
                print(f"Добавлено {i} товаров...")
        
        # Получаем добавленных клиентов и товары для создания заказов
        all_customers = db_manager.get_all_customers()
        all_products = db_manager.get_all_products()
        
        if all_customers and all_products:
            print("Создание заказов...")
            # Создаем 50 заказов
            for i in range(50):
                # Выбираем случайного клиента
                customer = random.choice(all_customers)
                
                # Выбираем случайные товары (1-5 товаров на заказ)
                num_products = random.randint(1, min(5, len(all_products)))
                selected_products = random.sample(all_products, num_products)
                
                # Создаем заказ
                from models import Order
                order = Order(
                    customer_id=customer.id,
                    products=selected_products
                )
                
                # Устанавливаем случайную дату
                days_ago = random.randint(0, 90)
                order._date = datetime.now() - timedelta(days=days_ago)
                
                db_manager.add_order(order)
                
                if (i + 1) % 10 == 0:
                    print(f"Добавлено {i + 1} заказов...")
        
        print("Тестовые данные успешно созданы!")
        
    except Exception as e:
        print(f"Ошибка при заполнении тестовыми данными: {e}")
        raise

def show_database_initialization_dialog():
    """
    Показывает диалог инициализации базы данных с проверками существования файлов.
    
    Returns:
        DatabaseManager: Инициализированный менеджер базы данных или None в случае ошибки
    """
    import tkinter as tk
    from tkinter import ttk, messagebox
    
    def check_database_exists(db_type):
        """Проверяет существование файлов базы данных."""
        if db_type == "sqlite":
            return os.path.exists("data/database.db")
        else:  # file mode (JSON/CSV)
            return (os.path.exists("data/customers.json") or 
                   os.path.exists("data/customers.csv") or
                   os.path.exists("data/products.json") or 
                   os.path.exists("data/products.csv"))
    
    def update_test_data_visibility():
        """Обновляет видимость чекбокса тестовых данных."""
        db_type = db_type_var.get()
        db_exists = check_database_exists(db_type)
        
        if db_exists:
            test_data_checkbox.config(state='disabled')
            test_data_var.set(False)
            warning_label.config(text="⚠️ База данных уже существует. Тестовые данные недоступны.")
            warning_label.pack(anchor=tk.W, pady=(5, 0))
        else:
            test_data_checkbox.config(state='normal')
            warning_label.pack_forget()
    
    def on_db_type_change():
        """Обработчик изменения типа базы данных."""
        update_test_data_visibility()
    
    def clear_database_files(db_type):
        """Очищает файлы базы данных."""
        try:
            if db_type == "sqlite":
                if os.path.exists("data/database.db"):
                    os.remove("data/database.db")
                    print("Удален SQLite файл")
            else:  # file mode
                files_to_remove = [
                    "data/customers.json", "data/customers.csv",
                    "data/products.json", "data/products.csv",
                    "data/orders.json", "data/orders.csv"
                ]
                for file_path in files_to_remove:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        print(f"Удален файл {file_path}")
        except Exception as e:
            print(f"Ошибка при очистке файлов: {e}")
    
    def on_launch():
        """Обработчик кнопки 'Запуск'."""
        nonlocal db_manager
        use_test_data = test_data_var.get()
        db_type = db_type_var.get()
        
        try:
            # Определяем путь к базе данных
            db_path = "data/database.db" if db_type == "sqlite" else None
            
            # Создаем директорию data, если её нет
            os.makedirs("data", exist_ok=True)
            
            # Инициализируем менеджер базы данных
            db_manager = DatabaseManager(db_path=db_path)
            
            # Инициализируем базу данных (тестовые данные работают для всех типов БД)
            init_database(db_manager, test_data=use_test_data)
            
            # Создаем конфигурацию после успешной инициализации
            from lib.config_manager import ConfigManager
            config_manager = ConfigManager()
            config_manager.set_database_type(db_type)
            config_manager.set_test_data_flag(use_test_data)
            config_manager.set_last_mode('normal')
            
            messagebox.showinfo(
                "Успех",
                "База данных успешно инициализирована!" + 
                (" Загружены тестовые данные." if use_test_data else "")
            )
            
            root.quit()
            return db_manager
            
        except Exception as e:
            error_message = str(e)
            print(f"Ошибка при инициализации базы данных: {error_message}")
            messagebox.showerror(
                "Ошибка инициализации",
                f"Не удалось инициализировать базу данных.\n\nОшибка: {error_message}"
            )
            return None
    
    def on_clear_db():
        """Обработчик кнопки 'Очистить БД'."""
        nonlocal db_manager
        use_test_data = test_data_var.get()
        db_type = db_type_var.get()
        
        # Подтверждение от пользователя
        result = messagebox.askyesno(
            "Очистка БД",
            "Внимание! Это действие очистит все данные и пересоздаст базу!\n\nПродолжить?"
        )
        
        if not result:
            return
        
        try:
            # Очищаем существующие файлы
            clear_database_files(db_type)
            
            # Определяем путь к базе данных
            db_path = "data/database.db" if db_type == "sqlite" else None
            
            # Создаем директорию data, если её нет
            os.makedirs("data", exist_ok=True)
            
            # Инициализируем менеджер базы данных
            db_manager = DatabaseManager(db_path=db_path)
            
            # Инициализируем базу данных с принудительной очисткой
            init_database(db_manager, test_data=use_test_data)
            
            # Обновляем конфигурацию
            from lib.config_manager import ConfigManager
            config_manager = ConfigManager()
            config_manager.set_database_type(db_type)
            config_manager.set_test_data_flag(use_test_data)
            config_manager.set_last_mode('normal')
            
            messagebox.showinfo(
                "Успех",
                "База данных успешно очищена и пересоздана!" + 
                (" Загружены тестовые данные." if use_test_data else "")
            )
            
            # Обновляем состояние интерфейса
            update_test_data_visibility()
            
        except Exception as e:
            error_message = str(e)
            print(f"Ошибка при очистке базы данных: {error_message}")
            messagebox.showerror(
                "Ошибка очистки",
                f"Не удалось очистить базу данных.\n\nОшибка: {error_message}"
            )
    
    def on_delete_db():
        """Обработчик кнопки 'Удалить БД'."""
        db_type = db_type_var.get()
        
        # Подтверждение от пользователя
        result = messagebox.askyesno(
            "Удаление БД",
            "ОПАСНО! Это действие ПОЛНОСТЬЮ удалит все файлы базы данных!\n\nВосстановление будет НЕВОЗМОЖНО!\n\nПродолжить?"
        )
        
        if not result:
            return
        
        try:
            # Удаляем файлы базы данных
            clear_database_files(db_type)
            
            # Также удаляем config.ini
            config_path = "data/config.ini"
            if os.path.exists(config_path):
                os.remove(config_path)
                print("Удален config.ini")
            
            messagebox.showinfo(
                "Успех",
                "Все файлы базы данных успешно удалены!\n\nПри следующем запуске появится диалог инициализации."
            )
            
            # Обновляем состояние интерфейса
            update_test_data_visibility()
            
        except Exception as e:
            error_message = str(e)
            print(f"Ошибка при удалении базы данных: {error_message}")
            messagebox.showerror(
                "Ошибка удаления",
                f"Не удалось удалить базу данных.\n\nОшибка: {error_message}"
            )
    
    def on_cancel():
        """Обработчик кнопки 'Отмена'."""
        nonlocal db_manager
        db_manager = None
        root.quit()
    
    db_manager = None
    root = None
    
    try:
        # Создаем главное окно
        root = tk.Tk()
        root.title("Инициализация базы данных")
        root.geometry("550x300")
        root.resizable(False, False)
        
        # Центрируем окно
        window_width = 550
        window_height = 300
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Переменные
        test_data_var = tk.BooleanVar(value=False)
        db_type_var = tk.StringVar(value="sqlite")
        
        # Создаем фрейм для содержимого
        frame = ttk.Frame(root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        ttk.Label(
            frame, 
            text="Настройка базы данных", 
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 20))
        
        # Выбор типа базы данных
        ttk.Label(
            frame, 
            text="Выберите тип базы данных:",
            font=("Arial", 9, "bold")
        ).pack(anchor=tk.W, pady=(0, 5))
        
        db_frame = ttk.Frame(frame)
        db_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Radiobutton(
            db_frame, 
            text="SQLite (рекомендуется)", 
            variable=db_type_var, 
            value="sqlite",
            command=on_db_type_change
        ).pack(anchor=tk.W, pady=2)
        
        ttk.Radiobutton(
            db_frame, 
            text="Файловая (CSV/JSON)", 
            variable=db_type_var, 
            value="file",
            command=on_db_type_change
        ).pack(anchor=tk.W, pady=2)
        
        # Чекбокс для тестовых данных
        test_data_checkbox = ttk.Checkbutton(
            frame,
            text="Заполнить базу тестовыми данными\n(30 клиентов, 100 товаров, 50 заказов)",
            variable=test_data_var
        )
        test_data_checkbox.pack(anchor=tk.W, pady=(10, 5))
        
        # Предупреждение о существующей базе данных
        warning_label = ttk.Label(
            frame,
            text="",
            foreground="orange",
            font=("Arial", 8)
        )
        
        # Фрейм для кнопок
        button_frame = ttk.Frame(frame)
        button_frame.pack(side=tk.BOTTOM, pady=(15, 0))
        
        # Кнопки
        ttk.Button(
            button_frame,
            text="Запуск",
            command=on_launch,
            style="Accent.TButton"
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Очистить БД",
            command=on_clear_db
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Удалить БД",
            command=on_delete_db
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Отмена",
            command=on_cancel
        ).pack(side=tk.LEFT)
        
        # Настраиваем стиль для кнопки
        style = ttk.Style()
        style.configure("Accent.TButton", font=("Arial", 10, "bold"))
        
        # Проверяем состояние базы данных при запуске
        update_test_data_visibility()
        
        # Запускаем главный цикл
        root.mainloop()
        
        return db_manager
        
    except Exception as e:
        print(f"Ошибка при отображении диалога инициализации: {e}")
        return None
    finally:
        if root:
            try:
                root.destroy()
            except:
                pass

if __name__ == "__main__":
    show_database_initialization_dialog()
