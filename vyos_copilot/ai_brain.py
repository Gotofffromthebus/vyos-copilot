# Файл: vyos_copilot/ai_brain.py (Финальная версия со всеми примерами)
import sys
import json
from pprint import pprint
try:
    from openai import OpenAI
except ImportError:
    sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека OpenAI не найдена.")

# --- Настройка AI ---
try:
    local_client = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')
    LLM_MODEL = "phi3:mini"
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
    Supported actions are: "set_description", "show_interfaces", "set_hostname", "set_ip_address".
    You MUST rely ONLY on the provided DOCUMENTATION.

    DOCUMENTATION:
    ---
    {knowledge_base}
    ---

    EXAMPLE 1 (set description):
    USER INTENT: "set a description 'Test Uplink' on interface eth0"
    JSON OUTPUT: {{"action": "set_description", "target": {{"interface_type": "ethernet", "interface_name": "eth0"}}, "parameters": {{"description": "Test Uplink"}}}}
    
    EXAMPLE 2 (show interfaces):
    USER INTENT: "show me the interfaces"
    JSON OUTPUT: {{"action": "show_interfaces", "target": null, "parameters": null}}
    
    EXAMPLE 3 (set hostname):
    USER INTENT: "set router hostname to core-gw"
    JSON OUTPUT: {{"action": "set_hostname", "target": null, "parameters": {{"hostname": "core-gw"}}}}

    EXAMPLE 4 (set ip address):
    USER INTENT: "assign ip 10.10.10.1/24 to eth2"
    JSON OUTPUT: {{"action": "set_ip_address", "target": {{"interface_type": "ethernet", "interface_name": "eth2"}}, "parameters": {{"ip_address": "10.10.10.1/24"}}}}

    Now, convert the user intent. ONLY output the raw JSON object.
    USER INTENT: "{user_intent}"
    JSON OUTPUT:"""
    
    try:
        response = local_client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "system", "content": system_prompt}],
            response_format={"type": "json_object"},
            temperature=0.0
        )
        json_text = response.choices[0].message.content
        json_output = json.loads(json_text)
        print(f"[AI Brain] Намерение распознано. Результат от {LLM_MODEL}:")
        pprint(json_output)
        return json_output
    except Exception as e:
        print(f"[AI Brain] ОШИБКА: {e}")
        return {}