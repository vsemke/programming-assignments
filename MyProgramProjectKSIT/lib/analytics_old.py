"""
Модуль для визуализации и анализа данных системы заказов.
"""

import tkinter as tk
from tkinter import ttk
try:
    import pandas as pd
except ImportError:
    pd = None
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
import seaborn as sns
from collections import Counter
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

    def get_top_customers(self, limit: int = 5):
        """
        Получить топ клиентов по количеству заказов.

        Parameters
        ----------
        limit : int
            Количество клиентов для отображения

        Returns
        -------
        pd.DataFrame
            DataFrame с топ клиентами
        """
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        try:
            customers = self.db_manager.get_all_customers()
            orders = self.db_manager.get_all_orders()

            # Подсчитываем заказы по клиентам
            customer_orders = Counter(order.customer_id for order in orders)

            # Создаем DataFrame с данными клиентов и количеством заказов
            customers_data = []
            for customer in customers:
                customers_data.append({
                    'customer_id': customer.id,
                    'customer_name': customer.name,
                    'orders_count': customer_orders.get(customer.id, 0)
                })

            df = pd.DataFrame(customers_data)
            df = df.sort_values('orders_count', ascending=False).head(limit)

            return df
        except Exception as e:
            utils.show_error(None, f"Ошибка получения топ клиентов: {str(e)}")
            return pd.DataFrame()

    def get_orders_dynamic(self, days: int = 30):
        """
        Получить динамику заказов по датам.

        Parameters
        ----------
        days : int
            Количество дней для анализа

        Returns
        -------
        pd.DataFrame
            DataFrame с динамикой заказов
        """
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        try:
            orders = self.db_manager.get_all_orders()
            
            # Фильтруем заказы за последние дни
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_orders = [order for order in orders if order.order_date.date() >= cutoff_date.date()]

            # Группируем по датам
            orders_by_date = Counter(order.order_date.strftime('%Y-%m-%d') for order in recent_orders)

            # Создаем DataFrame
            dates = []
            counts = []
            for date_str in sorted(orders_by_date.keys()):
                dates.append(date_str)
                counts.append(orders_by_date[date_str])

            df = pd.DataFrame({
                'date': dates,
                'orders_count': counts
            })

            return df
        except Exception as e:
            utils.show_error(None, f"Ошибка получения динамики заказов: {str(e)}")
            return pd.DataFrame()

    def get_top_products(self, limit: int = 5):
        """
        Получить топ товаров по количеству заказов.

        Parameters
        ----------
        limit : int
            Количество товаров для отображения

        Returns
        -------
        pd.DataFrame
            DataFrame с топ товарами
        """
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        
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

            # Создаем DataFrame
            products_data = []
            for product in products:
                products_data.append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'orders_count': product_counts.get(product.id, 0)
                })

            df = pd.DataFrame(products_data)
            df = df.sort_values('orders_count', ascending=False).head(limit)

            return df
        except Exception as e:
            utils.show_error(None, f"Ошибка получения топ товаров: {str(e)}")
            return pd.DataFrame()

    def get_revenue_by_period(self, days: int = 30) -> pd.DataFrame:
        """
        Получить выручку по периодам.

        Parameters
        ----------
        days : int
            Количество дней для анализа

        Returns
        -------
        pd.DataFrame
            DataFrame с выручкой по периодам
        """
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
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

            # Создаем DataFrame
            dates = []
            revenues = []
            for date_str in sorted(revenue_by_date.keys()):
                dates.append(date_str)
                revenues.append(revenue_by_date[date_str])

            df = pd.DataFrame({
                'date': dates,
                'revenue': revenues
            })

            return df
        except Exception as e:
            utils.show_error(None, f"Ошибка получения выручки: {str(e)}")
            return pd.DataFrame()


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
        self.geometry("1200x800")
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

        # Основная область с графиками
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Создаем фигуру для matplotlib
        self.figure, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.canvas = FigureCanvasTkAgg(self.figure, main_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_analytics(self) -> None:
        """Загрузить и отобразить аналитику."""
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        if pd is None:
            utils.show_error(None, "Pandas не установлен")
            return pd.DataFrame()
        try:
            # Очищаем графики
            self.ax1.clear()
            self.ax2.clear()
            self.ax3.clear()
            self.ax4.clear()

            # Получаем данные
            days = int(self.period_var.get()) if self.period_var.get().isdigit() else 30
            
            top_customers = self.analytics_manager.get_top_customers(5)
            orders_dynamic = self.analytics_manager.get_orders_dynamic(days)
            top_products = self.analytics_manager.get_top_products(5)
            revenue_data = self.analytics_manager.get_revenue_by_period(days)

            # График топ клиентов
            if not top_customers.empty:
                self.ax1.bar(range(len(top_customers)), top_customers['orders_count'])
                self.ax1.set_xticks(range(len(top_customers)))
                self.ax1.set_xticklabels(top_customers['customer_name'], rotation=45, ha='right')
                self.ax1.set_title('Топ 5 клиентов по заказам')
                self.ax1.set_ylabel('Количество заказов')

            # График динамики заказов
            if not orders_dynamic.empty:
                orders_dynamic['date'] = pd.to_datetime(orders_dynamic['date'])
                self.ax2.plot(orders_dynamic['date'], orders_dynamic['orders_count'], marker='o')
                self.ax2.set_title('Динамика заказов')
                self.ax2.set_ylabel('Количество заказов')
                self.ax2.tick_params(axis='x', rotation=45)

            # График топ товаров
            if not top_products.empty:
                self.ax3.bar(range(len(top_products)), top_products['orders_count'])
                self.ax3.set_xticks(range(len(top_products)))
                self.ax3.set_xticklabels(top_products['product_name'], rotation=45, ha='right')
                self.ax3.set_title('Топ 5 товаров по заказам')
                self.ax3.set_ylabel('Количество заказов')

            # График выручки
            if not revenue_data.empty:
                revenue_data['date'] = pd.to_datetime(revenue_data['date'])
                self.ax4.plot(revenue_data['date'], revenue_data['revenue'], marker='o', color='green')
                self.ax4.set_title('Динамика выручки')
                self.ax4.set_ylabel('Выручка')
                self.ax4.tick_params(axis='x', rotation=45)

            plt.tight_layout()
            self.canvas.draw()

        except Exception as e:
            utils.show_error(self, f"Ошибка загрузки аналитики: {str(e)}")

    def _on_closing(self) -> None:
        """Обработчик закрытия окна."""
        plt.close(self.figure)
        self.destroy()
