@echo off

REM Рабочая версия start.cmd без проблем кодировки
chcp 1251 >nul 2>&1

set "LOG_FILE=%~dp0start_working.log"
echo ==================== РАБОЧАЯ ВЕРСИЯ ==================== > "%LOG_FILE%"
echo Время запуска: %DATE% %TIME% >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

echo [DEBUG] Запуск рабочей версии start.cmd
echo [DEBUG] Запуск рабочей версии start.cmd >> "%LOG_FILE%"

REM Включение расширений
setlocal EnableDelayedExpansion EnableExtensions
if errorlevel 1 (
    echo [DEBUG] ОШИБКА: Не удалось включить расширения!
    echo [DEBUG] ОШИБКА: Не удалось включить расширения! >> "%LOG_FILE%"
    pause
    exit /b 1
)

echo [DEBUG] Расширения включены успешно
echo [DEBUG] Расширения включены успешно >> "%LOG_FILE%"

REM Определяем пути проекта
set "PROJECT_DIR=%~dp0"
set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"
set "VENV_DIR=%PROJECT_DIR%\venv"
set "PYTHON_SCRIPT=%PROJECT_DIR%\main.py"

echo [DEBUG] PROJECT_DIR = %PROJECT_DIR%
echo [DEBUG] PROJECT_DIR = %PROJECT_DIR% >> "%LOG_FILE%"

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [DEBUG] ОШИБКА: Python не найден!
    echo [DEBUG] ОШИБКА: Python не найден! >> "%LOG_FILE%"
    echo.
    echo ОШИБКА: Python не найден в системе!
    echo Установите Python с https://python.org
    echo.
    pause
    exit /b 1
) else (
    echo [DEBUG] Python найден в системе
    echo [DEBUG] Python найден в системе >> "%LOG_FILE%"
)

echo [DEBUG] Инициализация завершена
echo [DEBUG] Инициализация завершена >> "%LOG_FILE%"

REM Запуск основной программы
call :main

echo [DEBUG] Программа завершена
echo [DEBUG] Программа завершена >> "%LOG_FILE%"
echo ==================== КОНЕЦ ==================== >> "%LOG_FILE%"

pause
exit /b 0

REM Функция заголовка (упрощенная)
:show_header
echo [DEBUG] Показ заголовка
echo [DEBUG] Показ заголовка >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                          MyProgramProjectKSIT
echo                    Система управления заказами
echo ================================================================================
for %%F in ("%PROJECT_DIR%") do set "PROJECT_NAME=%%~nxF"
echo  Путь проекта: !PROJECT_NAME!
echo ================================================================================
echo.
goto :eof

REM Функция меню (упрощенная)
:show_menu
echo [DEBUG] Показ меню
echo [DEBUG] Показ меню >> "%LOG_FILE%"
echo.
echo --------------------------------------------------------------------------------
echo                              ГЛАВНОЕ МЕНЮ
echo --------------------------------------------------------------------------------
echo  1. Запустить приложение
echo  2. Проверить статус виртуального окружения
echo  3. Создать/обновить виртуальное окружение
echo  4. Установить зависимости
echo  5. Активировать виртуальное окружение
echo  6. Деактивировать виртуальное окружение
echo  7. Показать информацию о проекте
echo  0. Выход
echo --------------------------------------------------------------------------------
echo.
set /p "choice=Выберите пункт меню [0-7]: "
echo [DEBUG] Получен выбор: "%choice%"
echo [DEBUG] Получен выбор: "%choice%" >> "%LOG_FILE%"
goto :eof

REM Функция проверки статуса виртуального окружения
:check_venv
echo [DEBUG] Проверка статуса виртуального окружения
echo [DEBUG] Проверка статуса виртуального окружения >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                      СТАТУС ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
echo ================================================================================
echo.

if exist "%VENV_DIR%" (
    echo [+] Виртуальное окружение найдено: %VENV_DIR%
    
    if exist "%VENV_DIR%\Scripts\activate.bat" (
        echo [+] Скрипт активации найден
        
        if exist "%VENV_DIR%\Scripts\python.exe" (
            echo [+] Python найден в виртуальном окружении
            "%VENV_DIR%\Scripts\python.exe" --version 2>nul
            if !errorlevel! equ 0 (
                for /f "tokens=*" %%i in ('"%VENV_DIR%\Scripts\python.exe" --version 2^>^&1') do echo     Версия Python: %%i
            ) else (
                echo [-] Python поврежден в виртуальном окружении
            )
        ) else (
            echo [-] Python не найден в виртуальном окружении
        )
        
        if exist "%VENV_DIR%\Scripts\pip.exe" (
            echo [+] pip найден
            "%VENV_DIR%\Scripts\pip.exe" --version >nul 2>&1
            if !errorlevel! equ 0 (
                for /f %%i in ('"%VENV_DIR%\Scripts\pip.exe" list 2^>nul ^| find /c /v ""') do (
                    set /a "packages_count=%%i-2"
                    if !packages_count! lss 0 set "packages_count=0"
                    echo     Установлено пакетов: !packages_count!
                )
            ) else (
                echo [-] pip поврежден
            )
        ) else (
            echo [-] pip не найден
        )
    ) else (
        echo [-] Скрипт активации не найден
    )
) else (
    echo [-] Виртуальное окружение не найдено
)

