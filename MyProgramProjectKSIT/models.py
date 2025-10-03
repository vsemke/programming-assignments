# models.py
from dataclasses import dataclass
from datetime import date


# Классы данных для проекта: Товар, Клиент, Заказ

import re
from datetime import datetime
from typing import List, Optional, Union
from abc import ABC, abstractmethod


class Entity(ABC):
    """
    Базовый абстрактный класс для всех сущностей в системе.
    
    Предоставляет общий интерфейс и базовую функциональность
    для всех классов данных с уникальным идентификатором.
    
    Attributes
    ----------
    _id : int
        Уникальный идентификатор сущности
    """
    
    def __init__(self, entity_id: int):
        """
        Инициализация базовой сущности.
        
        Parameters
        ----------
        entity_id : int
            Уникальный идентификатор сущности
            
        Raises
        ------
        ValueError
            Если entity_id не является положительным числом
        """
        # Преобразуем строку в int, если необходимо
        if isinstance(entity_id, str):
            try:
                entity_id = int(entity_id)
            except ValueError:
                raise ValueError("ID должен быть положительным целым числом")
        
        if not isinstance(entity_id, int) or entity_id <= 0:
            raise ValueError("ID должен быть положительным целым числом")
        self._id = entity_id
    
    @property
    def id(self) -> int:
        """
        Получить идентификатор сущности.
        
        Returns
        -------
        int
            Уникальный идентификатор сущности
        """
        return self._id
    
    @id.setter
    def id(self, value: int) -> None:
        """
        Установить идентификатор сущности.
        
        Parameters
        ----------
        value : int
            Новый идентификатор
            
        Raises
        ------
        ValueError
            Если value не является положительным числом
        """
        # Преобразуем строку в int, если необходимо
        if isinstance(value, str):
            try:
                value = int(value)
            except ValueError:
                raise ValueError("ID должен быть положительным целым числом")
        
        if not isinstance(value, int) or value <= 0:
            raise ValueError("ID должен быть положительным целым числом")
        self._id = value
    
    @abstractmethod
    def to_dict(self) -> dict:
        """
        Преобразовать объект в словарь.
        
        Returns
        -------
        dict
            Словарь с данными объекта
        """
        pass
    
    def __str__(self) -> str:
        """Строковое представление объекта."""
        return f"{self.__class__.__name__}(id={self._id})"
    
    def __repr__(self) -> str:
        """Представление объекта для отладки."""
        return self.__str__()


