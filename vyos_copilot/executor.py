# Файл: vyos_copilot/executor.py (Финальная, полная версия)
import time
import yaml
from ping3 import ping
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoBaseException, NetmikoTimeoutException, NetmikoAuthenticationException

# --- Функция "Предполетной проверки" ---
def wait_for_device(device_params: dict) -> bool:
    host_ip = device_params.get('host')
    print(f"\n[Init] Проверяю доступность устройства {host_ip}...")
    
    while True:
        try:
            net_connect = ConnectHandler(**device_params)
            net_connect.disconnect()
            print(f"[+] Устройство {host_ip} онлайн и готово к работе.")
            return True
        except (NetmikoTimeoutException, ConnectionRefusedError):
            print(f"[Init] Устройство {host_ip} недоступно. Повторная попытка через 15 секунд...")
            time.sleep(15)
        except NetmikoAuthenticationException:
            print(f"[!] ОШИБКА ПОДКЛЮЧЕНИЯ: Ошибка аутентификации.")
            print(f"[!] Проверьте правильность логина и пароля в вашем .env файле.")
            return False
        except Exception as e:
            print(f"[!] НЕИЗВЕСТНАЯ ОШИБКА ПОДКЛЮЧЕНИЯ: {type(e).__name__} - {e}")
            return False

# --- Функция проверки инвентаря ---
def check_inventory_status(inventory_file: str = "inventory.yaml"):
    print(f"\n[Inventory Check] Начинаю проверку состояния устройств из файла {inventory_file}...")
    try:
        with open(inventory_file, 'r') as f:
            inventory = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"[!] ОШИБКА: Инвентарный файл '{inventory_file}' не найден.")
        return
    except Exception as e:
        print(f"[!] ОШИБКА: Не удалось прочитать инвентарный файл: {e}")
        return

    devices = inventory.get('devices', [])
    if not devices:
        print("[!] Инвентарный файл пуст или имеет неверный формат.")
        return

    print("\n--- Отчет о состоянии сети ---")
    print(f"{'Имя устройства':<20} {'IP-адрес':<18} {'Статус'}")
    print(f"{'-'*20} {'-'*18} {'-'*10}")

    for device in devices:
        name = device.get('name', 'N/A')
        host = device.get('host', 'N/A')
        
        if host == 'N/A':
            print(f"{name:<20} {host:<18} {'ОШИБКА: нет IP'}")
            continue

        delay = ping(host, timeout=1)

        if delay is None or delay is False:
            status = "OFFLINE"
        else:
            status = f"ONLINE ({round(delay * 1000, 2)} ms)"
            
        print(f"{name:<20} {host:<18} {status}")
    
    print("-" * 50)

# --- Исполнитель для команд 'set' ---
def execute_config_change(config_commands: list, device_params: dict):
    if not config_commands: print("[Executor] Нет команд для применения."); return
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
                print("\n[!] ВНИМАНИЕ: Commit выполнен, но не удалось автоматически подтвердить сохранение.")
    except NetmikoBaseException as e:
        print(f"\n[!] ОШИБКА Netmiko во время конфигурации: {type(e).__name__} - {e}")

# --- Исполнитель для команд 'show' ---
def execute_show_command(intent_json: dict, device_params: dict):
    print("\n[Executor] Выполняю 'show' команду...")
    action = intent_json.get("action")
    command_to_run = ""
    alt_commands: list[str] = []
    device_params['device_type'] = 'vyos'
    
    # === БАЗОВЫЕ КОМАНДЫ ===
    if action == "show_interfaces":
        command_to_run = "show interfaces"
    elif action == "show_hostname":
        # На разных версиях VyOS встречаются варианты: host-name / hostname
        command_to_run = "show system host-name"
        alt_commands = [
            "show system hostname",
            "show host name"
        ]
    
    # === VLAN КОМАНДЫ ===
    elif action == "show_vlans":
        command_to_run = "show interfaces vlan"
    
    # === ROUTING КОМАНДЫ ===
    elif action == "show_routes":
        command_to_run = "show ip route"
    
    # === FIREWALL КОМАНДЫ ===
    elif action == "show_firewall_rules":
        # Общая сводка правил во всех сетах
        command_to_run = "show firewall"
    
    # === DHCP КОМАНДЫ ===
    elif action == "show_dhcp_status":
        command_to_run = "show dhcp server leases"
    
    if not command_to_run:
        print(f"[Executor] Неизвестная 'show' команда: {action}."); return
    try:
        with ConnectHandler(**device_params) as net_connect:
            # Отключаем пагинацию, чтобы show отдавал весь вывод сразу
            try:
                net_connect.send_command_timing("set terminal length 0")
            except Exception:
                pass
            output = net_connect.send_command(command_to_run)
            # Если команда не поддерживается, пробуем альтернативные варианты
            if (not output) or ("Invalid command" in output and alt_commands):
                for alt in alt_commands:
                    try:
                        alt_out = net_connect.send_command(alt)
                        if alt_out and "Invalid command" not in alt_out:
                            output = alt_out
                            break
                    except Exception:
                        continue
        print("\n--- ВЫВОД ОТ УСТРОЙСТВА ---\n" + (output or "<пусто>") + "\n---------------------------")
    except NetmikoBaseException as e:
        print(f"\n[!] ОШИБКА Netmiko: {type(e).__name__} - {e}")