echo.
echo ================================================================================
goto :eof

REM Функция создания/обновления виртуального окружения
:create_venv
echo [DEBUG] Создание виртуального окружения
echo [DEBUG] Создание виртуального окружения >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                   СОЗДАНИЕ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
echo ================================================================================
echo.

REM Удаляем старое окружение если есть
if exist "%VENV_DIR%" (
    echo [!] Удаление старого виртуального окружения...
    rmdir /s /q "%VENV_DIR%" 2>nul
    timeout /t 1 >nul 2>&1
    if exist "%VENV_DIR%" (
        echo [!] Повторная попытка удаления...
        rmdir /s /q "%VENV_DIR%" 2>nul
        timeout /t 2 >nul 2>&1
    )
    if exist "%VENV_DIR%" (
        echo [-] Не удалось полностью удалить старое окружение
        echo     Попробуйте удалить папку venv вручную
        goto :eof
    )
    echo [+] Старое окружение удалено
)

REM Создаем новое окружение
echo [!] Создание нового виртуального окружения...
python -m venv "%VENV_DIR%"

if !errorlevel! equ 0 (
    echo [+] Виртуальное окружение создано успешно
    
    REM Проверяем создание критических файлов
    if not exist "%VENV_DIR%\Scripts\python.exe" (
        echo [-] Python.exe не создан в окружении
        goto :eof
    )
    
    REM Обновляем pip
    echo [!] Обновление pip...
    "%VENV_DIR%\Scripts\python.exe" -m pip install --upgrade pip
    if !errorlevel! equ 0 (
        echo [+] pip обновлен успешно
    ) else (
        echo [!] Предупреждение: не удалось обновить pip
    )
    
    echo [+] Виртуальное окружение готово к использованию
) else (
    echo [-] Ошибка создания виртуального окружения
    echo     Проверьте права доступа и наличие свободного места
)

echo.
echo ================================================================================
goto :eof

REM Функция установки зависимостей
:install_dependencies
echo [DEBUG] Установка зависимостей
echo [DEBUG] Установка зависимостей >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                        УСТАНОВКА ЗАВИСИМОСТЕЙ
echo ================================================================================
echo.

if not exist "%VENV_DIR%" (
    echo [-] Виртуальное окружение не найдено. Создайте его сначала.
    goto :eof
)

REM Проверяем работоспособность pip
"%VENV_DIR%\Scripts\pip.exe" --version >nul 2>&1
if errorlevel 1 (
    echo [-] pip не работает в виртуальном окружении
    goto :eof
)

REM Проверяем requirements.txt
if exist "%PROJECT_DIR%\requirements.txt" (
    echo [+] Найден файл requirements.txt
    echo [!] Установка зависимостей из requirements.txt...
    echo     Это может занять несколько минут...
    
    "%VENV_DIR%\Scripts\pip.exe" install -r "%PROJECT_DIR%\requirements.txt" --timeout 60
    
    if !errorlevel! equ 0 (
        echo [+] Зависимости установлены успешно
    ) else (
        echo [-] Ошибка установки зависимостей из requirements.txt
        echo [!] Попробуем установить базовые зависимости...
        goto :install_basic_deps
    )
) else (
    echo [!] Файл requirements.txt не найден
    goto :install_basic_deps
)
goto :install_deps_end

:install_basic_deps
echo [!] Установка базовых зависимостей...

echo     Установка matplotlib...
"%VENV_DIR%\Scripts\pip.exe" install matplotlib --timeout 60 >nul 2>&1
if errorlevel 1 (
    echo     [!] matplotlib не установлен
) else (
    echo     [+] matplotlib установлен
)

echo     Установка pandas...
"%VENV_DIR%\Scripts\pip.exe" install pandas --timeout 60 >nul 2>&1
if errorlevel 1 (
    echo     [!] pandas не установлен
) else (
    echo     [+] pandas установлен
)

