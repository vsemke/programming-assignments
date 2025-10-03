"""
Модуль для управления конфигурацией приложения.
Сохраняет настройки в config.ini в директории data.
"""
import os
import configparser
from pathlib import Path

class ConfigManager:
    """Класс для работы с конфигурацией приложения."""
    
    def __init__(self, config_path: str = "data/config.ini"):
        """
        Инициализация менеджера конфигурации.
        
        Args:
            config_path: Путь к файлу конфигурации
        """
        self.config_path = config_path
        self.config = configparser.ConfigParser()
        
        # Создаем директорию, если её нет
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        # Загружаем конфигурацию
        self.load_config()
    
    def load_config(self) -> None:
        """Загружает конфигурацию из файла или создает новую."""
        if os.path.exists(self.config_path):
            self.config.read(self.config_path)
        else:
            # Создаем секцию по умолчанию в памяти, но НЕ сохраняем файл
            self.config['DEFAULT'] = {
                'database_type': 'sqlite',  # sqlite, json, csv
                'test_data': 'false',       # загружать ли тестовые данные
                'last_mode': 'normal'       # последний выбранный режим
            }
    
    def save_config(self) -> None:
        """Сохраняет текущую конфигурацию в файл."""
        with open(self.config_path, 'w') as configfile:
            self.config.write(configfile)
    
    def get(self, key: str, default=None):
        """Получает значение настройки."""
        return self.config['DEFAULT'].get(key, default)
    
    def set(self, key: str, value) -> None:
        """Устанавливает значение настройки и сохраняет конфиг."""
        self.config['DEFAULT'][key] = str(value).lower()
        self.save_config()
    
    def get_database_type(self) -> str:
        """Возвращает тип базы данных."""
        return self.get('database_type', 'sqlite')
    
    def set_database_type(self, db_type: str) -> None:
        """Устанавливает тип базы данных."""
        self.set('database_type', db_type)
    
    def get_test_data_flag(self) -> bool:
        """Возвращает флаг загрузки тестовых данных."""
        return self.get('test_data', 'false').lower() == 'true'
    
    def set_test_data_flag(self, flag: bool) -> None:
        """Устанавливает флаг загрузки тестовых данных."""
        self.set('test_data', 'true' if flag else 'false')
    
    def get_last_mode(self) -> str:
        """Возвращает последний выбранный режим работы."""
        return self.get('last_mode', 'normal')
    
    def set_last_mode(self, mode: str) -> None:
        """Устанавливает последний выбранный режим работы."""
        self.set('last_mode', mode)

# Глобальный экземпляр конфигурации создается только при необходимости
config_manager = None

def get_config_manager():
    """Получить глобальный экземпляр ConfigManager."""
    global config_manager
    if config_manager is None:
        config_manager = ConfigManager()
    return config_manager

def is_config_valid(config_path="data/config.ini"):
    """
    Проверяет существование и корректность конфигурационного файла.
    
    Returns:
        bool: True если файл существует и имеет правильную структуру
    """
    if not os.path.exists(config_path):
        return False
    
    try:
        config = configparser.ConfigParser()
        config.read(config_path)
        
        # Проверяем наличие секции DEFAULT
        if not config.has_section('DEFAULT'):
            return False
        
        # Проверяем наличие обязательных ключей
        required_keys = ['database_type', 'test_data', 'last_mode']
        for key in required_keys:
            if not config.has_option('DEFAULT', key):
                return False
        
        # Проверяем корректность значений
        db_type = config.get('DEFAULT', 'database_type')
        if db_type not in ['sqlite', 'file']:
            return False
        
        test_data = config.get('DEFAULT', 'test_data').lower()
        if test_data not in ['true', 'false']:
            return False
        
        return True
        
    except Exception:
        return False
