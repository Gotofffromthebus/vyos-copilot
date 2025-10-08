# Файл: vyos_copilot/executor.py (Финальная, отлаженная версия)
import time
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoBaseException

# --- Исполнитель для команд 'set' (эта функция уже надежна) ---
def execute_config_change(config_commands: list, device_params: dict):
    if not config_commands:
        print("[Executor] Нет команд для применения."); return
    
    print("\n[Executor] Начинаю сессию для изменения конфигурации...")
    
    device_params['device_type'] = 'vyos'
    
    try:
        with ConnectHandler(**device_params) as net_connect:
            print("[Executor] Соединение установлено.")
            
            print("\n[PLAN] Команды для применения:")
            for cmd in config_commands:
                print(f"  -> {cmd}")

            confirmation = input("Применить эти изменения? (yes/no): ").lower()
            if confirmation not in ['y', 'yes']:
                print("[APPLY] Отклонено пользователем."); return
                
            print("\n[APPLY] Выполняю транзакцию...")
            
            net_connect.config_mode()
            output = net_connect.send_config_set(config_commands)
            print("[Executor] Команды отправлены.")
            
            print("[APPLY] Применяю конфигурацию (commit)...")
            commit_output = net_connect.commit()
            
            print("[APPLY] Сохраняю конфигурацию (save)...")
            save_output = net_connect.send_command_timing("save")
            
            net_connect.exit_config_mode()

            full_output = commit_output + "\n" + save_output
            if "Saving configuration to" in full_output or "Done" in full_output:
                print(full_output)
                print("\n[+] УСПЕХ! Конфигурация применена и сохранена.")
            else:
                # Мягкая проверка, так как save может быть "молчаливым"
                print("\n[!] ВНИМАНИЕ: Commit выполнен, но не удалось автоматически подтвердить сохранение.")
                print("[!] Пожалуйста, проверьте конфигурацию на устройстве вручную.")

    except NetmikoBaseException as e:
        print(f"\n[!] ОШИБКА Netmiko во время конфигурации: {type(e).__name__} - {e}")
    except Exception as e:
        print(f"\n[!] ОШИБКА: {e}")

# --- Исполнитель для команд 'show' (ФИНАЛЬНАЯ, САМАЯ НАДЕЖНАЯ ВЕРСИЯ) ---
def execute_show_command(intent_json: dict, device_params: dict):
    print("\n[Executor] Выполняю 'show' команду...")
    action = intent_json.get("action")
    command_to_run = ""
    
    device_params['device_type'] = 'vyos'
    
    if action == "show_interfaces":
        command_to_run = "show interfaces"
    elif action == "show_hostname":
        command_to_run = "show system host-name"
        
    if not command_to_run:
        print(f"[Executor] Неизвестная 'show' команда: {action}."); return
    try:
        with ConnectHandler(**device_params) as net_connect:
            # **ИСПРАВЛЕНИЕ**: Используем самый "тупой" и надежный метод
            # Увеличиваем таймаут и отключаем любую обработку вывода
            output = net_connect.send_command(
                command_to_run, 
                read_timeout=20, 
                strip_prompt=False, 
                strip_command=False
            )
        print("\n--- ВЫВОД ОТ УСТРОЙСТВА (сырой режим) ---\n" + output + "\n-----------------------------------------")
    except NetmikoBaseException as e:
        print(f"\n[!] ОШИБКА Netmiko: {type(e).__name__} - {e}")