"""
analysis.py
Функции анализа и визуализации данных для проекта.

Модуль использует pandas, matplotlib, seaborn и networkx и интегрируется с
`db.py` через `DatabaseManager` для получения данных о клиентах, товарах и заказах.

Все публичные функции содержат docstring в формате numpydoc.
"""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Set, Tuple

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import seaborn as sns

# Ленивая загрузка: импортируем типы только для аннотаций
try:
    from db import DatabaseManager
    from models import Customer, Product, Order, DiscountOrder
except Exception:  # pragma: no cover - аннотации на случай изолированного запуска
    DatabaseManager = object  # type: ignore
    Customer = object  # type: ignore
    Product = object  # type: ignore
    Order = object  # type: ignore
    DiscountOrder = object  # type: ignore


def _safe_to_datetime(value: str) -> Optional[datetime]:
    """Безопасно преобразовать строку в datetime.

    Parameters
    ----------
    value : str
        ISO-строка даты.

    Returns
    -------
    Optional[datetime]
        Объект даты или None при ошибке.
    """
    try:
        return datetime.fromisoformat(value)
    except Exception:
        return None


def _extract_city(address: str) -> str:
    """Грубое извлечение города из адреса.

    Логика: берём первый сегмент до запятой или первое слово, убираем цифры.

    Parameters
    ----------
    address : str
        Полный адрес.

    Returns
    -------
    str
        Предполагаемое название города (или пустая строка).
    """
    if not isinstance(address, str) or not address.strip():
        return ""
    head = address.split(",")[0].strip()
    head = re.sub(r"\d+", "", head).strip()
    return head


def _orders_to_dataframe(orders: List[Order]) -> pd.DataFrame:
    """Преобразовать список заказов в DataFrame.

    Parameters
    ----------
    orders : list of Order
        Список заказов.

    Returns
    -------
    pandas.DataFrame
        Таблица с колонками: id, customer_id, date, total_cost, product_count, discount_percent.
    """
    rows: List[Dict] = []
    for order in orders or []:
        try:
            rows.append(
                {
                    "id": getattr(order, "id", None),
                    "customer_id": getattr(order, "customer_id", None),
                    "date": getattr(order, "date", None),
                    "total_cost": getattr(order, "total_cost", 0.0),
                    "product_count": getattr(order, "get_product_count", lambda: 0)(),
                    "discount_percent": getattr(order, "discount_percent", 0.0),
                }
            )
        except Exception:
            continue
    df = pd.DataFrame(rows)
    if not df.empty:
        if not pd.api.types.is_datetime64_any_dtype(df["date"]) and "date" in df:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def _customers_to_dataframe(customers: List[Customer]) -> pd.DataFrame:
    """Преобразовать список клиентов в DataFrame.

    Parameters
    ----------
    customers : list of Customer
        Список клиентов.

    Returns
    -------
    pandas.DataFrame
        Таблица с колонками: id, name, email, phone, address, city.
    """
    rows: List[Dict] = []
    for c in customers or []:
        try:
            address = getattr(c, "address", "")
            rows.append(
                {
                    "id": getattr(c, "id", None),
                    "name": getattr(c, "name", ""),
                    "email": getattr(c, "email", ""),
                    "phone": getattr(c, "phone", ""),
                    "address": address,
                    "city": _extract_city(address),
                }
            )
        except Exception:
            continue
    return pd.DataFrame(rows)


def get_top_customers_by_orders(db_manager: DatabaseManager, top_n: int = 5, use_custom_sort: bool = True) -> pd.DataFrame:
    """Получить топ-N клиентов по количеству заказов.

    Включает пользовательскую сортировку на основе лямбда-выражений.

    Parameters
    ----------
    db_manager : DatabaseManager
        Экземпляр менеджера базы данных.
    top_n : int, optional
        Количество записей в топе, по умолчанию 5.
    use_custom_sort : bool, optional
        Если True, используется собственная сортировка (через `sorted` и `lambda`).
        Если False, используется сортировка средствами pandas.

    Returns
    -------
    pandas.DataFrame
        Таблица с колонками: customer_id, order_count.

    Raises
    ------
    ValueError
        Если `top_n` < 1.
    """
    if top_n < 1:
        raise ValueError("top_n должен быть >= 1")

    try:
        orders = db_manager.get_all_orders()
        if not orders:
            return pd.DataFrame(columns=["customer_id", "order_count"])  # пустой результат

        counts: Dict[int, int] = defaultdict(int)
        for order in orders:
            try:
                counts[getattr(order, "customer_id")] += 1
            except Exception:
                continue

        items: List[Tuple[int, int]] = list(counts.items())

        if use_custom_sort:
            # Собственная сортировка по количеству заказов по убыванию, затем по customer_id возр.
            items = sorted(items, key=lambda x: (-x[1], x[0]))
        else:
            df = pd.DataFrame(items, columns=["customer_id", "order_count"])
            df = df.sort_values(["order_count", "customer_id"], ascending=[False, True])
            return df.head(top_n).reset_index(drop=True)

        top_items = items[:top_n]
        return pd.DataFrame(top_items, columns=["customer_id", "order_count"])  # type: ignore
    except Exception:
        # Любая ошибка — вернуть пустую таблицу
        return pd.DataFrame(columns=["customer_id", "order_count"])  # type: ignore


