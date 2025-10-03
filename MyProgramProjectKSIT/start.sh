#!/bin/bash

# Универсальный скрипт запуска приложения MyProgramProjectKSIT
# Автоматически определяет путь проекта и управляет виртуальным окружением

# Цвета для красивого вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Определяем путь к проекту автоматически
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
PYTHON_SCRIPT="$PROJECT_DIR/main.py"

# Функция для вывода заголовка
show_header() {
    clear
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${WHITE}${BOLD}                          MyProgramProjectKSIT                               ${NC}${CYAN}║${NC}"
    echo -e "${CYAN}║${WHITE}${BOLD}                    Система управления заказами                             ${NC}${CYAN}║${NC}"
    echo -e "${CYAN}╠══════════════════════════════════════════════════════════════════════════════╣${NC}"
    echo -e "${CYAN}║${YELLOW} Путь проекта: ${WHITE}$(basename "$PROJECT_DIR")${NC}${CYAN}                                           ║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════════════════════╝${NC}"
    echo
}

# Функция для показа главного меню
show_menu() {
    echo -e "${WHITE}${BOLD}┌─────────────────────────────────────────────────────────────────────────────┐${NC}"
    echo -e "${WHITE}${BOLD}│                              ГЛАВНОЕ МЕНЮ                                  │${NC}"
    echo -e "${WHITE}${BOLD}├─────────────────────────────────────────────────────────────────────────────┤${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}1.${NC} ${WHITE}Запустить приложение${NC}                                              ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}2.${NC} ${WHITE}Проверить статус виртуального окружения${NC}                          ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}3.${NC} ${WHITE}Создать/обновить виртуальное окружение${NC}                           ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}4.${NC} ${WHITE}Установить зависимости${NC}                                           ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}5.${NC} ${WHITE}Активировать виртуальное окружение (bash)${NC}                       ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}6.${NC} ${WHITE}Деактивировать виртуальное окружение${NC}                             ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${GREEN}${BOLD}7.${NC} ${WHITE}Показать информацию о проекте${NC}                                    ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${RED}${BOLD}0.${NC} ${WHITE}Выход${NC}                                                             ${WHITE}│${NC}"
    echo -e "${WHITE}${BOLD}└─────────────────────────────────────────────────────────────────────────────┘${NC}"
    echo
    echo -ne "${YELLOW}${BOLD}Выберите пункт меню [0-7]: ${NC}"
}

# Функция для проверки виртуального окружения
check_venv() {
    echo -e "${BLUE}${BOLD}Проверка виртуального окружения...${NC}"
    echo
    
    if [ -d "$VENV_DIR" ]; then
        echo -e "${GREEN}✓ Виртуальное окружение найдено: ${WHITE}$VENV_DIR${NC}"
        
        if [ -f "$VENV_DIR/bin/activate" ]; then
            echo -e "${GREEN}✓ Скрипт активации найден${NC}"
            
            # Проверяем Python в venv
            if [ -f "$VENV_DIR/bin/python" ]; then
                echo -e "${GREEN}✓ Python найден в виртуальном окружении${NC}"
                PYTHON_VERSION=$("$VENV_DIR/bin/python" --version 2>&1)
                echo -e "${CYAN}  Версия Python: ${WHITE}$PYTHON_VERSION${NC}"
            else
                echo -e "${RED}✗ Python не найден в виртуальном окружении${NC}"
                return 1
            fi
            
            # Проверяем установленные пакеты
            if [ -f "$VENV_DIR/bin/pip" ]; then
                echo -e "${GREEN}✓ pip найден${NC}"
                PACKAGES_COUNT=$("$VENV_DIR/bin/pip" list 2>/dev/null | wc -l)
                echo -e "${CYAN}  Установлено пакетов: ${WHITE}$((PACKAGES_COUNT - 2))${NC}"
            else
                echo -e "${YELLOW}⚠ pip не найден${NC}"
            fi
        else
            echo -e "${RED}✗ Скрипт активации не найден${NC}"
            return 1
        fi
    else
        echo -e "${RED}✗ Виртуальное окружение не найдено${NC}"
        return 1
    fi
    
    return 0
}

