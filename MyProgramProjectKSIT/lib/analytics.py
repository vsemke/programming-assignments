"""
Модуль для визуализации и анализа данных системы заказов.
Упрощенная версия без зависимости от pandas.
"""

import tkinter as tk
from tkinter import ttk
from collections import Counter
from datetime import datetime, timedelta
from lib import utils


class AnalyticsManager:
    """Класс для управления аналитикой и визуализацией данных."""

    def __init__(self, db_manager):
        """
        Инициализация менеджера аналитики.

        Parameters
        ----------
        db_manager : DatabaseManager
            Менеджер базы данных
        """
        self.db_manager = db_manager

    def show_analytics_dashboard(self, parent) -> 'AnalyticsDashboard':
        """
        Показать панель аналитики.

        Parameters
        ----------
        parent : tk.Widget
            Родительский виджет

        Returns
        -------
        AnalyticsDashboard
            Созданная панель аналитики
        """
        return AnalyticsDashboard(parent, self.db_manager)

    def get_top_customers(self, limit: int = 5) -> list:
        """
        Получить топ клиентов по количеству заказов.

        Parameters
        ----------
        limit : int
            Количество клиентов для отображения

        Returns
        -------
        list
            Список топ клиентов
        """
        try:
            customers = self.db_manager.get_all_customers()
            orders = self.db_manager.get_all_orders()

            # Подсчитываем заказы по клиентам
            customer_orders = Counter(order.customer_id for order in orders)

            # Создаем список с данными клиентов и количеством заказов
            customers_data = []
            for customer in customers:
                customers_data.append({
                    'customer_id': customer.id,
                    'customer_name': customer.name,
                    'orders_count': customer_orders.get(customer.id, 0)
                })

            # Сортируем и ограничиваем
            customers_data.sort(key=lambda x: x['orders_count'], reverse=True)
            return customers_data[:limit]
        except Exception as e:
            utils.show_error(None, f"Ошибка получения топ клиентов: {str(e)}")
            return []

    def get_orders_dynamic(self, days: int = 30) -> list:
        """
        Получить динамику заказов по датам.

        Parameters
        ----------
        days : int
            Количество дней для анализа

        Returns
        -------
        list
            Список с динамикой заказов
        """
        try:
            orders = self.db_manager.get_all_orders()
            
            # Фильтруем заказы за последние дни
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_orders = [order for order in orders if order.order_date.date() >= cutoff_date.date()]

            # Группируем по датам
            orders_by_date = Counter(order.order_date.strftime('%Y-%m-%d') for order in recent_orders)

            # Создаем список
            result = []
            for date_str in sorted(orders_by_date.keys()):
                result.append({
                    'date': date_str,
                    'orders_count': orders_by_date[date_str]
                })

            return result
        except Exception as e:
            utils.show_error(None, f"Ошибка получения динамики заказов: {str(e)}")
            return []

    def get_top_products(self, limit: int = 5) -> list:
        """
        Получить топ товаров по количеству заказов.

        Parameters
        ----------
        limit : int
            Количество товаров для отображения

        Returns
        -------
        list
            Список топ товаров
        """
        try:
            products = self.db_manager.get_all_products()
            order_items = []
            
            # Получаем все товары из заказов
            for order in self.db_manager.get_all_orders():
                try:
                    items = self.db_manager.get_order_items(order.id)
                    order_items.extend(items)
                except:
                    continue

            # Подсчитываем количество каждого товара
            product_counts = Counter(item['product_id'] for item in order_items)

            # Создаем список
            products_data = []
            for product in products:
                products_data.append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'orders_count': product_counts.get(product.id, 0)
                })

            # Сортируем и ограничиваем
            products_data.sort(key=lambda x: x['orders_count'], reverse=True)
            return products_data[:limit]
        except Exception as e:
            utils.show_error(None, f"Ошибка получения топ товаров: {str(e)}")
            return []

    def get_revenue_by_period(self, days: int = 30) -> list:
        """
        Получить выручку по периодам.

        Parameters
        ----------
        days : int
            Количество дней для анализа

        Returns
        -------
        list
            Список с выручкой по периодам
        """
        try:
            orders = self.db_manager.get_all_orders()
            
            # Фильтруем заказы за последние дни
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_orders = [order for order in orders if order.order_date.date() >= cutoff_date.date()]

            # Группируем по датам и суммируем выручку
            revenue_by_date = {}
            for order in recent_orders:
                date_str = order.order_date.strftime('%Y-%m-%d')
                if date_str not in revenue_by_date:
                    revenue_by_date[date_str] = 0
                revenue_by_date[date_str] += order.total_amount

            # Создаем список
            result = []
            for date_str in sorted(revenue_by_date.keys()):
                result.append({
                    'date': date_str,
                    'revenue': revenue_by_date[date_str]
                })

            return result
        except Exception as e:
            utils.show_error(None, f"Ошибка получения выручки: {str(e)}")
            return []