echo     Установка networkx...
"%VENV_DIR%\Scripts\pip.exe" install networkx --timeout 60 >nul 2>&1
if errorlevel 1 (
    echo     [!] networkx не установлен
) else (
    echo     [+] networkx установлен
)

echo     Установка seaborn...
"%VENV_DIR%\Scripts\pip.exe" install seaborn --timeout 60 >nul 2>&1
if errorlevel 1 (
    echo     [!] seaborn не установлен
) else (
    echo     [+] seaborn установлен
)

echo [+] Установка базовых зависимостей завершена

:install_deps_end
echo.
echo ================================================================================
goto :eof

REM Функция запуска приложения
:run_application
echo [DEBUG] Запуск приложения
echo [DEBUG] Запуск приложения >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                           ЗАПУСК ПРИЛОЖЕНИЯ
echo ================================================================================
echo.

REM Проверяем виртуальное окружение
if not exist "%VENV_DIR%" (
    echo [-] Виртуальное окружение не найдено
    set /p "auto_create=[?] Хотите создать его автоматически? [y/N]: "
    
    if /i "!auto_create!"=="y" (
        call :create_venv
        if exist "%VENV_DIR%\Scripts\python.exe" (
            call :install_dependencies
        ) else (
            echo [-] Не удалось создать виртуальное окружение
            goto :eof
        )
    ) else (
        goto :eof
    )
)

REM Проверяем главный файл
if not exist "%PYTHON_SCRIPT%" (
    echo [-] Файл main.py не найден: %PYTHON_SCRIPT%
    goto :eof
)

REM Проверяем работоспособность Python в venv
"%VENV_DIR%\Scripts\python.exe" --version >nul 2>&1
if errorlevel 1 (
    echo [-] Python поврежден в виртуальном окружении
    set /p "recreate_venv=[?] Пересоздать виртуальное окружение? [y/N]: "
    if /i "!recreate_venv!"=="y" (
        call :create_venv
        call :install_dependencies
    ) else (
        goto :eof
    )
)

echo [+] Все проверки пройдены
echo [!] Запуск приложения...
echo.

REM Запускаем приложение
cd /d "%PROJECT_DIR%"
call "%VENV_DIR%\Scripts\activate.bat"
"%VENV_DIR%\Scripts\python.exe" "%PYTHON_SCRIPT%"

REM Проверяем код завершения приложения
if errorlevel 1 (
    echo.
    echo [!] Приложение завершилось с ошибкой (код: !errorlevel!)
    echo     Проверьте логи выше для диагностики проблем
) else (
    echo.
    echo [+] Приложение завершено успешно
)

echo.
echo ================================================================================
goto :eof

REM Функция активации виртуального окружения
:activate_venv
echo [DEBUG] Активация виртуального окружения
echo [DEBUG] Активация виртуального окружения >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                    АКТИВАЦИЯ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
echo ================================================================================
echo.

if not exist "%VENV_DIR%" (
    echo [-] Виртуальное окружение не найдено
    goto :eof
)

if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [-] Скрипт активации не найден
    goto :eof
)

echo [+] Запуск новой cmd-сессии с активированным окружением
echo [!] Для выхода используйте команду 'exit'
echo [!] В новом окне будет доступна команда 'python' из виртуального окружения
echo.

cd /d "%PROJECT_DIR%"
start "MyProgramProjectKSIT - Virtual Environment" cmd /k "cd /d "%PROJECT_DIR%" & "%VENV_DIR%\Scripts\activate.bat" & echo. & echo [+] Виртуальное окружение активировано! & echo [!] Текущий каталог: %CD% & echo [!] Для запуска приложения: python main.py"

echo.
echo ================================================================================
goto :eof

REM Функция деактивации виртуального окружения
:deactivate_venv
echo [DEBUG] Деактивация виртуального окружения
echo [DEBUG] Деактивация виртуального окружения >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                   ДЕАКТИВАЦИЯ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
echo ================================================================================
echo.

if defined VIRTUAL_ENV (
    call deactivate 2>nul
    echo [+] Виртуальное окружение деактивировано
) else (
    echo [!] Виртуальное окружение не активно в текущей сессии
    echo     Эта функция работает только если окружение было активировано
    echo     в текущей cmd-сессии командой 'activate'
)

echo.
echo ================================================================================
goto :eof

REM Функция показа информации о проекте
:show_project_info
echo [DEBUG] Показ информации о проекте
echo [DEBUG] Показ информации о проекте >> "%LOG_FILE%"
echo.
echo ================================================================================
echo                           ИНФОРМАЦИЯ О ПРОЕКТЕ
echo ================================================================================
echo.
echo [+] Название: MyProgramProjectKSIT - Система управления заказами
echo [+] Путь проекта: %PROJECT_DIR%
echo [+] Виртуальное окружение: %VENV_DIR%
echo [+] Главный файл: %PYTHON_SCRIPT%
echo.
echo --------------------------------------------------------------------------------
echo                              ФАЙЛЫ ПРОЕКТА
echo --------------------------------------------------------------------------------