# Функция для создания виртуального окружения
create_venv() {
    echo -e "${BLUE}${BOLD}Создание виртуального окружения...${NC}"
    echo
    
    # Удаляем старое окружение если есть
    if [ -d "$VENV_DIR" ]; then
        echo -e "${YELLOW}Удаление старого виртуального окружения...${NC}"
        rm -rf "$VENV_DIR"
    fi
    
    # Создаем новое окружение
    echo -e "${CYAN}Создание нового виртуального окружения...${NC}"
    python3 -m venv "$VENV_DIR"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Виртуальное окружение создано успешно${NC}"
        
        # Обновляем pip
        echo -e "${CYAN}Обновление pip...${NC}"
        "$VENV_DIR/bin/python" -m pip install --upgrade pip
        
        return 0
    else
        echo -e "${RED}✗ Ошибка создания виртуального окружения${NC}"
        return 1
    fi
}

# Функция для установки зависимостей
install_dependencies() {
    echo -e "${BLUE}${BOLD}Установка зависимостей...${NC}"
    echo
    
    if [ ! -d "$VENV_DIR" ]; then
        echo -e "${RED}✗ Виртуальное окружение не найдено. Создайте его сначала.${NC}"
        return 1
    fi
    
    # Проверяем requirements.txt
    if [ -f "$PROJECT_DIR/requirements.txt" ]; then
        echo -e "${CYAN}Установка зависимостей из requirements.txt...${NC}"
        "$VENV_DIR/bin/pip" install -r "$PROJECT_DIR/requirements.txt"
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ Зависимости установлены успешно${NC}"
        else
            echo -e "${RED}✗ Ошибка установки зависимостей${NC}"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠ Файл requirements.txt не найден${NC}"
        echo -e "${CYAN}Установка базовых зависимостей...${NC}"
        
        # Устанавливаем основные пакеты
        "$VENV_DIR/bin/pip" install tkinter || true
        "$VENV_DIR/bin/pip" install matplotlib || true
        "$VENV_DIR/bin/pip" install pandas || true
        "$VENV_DIR/bin/pip" install networkx || true
        "$VENV_DIR/bin/pip" install seaborn || true
        
        echo -e "${GREEN}✓ Базовые зависимости установлены${NC}"
    fi
    
    return 0
}

# Функция для запуска приложения
run_application() {
    echo -e "${BLUE}${BOLD}Запуск приложения...${NC}"
    echo
    
    # Проверяем виртуальное окружение
    if ! check_venv > /dev/null 2>&1; then
        echo -e "${RED}✗ Виртуальное окружение не готово${NC}"
        echo -e "${YELLOW}Хотите создать его автоматически? [y/N]: ${NC}"
        read -n 1 -r
        echo
        
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            create_venv
            if [ $? -eq 0 ]; then
                install_dependencies
            else
                return 1
            fi
        else
            return 1
        fi
    fi
    
    # Проверяем главный файл
    if [ ! -f "$PYTHON_SCRIPT" ]; then
        echo -e "${RED}✗ Файл main.py не найден: $PYTHON_SCRIPT${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✓ Все проверки пройдены${NC}"
    echo -e "${CYAN}Запуск приложения...${NC}"
    echo
    
    # Запускаем приложение
    cd "$PROJECT_DIR"
    source "$VENV_DIR/bin/activate"
    python "$PYTHON_SCRIPT"
    
    echo
    echo -e "${CYAN}Приложение завершено${NC}"
}

# Функция для активации виртуального окружения
activate_venv() {
    echo -e "${BLUE}${BOLD}Активация виртуального окружения...${NC}"
    echo
    
    if [ ! -d "$VENV_DIR" ]; then
        echo -e "${RED}✗ Виртуальное окружение не найдено${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✓ Запуск новой bash-сессии с активированным окружением${NC}"
    echo -e "${YELLOW}Для выхода используйте команду 'exit'${NC}"
    echo
    
    cd "$PROJECT_DIR"
    bash --rcfile <(echo ". ~/.bashrc; source '$VENV_DIR/bin/activate'; echo -e '${GREEN}Виртуальное окружение активировано!${NC}'; echo -e '${CYAN}Текущий каталог: $(pwd)${NC}'")
}

# Функция для деактивации виртуального окружения
deactivate_venv() {
    echo -e "${BLUE}${BOLD}Деактивация виртуального окружения...${NC}"
    echo
    
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        deactivate 2>/dev/null || true
        echo -e "${GREEN}✓ Виртуальное окружение деактивировано${NC}"
    else
        echo -e "${YELLOW}⚠ Виртуальное окружение не активно${NC}"
    fi
}