class AnalyticsDashboard(tk.Toplevel):
    """
    Панель аналитики с визуализацией данных.
    """

    def __init__(self, parent, db_manager):
        """
        Инициализация панели аналитики.
        """
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("Аналитика и отчеты")
        self.geometry("1000x700")
        self.resizable(True, True)

        utils.center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        self.analytics_manager = AnalyticsManager(db_manager)
        self.create_widgets()
        self.load_analytics()

    def create_widgets(self) -> None:
        """Создать виджеты панели аналитики."""
        # Панель инструментов
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(toolbar, text="Обновить данные", command=self.load_analytics).pack(side=tk.LEFT, padx=(0, 5))

        # Период анализа
        period_frame = ttk.Frame(toolbar)
        period_frame.pack(side=tk.RIGHT)

        ttk.Label(period_frame, text="Период (дней):").pack(side=tk.LEFT)
        self.period_var = tk.StringVar(value="30")
        period_entry = ttk.Entry(period_frame, textvariable=self.period_var, width=5)
        period_entry.pack(side=tk.LEFT, padx=(5, 0))

        # Основная область с отчетами
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Создаем текстовую область для отчетов
        self.text_area = tk.Text(main_frame, wrap=tk.WORD, font=("Courier", 10))
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.text_area.yview)
        self.text_area.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.text_area.yview)
        self.text_area.configure(yscrollcommand=scrollbar.set)

        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_analytics(self) -> None:
        """Загрузить и отобразить аналитику."""
        try:
            # Очищаем текстовую область
            self.text_area.delete(1.0, tk.END)

            # Получаем данные
            days = int(self.period_var.get()) if self.period_var.get().isdigit() else 30
            
            top_customers = self.analytics_manager.get_top_customers(5)
            orders_dynamic = self.analytics_manager.get_orders_dynamic(days)
            top_products = self.analytics_manager.get_top_products(5)
            revenue_data = self.analytics_manager.get_revenue_by_period(days)

            # Отображаем топ клиентов
            self.text_area.insert(tk.END, "="*50 + "\n")
            self.text_area.insert(tk.END, "ТОП 5 КЛИЕНТОВ ПО ЗАКАЗАМ\n")
            self.text_area.insert(tk.END, "="*50 + "\n\n")
            
            for i, customer in enumerate(top_customers, 1):
                self.text_area.insert(tk.END, f"{i}. {customer['customer_name']} - {customer['orders_count']} заказов\n")
            
            self.text_area.insert(tk.END, "\n")

            # Отображаем динамику заказов
            self.text_area.insert(tk.END, "="*50 + "\n")
            self.text_area.insert(tk.END, f"ДИНАМИКА ЗАКАЗОВ (ПОСЛЕДНИЕ {days} ДНЕЙ)\n")
            self.text_area.insert(tk.END, "="*50 + "\n\n")
            
            for item in orders_dynamic:
                self.text_area.insert(tk.END, f"{item['date']}: {item['orders_count']} заказов\n")
            
            self.text_area.insert(tk.END, "\n")

            # Отображаем топ товаров
            self.text_area.insert(tk.END, "="*50 + "\n")
            self.text_area.insert(tk.END, "ТОП 5 ТОВАРОВ ПО ЗАКАЗАМ\n")
            self.text_area.insert(tk.END, "="*50 + "\n\n")
            
            for i, product in enumerate(top_products, 1):
                self.text_area.insert(tk.END, f"{i}. {product['product_name']} - {product['orders_count']} заказов\n")
            
            self.text_area.insert(tk.END, "\n")

            # Отображаем выручку
            self.text_area.insert(tk.END, "="*50 + "\n")
            self.text_area.insert(tk.END, f"ДИНАМИКА ВЫРУЧКИ (ПОСЛЕДНИЕ {days} ДНЕЙ)\n")
            self.text_area.insert(tk.END, "="*50 + "\n\n")
            
            total_revenue = 0
            for item in revenue_data:
                self.text_area.insert(tk.END, f"{item['date']}: {item['revenue']:.2f} руб.\n")
                total_revenue += item['revenue']
            
            self.text_area.insert(tk.END, f"\nОбщая выручка за период: {total_revenue:.2f} руб.\n")

            # Общая статистика
            try:
                customers_count = len(self.db_manager.get_all_customers())
                products_count = len(self.db_manager.get_all_products())
                orders_count = len(self.db_manager.get_all_orders())
                
                self.text_area.insert(tk.END, "\n" + "="*50 + "\n")
                self.text_area.insert(tk.END, "ОБЩАЯ СТАТИСТИКА\n")
                self.text_area.insert(tk.END, "="*50 + "\n")
                self.text_area.insert(tk.END, f"Всего клиентов: {customers_count}\n")
                self.text_area.insert(tk.END, f"Всего товаров: {products_count}\n")
                self.text_area.insert(tk.END, f"Всего заказов: {orders_count}\n")
                
            except Exception as e:
                self.text_area.insert(tk.END, f"\nОшибка получения статистики: {str(e)}\n")

        except Exception as e:
            self.text_area.insert(tk.END, f"Ошибка загрузки аналитики: {str(e)}")

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        self.destroy()