class Customer(Entity):
    """
    Класс для представления клиента.
    
    Содержит информацию о клиенте с валидацией контактных данных.
    
    Attributes
    ----------
    _name : str
        Имя клиента
    _email : str
        Email адрес клиента
    _phone : str
        Номер телефона клиента
    _address : str
        Адрес клиента
    """
    
    def __init__(self, name: str, email: str, phone: str, address: str = "", 
                 customer_id: int = None, **kwargs):
        """
        Инициализация клиента.
        
        Parameters
        ----------
        name : str
            Имя клиента
        email : str
            Email адрес клиента
        phone : str
            Номер телефона клиента
        address : str, optional
            Адрес клиента (по умолчанию пустая строка)
        customer_id : int, optional
            Уникальный идентификатор клиента (для существующих записей)
            
        Raises
        ------
        ValueError
            При некорректных данных email или phone
        """
        # Обработка случая, когда id передается как именованный аргумент
        if 'id' in kwargs and customer_id is None:
            customer_id = kwargs['id']
            
        # Генерация нового ID, если не передан
        if customer_id is None:
            # В реальном приложении здесь должна быть логика генерации нового ID
            # Например, получение максимального ID из базы данных и инкремент
            customer_id = 1  # Временное решение, нужно заменить на реальную логику
            
        super().__init__(customer_id)
        self.name = name
        self.email = email
        self.phone = phone
        self.address = address
    
    @property
    def name(self) -> str:
        """Получить имя клиента."""
        return self._name
    
    @name.setter
    def name(self, value: str) -> None:
        """
        Установить имя клиента.
        
        Parameters
        ----------
        value : str
            Имя клиента
            
        Raises
        ------
        ValueError
            Если имя пустое или содержит только пробелы
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Имя не может быть пустым")
        self._name = value.strip()
    
    @property
    def email(self) -> str:
        """Получить email клиента."""
        return self._email
    
    @email.setter
    def email(self, value: str) -> None:
        """
        Установить email клиента с валидацией.
        
        Parameters
        ----------
        value : str
            Email адрес клиента
            
        Raises
        ------
        ValueError
            Если email имеет некорректный формат
        """
        if not isinstance(value, str):
            raise ValueError("Email должен быть строкой")
        
        # Регулярное выражение для валидации email
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, value.strip()):
            raise ValueError("Некорректный формат email адреса")
        
        self._email = value.strip().lower()
    
    @property
    def phone(self) -> str:
        """Получить номер телефона клиента."""
        return self._phone
    
    @phone.setter
    def phone(self, value: str) -> None:
        """
        Установить номер телефона с валидацией.
        
        Parameters
        ----------
        value : str
            Номер телефона клиента
            
        Raises
        ------
        ValueError
            Если номер телефона имеет некорректный формат
        """
        if not isinstance(value, str):
            raise ValueError("Номер телефона должен быть строкой")
        
        # Удаляем все символы кроме цифр, +, -, (, ), пробелов
        cleaned_phone = re.sub(r'[^\d+\-\(\)\s]', '', value.strip())
        
        # Регулярное выражение для валидации телефона
        phone_pattern = r'^[\+]?[0-9\s\-\(\)]{7,20}$'
        if not re.match(phone_pattern, cleaned_phone):
            raise ValueError("Некорректный формат номера телефона")
        
        self._phone = cleaned_phone
    
    @property
    def address(self) -> str:
        """Получить адрес клиента."""
        return self._address
    
    @address.setter
    def address(self, value: str) -> None:
        """
        Установить адрес клиента.
        
        Parameters
        ----------
        value : str
            Адрес клиента
        """
        if not isinstance(value, str):
            raise ValueError("Адрес должен быть строкой")
        self._address = value.strip()
    
    def to_dict(self) -> dict:
        """
        Преобразовать клиента в словарь.
        
        Returns
        -------
        dict
            Словарь с данными клиента
        """
        return {
            'id': self._id,
            'name': self._name,
            'email': self._email,
            'phone': self._phone,
            'address': self._address
        }
    
    def __str__(self) -> str:
        """Строковое представление клиента."""
        return f"Customer(id={self._id}, name='{self._name}', email='{self._email}')"


class Product(Entity):
    """
    Класс для представления товара.
    
    Содержит информацию о товаре с валидацией цены.
    
    Attributes
    ----------
    _name : str
        Название товара
    _price : float
        Цена товара
    _description : str
        Описание товара
    """
    
    def __init__(self, name: str, price: float, description: str = "", 
                 product_id: int = None, **kwargs):
            """
            Инициализация товара.
            
            Parameters
            ----------
{{ ... }}
            product_id : int, optional
                Уникальный идентификатор товара
            name : str
                Название товара
            price : float
                Цена товара
            description : str, optional
                Описание товара (по умолчанию пустая строка)
                
            Raises
            ------
            ValueError
                При некорректной цене или пустом названии
            """
            # Обработка случая, когда id передается как именованный аргумент
            if 'id' in kwargs and product_id is None:
                product_id = kwargs['id']
                
            # Генерация нового ID, если не передан
            if product_id is None:
                # В реальном приложении здесь должна быть логика генерации нового ID
                # Например, получение максимального ID из базы данных и инкремент
                product_id = 1  # Временное решение, нужно заменить на реальную логику
                
            super().__init__(product_id)
            self.name = name
            self.price = price
            self.description = description
    
    @property
    def name(self) -> str:
        """Получить название товара."""
        return self._name
    
    @name.setter
    def name(self, value: str) -> None:
        """
        Установить название товара.
        
        Parameters
        ----------
        value : str
            Название товара
            
        Raises
        ------
        ValueError
            Если название пустое или содержит только пробелы
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Название товара не может быть пустым")
        self._name = value.strip()
    
    @property
    def price(self) -> float:
        """Получить цену товара."""
        return self._price
    
    @price.setter
    def price(self, value: Union[float, int]) -> None:
        """
        Установить цену товара с валидацией.
        
        Parameters
        ----------
        value : float or int
            Цена товара
            
        Raises
        ------
        ValueError
            Если цена отрицательная или не является числом
        """
        try:
            price_value = float(value)
            if price_value < 0:
                raise ValueError("Цена не может быть отрицательной")
            self._price = round(price_value, 2)
        except (TypeError, ValueError) as e:
            if "negative" in str(e):
                raise e
            raise ValueError("Цена должна быть числом")
    
    @property
    def description(self) -> str:
        """Получить описание товара."""
        return self._description
    
    @description.setter
    def description(self, value: str) -> None:
        """
        Установить описание товара.
        
        Parameters
        ----------
        value : str
            Описание товара
        """
        if not isinstance(value, str):
            raise ValueError("Описание должно быть строкой")
        self._description = value.strip()
    
    def to_dict(self) -> dict:
        """
        Преобразовать товар в словарь.
        
        Returns
        -------
        dict
            Словарь с данными товара
        """
        return {
            'id': self._id,
            'name': self._name,
            'price': self._price,
            'description': self._description
        }
    
    def __str__(self) -> str:
        """Строковое представление товара."""
        return f"Product(id={self._id}, name='{self._name}', price={self._price})"


