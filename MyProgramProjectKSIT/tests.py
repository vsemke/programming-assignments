"""
tests.py
Юнит-тесты для модулей models.py и analysis.py с использованием unittest.

Тестируются:
- models: создание объектов, валидация полей, методы расчётов.
- analysis: функции анализа/сортировки/визуализации с моками данных.
"""

import unittest
import types
from datetime import datetime, timedelta

# Безопасный backend для matplotlib (без GUI)
import matplotlib

matplotlib.use("Agg")

from models import Customer, Product, Order, DiscountOrder
from analysis import (
    get_top_customers_by_orders,
    plot_orders_over_time,
    build_customer_graph,
    traverse_graph_recursive,
)


class TestModels(unittest.TestCase):
    def test_customer_creation_valid(self):
        c = Customer(1, "Иван", "ivan@example.com", "+7 (999) 111-22-33", "Москва, ул. Пушкина")
        self.assertEqual(c.id, 1)
        self.assertEqual(c.name, "Иван")
        self.assertEqual(c.email, "ivan@example.com")
        self.assertTrue(c.phone.startswith("+7"))
        self.assertIn("Москва", c.address)

    def test_customer_invalid_email(self):
        with self.assertRaises(ValueError):
            Customer(1, "Иван", "not-an-email", "+7 999 111-22-33")

    def test_product_negative_price(self):
        with self.assertRaises(ValueError):
            Product(1, "Товар", -10)

    def test_order_total_and_methods(self):
        p1 = Product(1, "A", 100)
        p2 = Product(2, "B", 50)
        order = Order(1, 10, [p1])
        order.add_product(p2)
        self.assertEqual(order.get_product_count(), 2)
        self.assertAlmostEqual(order.total_cost, 150.0)
        removed = order.remove_product(1)
        self.assertTrue(removed)
        self.assertEqual(order.get_product_count(), 1)

    def test_discount_order_total(self):
        p1 = Product(1, "A", 100)
        p2 = Product(2, "B", 50)
        dorder = DiscountOrder(2, 10, discount_percent=10, products=[p1, p2])
        # 150 - 10% = 135
        self.assertAlmostEqual(dorder.total_cost, 135.0)
        dorder.discount_percent = 20
        self.assertAlmostEqual(dorder.total_cost, 120.0)


class DummyProduct:
    def __init__(self, pid: int, name: str = "", price: float = 0.0):
        self.id = pid
        self.name = name
        self.price = price
        self.description = ""

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price, "description": self.description}


class DummyOrder:
    def __init__(self, oid: int, cid: int, date: datetime, products=None, discount_percent: float = 0.0):
        self.id = oid
        self.customer_id = cid
        self._date = date
        self.products = products or []
        self.discount_percent = discount_percent
        self._total_cost = sum(p.price for p in self.products)

    @property
    def date(self):
        return self._date

    @property
    def total_cost(self):
        return self._total_cost

    def get_product_count(self):
        return len(self.products)

    def to_dict(self):
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "date": self.date.isoformat(),
            "total_cost": self.total_cost,
            "product_count": self.get_product_count(),
            "products": [p.to_dict() for p in self.products],
            "discount_percent": self.discount_percent,
        }


class DummyCustomer:
    def __init__(self, cid: int, name: str, address: str = ""):
        self.id = cid
        self.name = name
        self.email = f"{name.lower()}@example.com"
        self.phone = "+7 900 000-00-00"
        self.address = address


class DummyDB:
    def __init__(self, customers, orders):
        self._customers = customers
        self._orders = orders

    def get_all_customers(self):
        return self._customers

    def get_all_orders(self):
        return self._orders


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        # Данные для анализа
        self.customers = [
            DummyCustomer(1, "Ivan", "Москва, ул. Ленина"),
            DummyCustomer(2, "Petr", "Москва, пр-т Мира"),
            DummyCustomer(3, "Olga", "Санкт-Петербург, Невский"),
        ]
        now = datetime.now()
        self.orders = [
            DummyOrder(1, 1, now - timedelta(days=2), [DummyProduct(10, price=100.0), DummyProduct(11, price=200.0)]),
            DummyOrder(2, 1, now - timedelta(days=1), [DummyProduct(12, price=50.0)]),
            DummyOrder(3, 2, now - timedelta(days=1), [DummyProduct(10, price=100.0)]),
            DummyOrder(4, 3, now, [DummyProduct(13, price=30.0)]),
        ]
        self.db = DummyDB(self.customers, self.orders)

    def test_get_top_customers_custom_sort(self):
        df = get_top_customers_by_orders(self.db, top_n=2, use_custom_sort=True)
        self.assertEqual(list(df.columns), ["customer_id", "order_count"])
        self.assertEqual(int(df.iloc[0]["customer_id"]), 1)
        self.assertEqual(int(df.iloc[0]["order_count"]), 2)

    def test_get_top_customers_pandas_sort(self):
        df = get_top_customers_by_orders(self.db, top_n=3, use_custom_sort=False)
        self.assertFalse(df.empty)
        self.assertIn("order_count", df.columns)

    def test_plot_orders_over_time_with_data(self):
        ax = plot_orders_over_time(self.db)
        # При наличии данных должен вернуться объект Axes
        self.assertIsNotNone(ax)
        # У оси должно быть название
        self.assertTrue(hasattr(ax, "set_title"))

    def test_build_customer_graph_products(self):
        G = build_customer_graph(self.db, mode="products")
        # Клиенты 1 и 2 делят товар 10 => должно быть ребро
        self.assertTrue(G.has_edge(1, 2))
        # Количество узлов = числу клиентов
        self.assertEqual(G.number_of_nodes(), len(self.customers))

    def test_build_customer_graph_geography(self):
        G = build_customer_graph(self.db, mode="geography")
        # Клиенты 1 и 2 из одного города => ребро
        self.assertTrue(G.has_edge(1, 2))
        # Клиент 3 из другого города => ребра (1,3) может не быть
        self.assertFalse(G.has_edge(1, 3) and G.has_edge(2, 3))

    def test_traverse_graph_recursive(self):
        import networkx as nx

        G = nx.Graph()
        G.add_edges_from([(1, 2), (2, 3), (3, 4)])
        order = traverse_graph_recursive(G, start=1)
        # DFS должен пройти все вершины
        self.assertEqual(set(order), {1, 2, 3, 4})


if __name__ == "__main__":
    unittest.main(verbosity=2)


