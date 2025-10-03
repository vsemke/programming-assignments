"""
Модуль для операций импорта/экспорта данных.
Предоставляет функции для диалогов импорта и экспорта данных.
"""
import os
import json
import csv
from tkinter import filedialog, messagebox
from typing import Optional, List, Dict, Any, Union

class DataOperations:
    """Класс для операций с данными (импорт/экспорт)."""
    
    @staticmethod
    def export_data_dialog(parent, db_manager, entity_type: str) -> bool:
        """
        Открывает диалоговое окно для экспорта данных.
        
        Args:
            parent: Родительское окно
            db_manager: Менеджер базы данных
            entity_type: Тип сущности ('customers', 'products', 'orders')
            
        Returns:
            bool: True если экспорт успешен, иначе False
        """
        try:
            # Запрашиваем у пользователя путь для сохранения файла
            file_path = filedialog.asksaveasfilename(
                parent=parent,
                defaultextension=".csv",
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("All files", "*.*")
                ],
                title=f"Экспорт {entity_type} в файл"
            )
            
            if not file_path:
                return False
                
            # Выполняем экспорт
            success = db_manager.export_to_csv(entity_type, file_path)
            
            if success:
                messagebox.showinfo(
                    "Экспорт завершен",
                    f"Данные успешно экспортированы в файл:\n{file_path}",
                    parent=parent
                )
            else:
                messagebox.showerror(
                    "Ошибка экспорта",
                    "Не удалось экспортировать данные. Проверьте логи для получения дополнительной информации.",
                    parent=parent
                )
                
            return success
            
        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Произошла ошибка при экспорте данных: {str(e)}",
                parent=parent
            )
            return False
    
    @staticmethod
    def import_data_dialog(parent, db_manager, entity_type: str) -> bool:
        """
        Открывает диалоговое окно для импорта данных.
        
        Args:
            parent: Родительское окно
            db_manager: Менеджер базы данных
            entity_type: Тип сущности ('customers', 'products', 'orders')
            
        Returns:
            bool: True если импорт успешен, иначе False
        """
        try:
            # Запрашиваем у пользователя файл для импорта
            file_path = filedialog.askopenfilename(
                parent=parent,
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("All files", "*.*")
                ],
                title=f"Импорт {entity_type} из файла"
            )
            
            if not file_path or not os.path.exists(file_path):
                return False
                
            # Запрашиваем подтверждение
            if not messagebox.askyesno(
                "Подтверждение",
                f"Вы уверены, что хотите импортировать данные из файла?\n{file_path}",
                parent=parent
            ):
                return False
            
            # Выполняем импорт
            count = db_manager.import_from_csv(entity_type, file_path)
            
            if count > 0:
                messagebox.showinfo(
                    "Импорт завершен",
                    f"Успешно импортировано {count} записей.",
                    parent=parent
                )
                return True
            else:
                messagebox.showwarning(
                    "Импорт не выполнен",
                    "Не удалось импортировать данные. Возможно, файл пуст или имеет неверный формат.",
                    parent=parent
                )
                return False
                
        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Произошла ошибка при импорте данных: {str(e)}",
                parent=parent
            )
            return False

# Создаем экземпляр для использования в других модулях
data_operations = DataOperations()