class Order(Entity):
    """
    Класс для представления заказа.
    
    Содержит информацию о заказе с возможностью расчета общей стоимости.
    Демонстрирует полиморфизм через методы расчета.
    
    Attributes
    ----------
    _customer_id : int
        Идентификатор клиента
    _products : List[Product]
        Список товаров в заказе
    _date : datetime
        Дата заказа
    _total_cost : float
        Общая стоимость заказа
    """
    
    def __init__(self, customer_id: int, 
                 products: Optional[List[Product]] = None, 
                 order_id: int = None, **kwargs):
        """
        Инициализация заказа.
        
        Parameters
        ----------
        customer_id : int
            Идентификатор клиента
        products : List[Product], optional
            Список товаров в заказе (по умолчанию пустой список)
        order_id : int, optional
            Уникальный идентификатор заказа (для существующих заказов)
            
        Raises
        ------
        ValueError
            Если customer_id не является положительным числом
        """
        # Обработка случая, когда id передается как именованный аргумент
        if 'id' in kwargs and order_id is None:
            order_id = kwargs['id']
            
        # Генерация нового ID, если не передан
        if order_id is None:
            # В реальном приложении здесь должна быть логика генерации нового ID
            # Например, получение максимального ID из базы данных и инкремент
            order_id = 1  # Временное решение, нужно заменить на реальную логику
            
        super().__init__(order_id)
        # Преобразуем строку в int, если необходимо
        if isinstance(customer_id, str):
            try:
                customer_id = int(customer_id)
            except ValueError:
                raise ValueError("ID клиента должен быть положительным целым числом")
        
        if not isinstance(customer_id, int) or customer_id <= 0:
            raise ValueError("ID клиента должен быть положительным целым числом")
        
        self._customer_id = customer_id
        self._products = products if products is not None else []
        self._date = datetime.now()
        self._total_cost = self.calculate_total()
        self._status = kwargs.get('status', 'новый')  # Статус заказа
        self._order_data = {}  # Инициализируем пустой словарь для дополнительных данных
    
    @property
    def customer_id(self) -> int:
        """Получить ID клиента."""
        return self._customer_id
    
    @customer_id.setter
    def customer_id(self, value: int) -> None:
        """
        Установить ID клиента.
        
        Parameters
        ----------
        value : int
            ID клиента
            
        Raises
        ------
        ValueError
            Если value не является положительным числом
        """
        # Преобразуем строку в int, если необходимо
        if isinstance(value, str):
            try:
                value = int(value)
            except ValueError:
                raise ValueError("ID клиента должен быть положительным целым числом")
        
        if not isinstance(value, int) or value <= 0:
            raise ValueError("ID клиента должен быть положительным целым числом")
        self._customer_id = value
    
    @property
    def products(self) -> List[Product]:
        """Получить список товаров в заказе."""
        return self._products.copy()
    
    @products.setter
    def products(self, value: List[Product]) -> None:
        """
        Установить список товаров в заказе.
        
        Parameters
        ----------
        value : List[Product]
            Список товаров
            
        Raises
        ------
        ValueError
            Если value не является списком объектов Product
        """
        if not isinstance(value, list):
            raise ValueError("Товары должны быть списком")
        
        for item in value:
            if not isinstance(item, Product):
                raise ValueError("Все элементы должны быть объектами Product")
        
        self._products = value.copy()
        self._total_cost = self.calculate_total()
    
    @property
    def date(self) -> datetime:
        """Получить дату заказа."""
        return self._date
    
    @property
    def order_date(self) -> datetime:
        """Получить дату заказа (алиас для date)."""
        return self._date
    
    @property
    def total_cost(self) -> float:
        """Получить общую стоимость заказа."""
        return self._total_cost
    
    @property
    def total_amount(self) -> float:
        """Получить общую стоимость заказа (алиас для total_cost)."""
        return self._total_cost
    
    @property
    def status(self) -> str:
        """Получить статус заказа."""
        return getattr(self, '_status', 'новый')
    
    @status.setter
    def status(self, value: str) -> None:
        """Установить статус заказа."""
        self._status = value
    
    def add_product(self, product: Product) -> None:
        """
        Добавить товар в заказ.
        
        Parameters
        ----------
        product : Product
            Товар для добавления
            
        Raises
        ------
        ValueError
            Если product не является объектом Product
        """
        if not isinstance(product, Product):
            raise ValueError("Товар должен быть объектом Product")
        
        self._products.append(product)
        self._total_cost = self.calculate_total()
    
    def remove_product(self, product_id: int) -> bool:
        """
        Удалить товар из заказа по ID.
        
        Parameters
        ----------
        product_id : int
            ID товара для удаления
            
        Returns
        -------
        bool
            True если товар был удален, False если не найден
        """
        for i, product in enumerate(self._products):
            if product.id == product_id:
                del self._products[i]
                self._total_cost = self.calculate_total()
                return True
        return False
    
    def calculate_total(self) -> float:
        """
        Рассчитать общую стоимость заказа.
        
        Демонстрирует полиморфизм - метод может быть переопределен
        в наследующих классах для различных стратегий расчета.
        
        Returns
        -------
        float
            Общая стоимость заказа
        """
        return sum(product.price for product in self._products)
    
    def get_product_count(self) -> int:
        """
        Получить количество товаров в заказе.
        
        Returns
        -------
        int
            Количество товаров
        """
        return len(self._products)
    
    def is_empty(self) -> bool:
        """
        Проверить, пуст ли заказ.
        
        Returns
        -------
        bool
            True если заказ пуст, False иначе
        """
        return len(self._products) == 0
    
    def to_dict(self) -> dict:
        """
        Преобразовать заказ в словарь.
        
        Returns
        -------
        dict
            Словарь с данными заказа
        """
        return {
            'id': self._id,
            'customer_id': self._customer_id,
            'products': [product.to_dict() for product in self._products],
            'date': self._date.isoformat(),
            'total_cost': self._total_cost,
            'product_count': self.get_product_count()
        }
    
    def __str__(self) -> str:
        """Строковое представление заказа."""
        return (f"Order(id={self._id}, customer_id={self._customer_id}, "
                f"products={len(self._products)}, total={self._total_cost})")


