# Файл: vyos_copilot/orchestrator.py (Расширенная версия с базовыми сетевыми операциями)
def generate_vyos_config(intent_json: dict) -> list[str]:
    print("\n[Orchestrator] Генерирую конфигурацию...")
    
    if not isinstance(intent_json, dict) or "action" not in intent_json:
        print("[Orchestrator] Ошибка: ИИ вернул некорректные данные (не JSON).")
        return []
        
    action = intent_json.get("action")
    config_list = []
    
    try:
        # === БАЗОВЫЕ КОМАНДЫ ИНТЕРФЕЙСОВ ===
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

        # === VLAN MANAGEMENT ===
        elif action == "create_vlan":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            vlan_id = params.get("vlan_id")
            vlan_name = params.get("vlan_name")
            if vlan_id and vlan_name:
                config_list.append(f"set interfaces vlan vlan{vlan_id} vlan-id {vlan_id}")
                config_list.append(f"set interfaces vlan vlan{vlan_id} description '{vlan_name}'")

        elif action == "assign_interface_to_vlan":
            target = intent_json.get("target", {})
            params = intent_json.get("parameters", {})
            if not isinstance(target, dict) or not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'target' или 'parameters'.")
                return []
            if_type = target.get("interface_type")
            if_name = target.get("interface_name")
            vlan_id = params.get("vlan_id")
            if all([if_type, if_name, vlan_id]):
                config_list.append(f"set interfaces {if_type} {if_name} vif {vlan_id} vlan-id {vlan_id}")

        # === ROUTING ===
        elif action == "add_static_route":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            network = params.get("network")
            gateway = params.get("gateway")
            if network and gateway:
                config_list.append(f"set protocols static route {network} next-hop {gateway}")

        elif action == "set_default_gateway":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            gateway = params.get("gateway")
            if gateway:
                config_list.append(f"set system gateway-address {gateway}")

        # === FIREWALL ===
        elif action == "create_firewall_rule":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            rule_name = params.get("rule_name")
            action_type = params.get("action", "accept")  # accept, drop, reject
            protocol = params.get("protocol", "tcp")
            port = params.get("port")
            source = params.get("source", "any")
            destination = params.get("destination", "any")
            
            if rule_name:
                if port:
                    config_list.append(f"set firewall name {rule_name} rule 1 action {action_type}")
                    config_list.append(f"set firewall name {rule_name} rule 1 protocol {protocol}")
                    config_list.append(f"set firewall name {rule_name} rule 1 destination port {port}")
                    if source != "any":
                        config_list.append(f"set firewall name {rule_name} rule 1 source address {source}")
                    if destination != "any":
                        config_list.append(f"set firewall name {rule_name} rule 1 destination address {destination}")

        # === DHCP ===
        elif action == "configure_dhcp_server":
            params = intent_json.get("parameters", {})
            if not isinstance(params, dict):
                print("[Orchestrator] Ошибка: ИИ вернул некорректную структуру 'parameters'.")
                return []
            interface = params.get("interface")
            network = params.get("network")
            range_start = params.get("range_start")
            range_end = params.get("range_end")
            gateway = params.get("gateway")
            dns_server = params.get("dns_server", "8.8.8.8")
            
            if all([interface, network, range_start, range_end, gateway]):
                config_list.append(f"set service dhcp-server shared-network-name LAN subnet {network} default-router {gateway}")
                config_list.append(f"set service dhcp-server shared-network-name LAN subnet {network} dns-server {dns_server}")
                config_list.append(f"set service dhcp-server shared-network-name LAN subnet {network} range {range_start} start {range_start}")
                config_list.append(f"set service dhcp-server shared-network-name LAN subnet {network} range {range_start} stop {range_end}")

    except AttributeError as e:
        print(f"[Orchestrator] КРИТИЧЕСКАЯ ОШИБКА: Структура JSON от ИИ неверна. {e}")
        return []

    if not config_list:
        print(f"[Orchestrator] Не удалось сгенерировать команду для действия '{action}'. Убедитесь, что ИИ вернул все необходимые поля.")
        return []
        
    print(f"[Orchestrator] Команды сгенерированы.")
    return config_list