# Функция для показа информации о проекте
show_project_info() {
    echo -e "${BLUE}${BOLD}Информация о проекте:${NC}"
    echo
    echo -e "${WHITE}${BOLD}┌─────────────────────────────────────────────────────────────────────────────┐${NC}"
    echo -e "${WHITE}${BOLD}│                            ИНФОРМАЦИЯ О ПРОЕКТЕ                            │${NC}"
    echo -e "${WHITE}${BOLD}├─────────────────────────────────────────────────────────────────────────────┤${NC}"
    echo -e "${WHITE}│ ${CYAN}Название:${NC} ${WHITE}MyProgramProjectKSIT - Система управления заказами${NC}          ${WHITE}│${NC}"
    echo -e "${WHITE}│ ${CYAN}Путь проекта:${NC} ${WHITE}$PROJECT_DIR${NC}"
    echo -e "${WHITE}│ ${CYAN}Виртуальное окружение:${NC} ${WHITE}$VENV_DIR${NC}"
    echo -e "${WHITE}│ ${CYAN}Главный файл:${NC} ${WHITE}$PYTHON_SCRIPT${NC}"
    echo -e "${WHITE}${BOLD}├─────────────────────────────────────────────────────────────────────────────┤${NC}"
    
    # Проверяем файлы проекта
    echo -e "${WHITE}│ ${YELLOW}${BOLD}Файлы проекта:${NC}                                                        ${WHITE}│${NC}"
    
    if [ -f "$PROJECT_DIR/main.py" ]; then
        echo -e "${WHITE}│ ${GREEN}✓${NC} main.py                                                               ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${RED}✗${NC} main.py                                                               ${WHITE}│${NC}"
    fi
    
    if [ -f "$PROJECT_DIR/models.py" ]; then
        echo -e "${WHITE}│ ${GREEN}✓${NC} models.py                                                             ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${RED}✗${NC} models.py                                                             ${WHITE}│${NC}"
    fi
    
    if [ -f "$PROJECT_DIR/db.py" ]; then
        echo -e "${WHITE}│ ${GREEN}✓${NC} db.py                                                                 ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${RED}✗${NC} db.py                                                                 ${WHITE}│${NC}"
    fi
    
    if [ -f "$PROJECT_DIR/gui.py" ]; then
        echo -e "${WHITE}│ ${GREEN}✓${NC} gui.py                                                                ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${RED}✗${NC} gui.py                                                                ${WHITE}│${NC}"
    fi
    
    if [ -d "$PROJECT_DIR/lib" ]; then
        LIB_FILES=$(find "$PROJECT_DIR/lib" -name "*.py" | wc -l)
        echo -e "${WHITE}│ ${GREEN}✓${NC} lib/ (${WHITE}$LIB_FILES${NC} файлов)                                                    ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${RED}✗${NC} lib/                                                                  ${WHITE}│${NC}"
    fi
    
    if [ -d "$PROJECT_DIR/data" ]; then
        echo -e "${WHITE}│ ${GREEN}✓${NC} data/                                                                 ${WHITE}│${NC}"
    else
        echo -e "${WHITE}│ ${YELLOW}⚠${NC} data/                                                                 ${WHITE}│${NC}"
    fi
    
    echo -e "${WHITE}${BOLD}└─────────────────────────────────────────────────────────────────────────────┘${NC}"
    echo
    
    # Показываем статус виртуального окружения
    echo -e "${YELLOW}${BOLD}Статус виртуального окружения:${NC}"
    check_venv
}

# Функция для паузы
pause() {
    echo
    echo -ne "${YELLOW}Нажмите Enter для продолжения...${NC}"
    read
}

# Основной цикл программы
main() {
    while true; do
        show_header
        show_menu
        
        read -n 1 -r choice
        echo
        echo
        
        case $choice in
            1)
                run_application
                pause
                ;;
            2)
                check_venv
                pause
                ;;
            3)
                create_venv
                pause
                ;;
            4)
                install_dependencies
                pause
                ;;
            5)
                activate_venv
                pause
                ;;
            6)
                deactivate_venv
                pause
                ;;
            7)
                show_project_info
                pause
                ;;
            0)
                echo -e "${GREEN}${BOLD}До свидания!${NC}"
                exit 0
                ;;
            *)
                echo -e "${RED}Неверный выбор. Попробуйте снова.${NC}"
                sleep 1
                ;;
        esac
    done
}

# Проверяем, что скрипт запущен не из другого скрипта
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