# Дополнительный класс для демонстрации наследования и полиморфизма
class DiscountOrder(Order):
    """
    Класс заказа со скидкой.
    
    Наследует от Order и переопределяет метод calculate_total
    для применения скидки.
    
    Attributes
    ----------
    _discount_percent : float
        Процент скидки (0-100)
    """
    
    def __init__(self, order_id: int, customer_id: int, 
                 discount_percent: float = 0.0,
                 products: Optional[List[Product]] = None):
        """
        Инициализация заказа со скидкой.
        
        Parameters
        ----------
        order_id : int
            Уникальный идентификатор заказа
        customer_id : int
            Идентификатор клиента
        discount_percent : float, optional
            Процент скидки (по умолчанию 0.0)
        products : List[Product], optional
            Список товаров в заказе
        """
        self._discount_percent = 0.0  # Инициализируем перед вызовом super()
        super().__init__(customer_id, products, order_id)
        self.discount_percent = discount_percent
    
    @property
    def discount_percent(self) -> float:
        """Получить процент скидки."""
        return self._discount_percent
    
    @discount_percent.setter
    def discount_percent(self, value: float) -> None:
        """
        Установить процент скидки.
        
        Parameters
        ----------
        value : float
            Процент скидки (0-100)
            
        Raises
        ------
        ValueError
            Если скидка не в диапазоне 0-100
        """
        try:
            discount = float(value)
            if not 0 <= discount <= 100:
                raise ValueError("Скидка должна быть в диапазоне 0-100%")
            self._discount_percent = discount
            self._total_cost = self.calculate_total()
        except (TypeError, ValueError) as e:
            if "range" in str(e):
                raise e
            raise ValueError("Скидка должна быть числом")
    
    def calculate_total(self) -> float:
        """
        Рассчитать общую стоимость заказа со скидкой.
        
        Переопределяет метод родительского класса для применения скидки.
        Демонстрирует полиморфизм.
        
        Returns
        -------
        float
            Общая стоимость заказа с учетом скидки
        """
        base_total = super().calculate_total()
        discount_amount = base_total * (self._discount_percent / 100)
        return round(base_total - discount_amount, 2)
    
    def to_dict(self) -> dict:
        """
        Преобразовать заказ со скидкой в словарь.
        
        Returns
        -------
        dict
            Словарь с данными заказа со скидкой
        """
        result = super().to_dict()
        result['discount_percent'] = self._discount_percent
        return result
    
    def __str__(self) -> str:
        """Строковое представление заказа со скидкой."""
        return (f"DiscountOrder(id={self._id}, customer_id={self._customer_id}, "
                f"products={len(self._products)}, total={self._total_cost}, "
                f"discount={self._discount_percent}%)")