if exist "%PROJECT_DIR%\main.py" (
    echo [+] main.py
) else (
    echo [-] main.py
)

if exist "%PROJECT_DIR%\models.py" (
    echo [+] models.py
) else (
    echo [-] models.py
)

if exist "%PROJECT_DIR%\db.py" (
    echo [+] db.py
) else (
    echo [-] db.py
)

if exist "%PROJECT_DIR%\gui.py" (
    echo [+] gui.py
) else (
    echo [-] gui.py
)

if exist "%PROJECT_DIR%\lib" (
    for /f %%i in ('dir /b "%PROJECT_DIR%\lib\*.py" 2^>nul ^| find /c /v ""') do (
        echo [+] lib\ (%%i файлов)
    )
) else (
    echo [-] lib\
)

if exist "%PROJECT_DIR%\data" (
    echo [+] data\
) else (
    echo [!] data\ (будет создана при первом запуске)
)

if exist "%PROJECT_DIR%\requirements.txt" (
    echo [+] requirements.txt
) else (
    echo [!] requirements.txt (не найден, будут установлены базовые пакеты)
)

echo.
echo --------------------------------------------------------------------------------
echo                        СТАТУС ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
echo --------------------------------------------------------------------------------

if exist "%VENV_DIR%" (
    if exist "%VENV_DIR%\Scripts\python.exe" (
        echo [+] Виртуальное окружение настроено и готово к работе
    ) else (
        echo [!] Виртуальное окружение найдено, но может быть повреждено
    )
) else (
    echo [-] Виртуальное окружение не создано
)

echo.
echo ================================================================================
goto :eof

REM Основной цикл
:main
echo [DEBUG] Вход в основной цикл
echo [DEBUG] Вход в основной цикл >> "%LOG_FILE%"

call :show_header
echo [DEBUG] Заголовок показан
echo [DEBUG] Заголовок показан >> "%LOG_FILE%"

call :show_menu
echo [DEBUG] Меню показано
echo [DEBUG] Меню показано >> "%LOG_FILE%"

echo [DEBUG] Обработка выбора: "%choice%"
echo [DEBUG] Обработка выбора: "%choice%" >> "%LOG_FILE%"

if "%choice%"=="1" (
    echo [DEBUG] Выбран пункт 1 - Запуск приложения
    echo [DEBUG] Выбран пункт 1 - Запуск приложения >> "%LOG_FILE%"
    call :run_application
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="2" (
    echo [DEBUG] Выбран пункт 2 - Проверка venv
    echo [DEBUG] Выбран пункт 2 - Проверка venv >> "%LOG_FILE%"
    call :check_venv
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="3" (
    echo [DEBUG] Выбран пункт 3 - Создание venv
    echo [DEBUG] Выбран пункт 3 - Создание venv >> "%LOG_FILE%"
    call :create_venv
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="4" (
    echo [DEBUG] Выбран пункт 4 - Установка зависимостей
    echo [DEBUG] Выбран пункт 4 - Установка зависимостей >> "%LOG_FILE%"
    call :install_dependencies
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="5" (
    echo [DEBUG] Выбран пункт 5 - Активация venv
    echo [DEBUG] Выбран пункт 5 - Активация venv >> "%LOG_FILE%"
    call :activate_venv
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="6" (
    echo [DEBUG] Выбран пункт 6 - Деактивация venv
    echo [DEBUG] Выбран пункт 6 - Деактивация venv >> "%LOG_FILE%"
    call :deactivate_venv
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="7" (
    echo [DEBUG] Выбран пункт 7 - Информация о проекте
    echo [DEBUG] Выбран пункт 7 - Информация о проекте >> "%LOG_FILE%"
    call :show_project_info
    echo.
    echo Нажмите любую клавишу для возврата в меню...
    pause >nul
    goto :main
) else if "%choice%"=="0" (
    echo [DEBUG] Выбран выход из программы
    echo [DEBUG] Выбран выход из программы >> "%LOG_FILE%"
    echo.
    echo До свидания!
    timeout /t 2 >nul
    goto :eof
) else (
    echo [DEBUG] Неверный выбор: "%choice%"
    echo [DEBUG] Неверный выбор: "%choice%" >> "%LOG_FILE%"
    echo.
    echo Неверный выбор. Попробуйте снова.
    timeout /t 1 >nul
    goto :main
)
