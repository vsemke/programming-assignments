"""
Общие утилиты для приложения.
"""

import tkinter as tk
from tkinter import messagebox


def show_error(parent, message: str) -> None:
    """
    Показать диалог ошибки.
    
    Parameters
    ----------
    parent : tk.Widget
        Родительский виджет
    message : str
        Сообщение об ошибке
    """
    messagebox.showerror("Ошибка", message)


def show_info(parent, message: str) -> None:
    """
    Показать информационный диалог.
    
    Parameters
    ----------
    parent : tk.Widget
        Родительский виджет
    message : str
        Информационное сообщение
    """
    messagebox.showinfo("Информация", message)


def show_warning(parent, message: str) -> None:
    """
    Показать диалог предупреждения.
    
    Parameters
    ----------
    parent : tk.Widget
        Родительский виджет
    message : str
        Предупреждение
    """
    messagebox.showwarning("Предупреждение", message)


def validate_email(email: str) -> bool:
    """
    Валидация email адреса.
    
    Parameters
    ----------
    email : str
        Email адрес для проверки
        
    Returns
    -------
    bool
        True если email валиден, False иначе
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone: str) -> bool:
    """
    Валидация номера телефона.
    
    Parameters
    ----------
    phone : str
        Номер телефона для проверки
        
    Returns
    -------
    bool
        True если телефон валиден, False иначе
    """
    import re
    # Убираем все нецифровые символы кроме +
    clean_phone = re.sub(r'[^\d+]', '', phone)
    
    # Проверяем, что номер начинается с +7 или 7 или 8
    if clean_phone.startswith('+7'):
        clean_phone = clean_phone[2:]
    elif clean_phone.startswith('7') or clean_phone.startswith('8'):
        clean_phone = clean_phone[1:]
    
    # Проверяем длину (10 цифр для России)
    return len(clean_phone) == 10 and clean_phone.isdigit()


def center_window(window: tk.Tk) -> None:
    """
    Центрировать окно на экране.
    
    Parameters
    ----------
    window : tk.Tk
        Окно для центрирования
    """
    window.update_idletasks()
    
    # Получаем размеры экрана
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    
    # Получаем размеры окна
    window_width = window.winfo_width()
    window_height = window.winfo_height()
    
    # Вычисляем позицию для центрирования
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    
    # Устанавливаем позицию окна
    window.geometry(f"{window_width}x{window_height}+{x}+{y}")

def show_question(parent, message: str) -> bool:
    """
    Показать диалог вопроса с ответом Да/Нет.
    
    Parameters
    ----------
    parent : tk.Widget
        Родительский виджет
    message : str
        Вопрос
        
    Returns
    -------
    bool
        True если пользователь нажал Да, False иначе
    """
    return messagebox.askyesno("Вопрос", message)
