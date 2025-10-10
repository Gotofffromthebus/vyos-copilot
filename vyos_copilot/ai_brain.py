# Файл: vyos_copilot/ai_brain.py (Финальная версия со всеми примерами)
import sys
import os
import json
from pprint import pprint
try:
    from openai import OpenAI
except ImportError:
    sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека OpenAI не найдена.")

# --- Настройка AI ---
try:
    local_client = OpenAI(base_url=os.getenv('OLLAMA_BASE_URL', 'http://ollama:11434/v1'), api_key='ollama')
    LLM_MODEL = os.getenv("OLLAMA_MODEL", "phi3:mini")
    # Пробный запрос, чтобы убедиться, что Ollama сервер доступен
    local_client.chat.completions.create(model=LLM_MODEL, messages=[{"role": "user", "content": "test"}], max_tokens=1)
except Exception:
    sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Не удалось подключиться к локальному серверу Ollama.")

# --- "Мозг": AI-переводчик ---
def translate_intent_to_json(user_intent: str, knowledge_base: str) -> dict:
    print(f"\n[AI Brain] Отправляю намерение в {LLM_MODEL}...")
    
    system_prompt = f"""
    You are a precise VyOS network automation assistant. Your only task is to convert a user's intent into a structured JSON object.
    You MUST strictly follow the JSON structure with "action", "target", and "parameters" keys.
    
    SUPPORTED ACTIONS:
    - "set_description", "show_interfaces", "show_hostname", "set_hostname", "set_ip_address"
    - "create_vlan", "assign_interface_to_vlan", "show_vlans"
    - "add_static_route", "set_default_gateway", "show_routes"
    - "create_firewall_rule", "show_firewall_rules"
    - "configure_dhcp_server", "show_dhcp_status"
    
    You MUST rely ONLY on the provided DOCUMENTATION.

    DOCUMENTATION:
    ---
    {knowledge_base}
    ---

    === BASIC INTERFACE OPERATIONS ===
    EXAMPLE 1 (set description):
    USER INTENT: "set a description 'Test Uplink' on interface eth0"
    JSON OUTPUT: {{"action": "set_description", "target": {{"interface_type": "ethernet", "interface_name": "eth0"}}, "parameters": {{"description": "Test Uplink"}}}}
    
    EXAMPLE 2 (show interfaces):
    USER INTENT: "show me the interfaces"
    JSON OUTPUT: {{"action": "show_interfaces", "target": null, "parameters": null}}

    EXAMPLE 2b (show hostname):
    USER INTENT: "покажи имя хоста"
    JSON OUTPUT: {{"action": "show_hostname", "target": null, "parameters": null}}
    
    EXAMPLE 3 (set hostname):
    USER INTENT: "set router hostname to core-gw"
    JSON OUTPUT: {{"action": "set_hostname", "target": null, "parameters": {{"hostname": "core-gw"}}}}

    EXAMPLE 4 (set ip address):
    USER INTENT: "assign ip 10.10.10.1/24 to eth2"
    JSON OUTPUT: {{"action": "set_ip_address", "target": {{"interface_type": "ethernet", "interface_name": "eth2"}}, "parameters": {{"ip_address": "10.10.10.1/24"}}}}

    === VLAN MANAGEMENT ===
    EXAMPLE 5 (create vlan):
    USER INTENT: "create vlan 100 with name office"
    JSON OUTPUT: {{"action": "create_vlan", "target": null, "parameters": {{"vlan_id": "100", "vlan_name": "office"}}}}

    EXAMPLE 6 (assign interface to vlan):
    USER INTENT: "assign interface eth1 to vlan 100"
    JSON OUTPUT: {{"action": "assign_interface_to_vlan", "target": {{"interface_type": "ethernet", "interface_name": "eth1"}}, "parameters": {{"vlan_id": "100"}}}}

    EXAMPLE 7 (show vlans):
    USER INTENT: "show vlans"
    JSON OUTPUT: {{"action": "show_vlans", "target": null, "parameters": null}}

    === ROUTING ===
    EXAMPLE 8 (add static route):
    USER INTENT: "add static route to 10.0.0.0/8 via 192.168.1.1"
    JSON OUTPUT: {{"action": "add_static_route", "target": null, "parameters": {{"network": "10.0.0.0/8", "gateway": "192.168.1.1"}}}}

    EXAMPLE 9 (set default gateway):
    USER INTENT: "set default gateway to 192.168.1.1"
    JSON OUTPUT: {{"action": "set_default_gateway", "target": null, "parameters": {{"gateway": "192.168.1.1"}}}}

    EXAMPLE 10 (show routes):
    USER INTENT: "show routing table"
    JSON OUTPUT: {{"action": "show_routes", "target": null, "parameters": null}}

    === FIREWALL ===
    EXAMPLE 11 (create firewall rule):
    USER INTENT: "create firewall rule to block port 22"
    JSON OUTPUT: {{"action": "create_firewall_rule", "target": null, "parameters": {{"rule_name": "block_ssh", "action": "drop", "protocol": "tcp", "port": "22"}}}}

    EXAMPLE 12 (show firewall rules):
    USER INTENT: "show firewall rules"
    JSON OUTPUT: {{"action": "show_firewall_rules", "target": null, "parameters": null}}

    === DHCP ===
    EXAMPLE 13 (configure dhcp server):
    USER INTENT: "configure dhcp server for network 192.168.1.0/24 with range 192.168.1.100-200"
    JSON OUTPUT: {{"action": "configure_dhcp_server", "target": null, "parameters": {{"interface": "eth1", "network": "192.168.1.0/24", "range_start": "192.168.1.100", "range_end": "192.168.1.200", "gateway": "192.168.1.1"}}}}

    EXAMPLE 14 (show dhcp status):
    USER INTENT: "show dhcp server status"
    JSON OUTPUT: {{"action": "show_dhcp_status", "target": null, "parameters": null}}

    Now, convert the user intent. ONLY output the raw JSON object.
    USER INTENT: "{user_intent}"
    JSON OUTPUT:"""
    
    try:
        response = local_client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "system", "content": system_prompt}],
            response_format={"type": "json_object"},
            temperature=0.0,
            max_tokens=128
        )
        json_text = response.choices[0].message.content
        json_output = json.loads(json_text)
        print(f"[AI Brain] Намерение распознано. Результат от {LLM_MODEL}:")
        pprint(json_output)
        return json_output
    except Exception as e:
        print(f"[AI Brain] ОШИБКА: {e}")
        return {}