def plot_orders_over_time(db_manager: DatabaseManager, ax: Optional[plt.Axes] = None) -> Optional[plt.Axes]:
    """Построить график динамики количества заказов по датам.

    Parameters
    ----------
    db_manager : DatabaseManager
        Экземпляр менеджера базы данных.
    ax : matplotlib.axes.Axes, optional
        Существующая ось для отрисовки. Если не указана — создаётся новая фигура.

    Returns
    -------
    matplotlib.axes.Axes or None
        Ось графика или None при отсутствии данных/ошибке.
    """
    try:
        orders = db_manager.get_all_orders()
        df = _orders_to_dataframe(orders)
        if df.empty or df["date"].isna().all():
            return None

        daily = (
            df.assign(date=df["date"].dt.date)
              .groupby("date")
              .size()
              .reset_index(name="order_count")
              .sort_values("date")
        )
        if daily.empty:
            return None

        if ax is None:
            _, ax = plt.subplots(figsize=(8, 4))
        sns.lineplot(data=daily, x="date", y="order_count", marker="o", ax=ax)
        ax.set_title("Динамика количества заказов по датам")
        ax.set_xlabel("Дата")
        ax.set_ylabel("Количество заказов")
        ax.grid(True, alpha=0.3)
        return ax
    except Exception:
        return None


def build_customer_graph(
    db_manager: DatabaseManager,
    mode: str = "products",
) -> nx.Graph:
    """Построить граф связей клиентов.

    Два режима:
    - "products": ребро между клиентами, если они заказывали хотя бы один общий товар.
    - "geography": ребро между клиентами из одного города (грубое извлечение города).

    Parameters
    ----------
    db_manager : DatabaseManager
        Экземпляр менеджера базы данных.
    mode : {"products", "geography"}, optional
        Режим построения графа, по умолчанию "products".

    Returns
    -------
    networkx.Graph
        Ненаправленный граф клиентов.
    """
    G = nx.Graph()
    try:
        customers = db_manager.get_all_customers() or []
        for c in customers:
            try:
                G.add_node(getattr(c, "id"), name=getattr(c, "name", ""), city=_extract_city(getattr(c, "address", "")))
            except Exception:
                continue

        if mode == "geography":
            df_c = _customers_to_dataframe(customers)
            if df_c.empty:
                return G
            grouped = df_c.groupby("city")
            for _, group in grouped:
                ids = group["id"].dropna().astype(int).tolist()
                for i in range(len(ids)):
                    for j in range(i + 1, len(ids)):
                        G.add_edge(ids[i], ids[j], relation="same_city")
            return G

        # mode == "products"
        orders = db_manager.get_all_orders() or []
        # Карта: товар_id -> множество customer_id
        product_to_customers: Dict[int, Set[int]] = defaultdict(set)
        for order in orders:
            try:
                cid = getattr(order, "customer_id")
                for p in getattr(order, "products", []) or []:
                    pid = getattr(p, "id", None)
                    if pid is not None:
                        product_to_customers[int(pid)].add(int(cid))
            except Exception:
                continue

        for _, cids in product_to_customers.items():
            clist = sorted(cids)
            for i in range(len(clist)):
                for j in range(i + 1, len(clist)):
                    u, v = clist[i], clist[j]
                    if G.has_edge(u, v):
                        # аккумулируем количество общих товаров
                        G[u][v]["shared_products"] = G[u][v].get("shared_products", 1) + 1
                    else:
                        G.add_edge(u, v, relation="shared_products", shared_products=1)
        return G
    except Exception:
        return G


def traverse_graph_recursive(graph: nx.Graph, start: int, visited: Optional[Set[int]] = None) -> List[int]:
    """Рекурсивный обход графа в глубину (DFS) от стартовой вершины.

    Parameters
    ----------
    graph : networkx.Graph
        Ненаправленный граф клиентов.
    start : int
        Идентификатор стартовой вершины (customer_id).
    visited : set of int, optional
        Набор уже посещённых вершин (для рекурсии).

    Returns
    -------
    list of int
        Порядок посещения вершин.
    """
    if visited is None:
        visited = set()
    order: List[int] = []

    def _dfs(u: int) -> None:
        if u in visited:
            return
        visited.add(u)
        order.append(u)
        for v in graph.neighbors(u):
            _dfs(v)

    try:
        if start in graph:
            _dfs(start)
    except Exception:
        return order
    return order


__all__ = [
    "get_top_customers_by_orders",
    "plot_orders_over_time",
    "build_customer_graph",
    "traverse_graph_recursive",
]

