# Файл: validator.py (Исправленная версия, читающая .env)
import sys
from difflib import unified_diff

# --- ИЗМЕНЕНИЕ: Импортируем наш модуль конфигурации и Netmiko ---
try:
    # Эта строка импортирует наш словарь VYOS_PARAMS из config.py
    from vyos_copilot.config import VYOS_PARAMS
    from netmiko import ConnectHandler
    from netmiko.exceptions import NetmikoBaseException
except ImportError as e:
    sys.exit(f"[!] ОШИБКА: Не удалось импортировать модуль: {e.name}.\n[!] Убедитесь, что вы запускаете скрипт из корневой папки проекта 'vyos-copilot' и ваше виртуальное окружение активировано.")

# --- ИЗМЕНЕНИЕ: Удаляем "зашитые" параметры ---
# VYOS_PARAMS = { ... } # Этот блок больше не нужен

# Имя файла с эталонной конфигурацией
DESIRED_STATE_FILE = "desired_state.txt"

def get_desired_state(filepath: str) -> list[str]:
    """Читает эталонную конфигурацию из файла."""
    print(f"[Validator] Читаю эталонное состояние из '{filepath}'...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            # Читаем, убираем пустые строки и комментарии
            return sorted([line for line in f.read().splitlines() if line.strip() and not line.strip().startswith('#')])
    except FileNotFoundError:
        print(f"[!] ОШИБКА: Файл эталонной конфигурации '{filepath}' не найден.")
        return None

def get_actual_state(device_params: dict) -> list[str]:
    """Подключается к устройству и читает его текущую конфигурацию."""
    # Проверяем, что параметры загрузились из .env
    if not device_params.get('host'):
        print("[!] ОШИБКА: Не удалось загрузить параметры подключения. Проверьте ваш .env файл и config.py.")
        return None

    print(f"[Validator] Подключаюсь к {device_params['host']} для получения текущего состояния...")
    try:
        with ConnectHandler(**device_params) as net_connect:
            # Команда 'show configuration commands' дает чистый вывод 'set' команд
            output = net_connect.send_command("show configuration commands")
            # Сортируем строки для корректного сравнения
            return sorted([line for line in output.splitlines() if line.strip()])
    except NetmikoBaseException as e:
        print(f"[!] ОШИБКА: Не удалось подключиться к устройству или выполнить команду: {e}")
        return None

if __name__ == "__main__":
    print("--- Запуск Валидатора Конфигурации VyOS ---")
    
    desired_state = get_desired_state(DESIRED_STATE_FILE)
    # Используем импортированный VYOS_PARAMS
    actual_state = get_actual_state(VYOS_PARAMS)
    
    if desired_state is None or actual_state is None:
        print("\n[!] Завершаю работу из-за ошибки.")
        sys.exit(1)
        
    # Сравниваем конфигурации
    if desired_state == actual_state:
        print("\n[+] УСПЕХ: Текущая конфигурация устройства полностью соответствует эталону.")
    else:
        print("\n[!!!] ВНИМАНИЕ! ОБНАРУЖЕН ДРЕЙФ КОНФИГУРАЦИИ [!!!]")
        
        # Используем difflib, чтобы красиво показать разницу
        diff = unified_diff(
            desired_state,
            actual_state,
            fromfile='эталон (desired_state.txt)',
            tofile='факт (устройство)',
            lineterm='',
        )
        
        print("--- РАЗЛИЧИЯ ---")
        # Выводим только строки с изменениями
        has_diff = False
        for line in diff:
            if line.startswith('+') or line.startswith('-'):
                print(line)
                has_diff = True
        if not has_diff:
             print("Различия найдены, но они могут быть в порядке строк или в пустых строках.")
        print("-----------------")