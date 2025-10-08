# Файл: vyos_copilot/orchestrator.py (Финальная версия со всеми навыками)
def generate_vyos_config(intent_json: dict) -> list[str]:
    print("\n[Orchestrator] Генерирую конфигурацию...")
    
    if not isinstance(intent_json, dict) or "action" not in intent_json:
        print("[Orchestrator] Ошибка: ИИ вернул некорректные данные (не JSON).")
        return []
        
    action = intent_json.get("action")
    config_list = []
    
    try:
        if action == "set_description":
            target = intent_json.get("target", {})
            params = intent_json.get("parameters", {})
            if not isinstance(target, dict) or not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'target' или 'parameters'.")
                return []
            if_type = target.get("interface_type")
            if_name = target.get("interface_name")
            desc = params.get("description")
            if all([if_type, if_name, desc]):
                config_list.append(f"set interfaces {if_type} {if_name} description '{desc}'")
                
        elif action == "set_hostname":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            hostname = params.get("hostname")
            if hostname:
                config_list.append(f"set system host-name {hostname}")

        # <<< ВОТ НЕДОСТАЮЩИЙ НАВЫК >>>
        elif action == "set_ip_address":
            target = intent_json.get("target", {})
            params = intent_json.get("parameters", {})
            if not isinstance(target, dict) or not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'target' или 'parameters'.")
                return []
            if_type = target.get("interface_type")
            if_name = target.get("interface_name")
            ip = params.get("ip_address")
            if all([if_type, if_name, ip]):
                # Надежный способ: сначала удаляем старые адреса, потом назначаем новый
                config_list.append(f"delete interfaces {if_type} {if_name} address")
                config_list.append(f"set interfaces {if_type} {if_name} address {ip}")

    except AttributeError as e:
        print(f"[Orchestrator] КРИТИЧЕСКАЯ ОШИБКА: Структура JSON от ИИ неверна. {e}")
        return []

    if not config_list:
        print(f"[Orchestrator] Не удалось сгенерировать команду для действия '{action}'. Убедитесь, что ИИ вернул все необходимые поля.")
        return []
        
    print(f"[Orchestrator] Команды сгенерированы.")
    return config_list