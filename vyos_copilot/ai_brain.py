# Файл: vyos_copilot/ai_brain.py (Версия с поддержкой облачных моделей)
import sys
import json
from pprint import pprint

try:
    from openai import OpenAI
except ImportError:
    sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека OpenAI не найдена.")

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

# Импортируем настройки
from .config import (
    AI_MODE, 
    OLLAMA_BASE_URL, 
    OLLAMA_MODEL,
    OPENAI_API_KEY, 
    OPENAI_MODEL,
    ANTHROPIC_API_KEY, 
    ANTHROPIC_MODEL,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    CLOUD_PROVIDER
)

# --- Настройка AI клиента ---
ai_client = None
LLM_MODEL = None

if AI_MODE == 'local':
    # Локальная модель через Ollama
    print(f"[AI Init] Режим: Локальная модель (Ollama)")
    try:
        ai_client = OpenAI(base_url=OLLAMA_BASE_URL, api_key='ollama')
        LLM_MODEL = OLLAMA_MODEL
        # Пробный запрос
        ai_client.chat.completions.create(
            model=LLM_MODEL, 
            messages=[{"role": "user", "content": "test"}], 
            max_tokens=1
        )
        print(f"[AI Init] ✓ Подключен к Ollama: {LLM_MODEL}")
    except Exception as e:
        sys.exit(f"[!] КРИТИЧЕСКАЯ ОШИБКА: Не удалось подключиться к Ollama: {e}")
        
elif AI_MODE == 'cloud':
    # Облачная модель
    if CLOUD_PROVIDER == 'openai':
        if not OPENAI_API_KEY:
            sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: OPENAI_API_KEY не установлен в .env файле")
        print(f"[AI Init] Режим: Облачная модель (OpenAI)")
        ai_client = OpenAI(api_key=OPENAI_API_KEY)
        LLM_MODEL = OPENAI_MODEL
        print(f"[AI Init] ✓ Используется OpenAI: {LLM_MODEL}")
        
    elif CLOUD_PROVIDER == 'anthropic':
        if not ANTHROPIC_AVAILABLE:
            sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека anthropic не установлена. Выполните: pip install anthropic")
        if not ANTHROPIC_API_KEY:
            sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: ANTHROPIC_API_KEY не установлен в .env файле")
        print(f"[AI Init] Режим: Облачная модель (Anthropic)")
        ai_client = Anthropic(api_key=ANTHROPIC_API_KEY)
        LLM_MODEL = ANTHROPIC_MODEL
        print(f"[AI Init] ✓ Используется Anthropic Claude: {LLM_MODEL}")
        
    elif CLOUD_PROVIDER == 'gemini':
        if not GEMINI_AVAILABLE:
            sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека google-generativeai не установлена. Выполните: pip install google-generativeai")
        if not GEMINI_API_KEY:
            sys.exit("[!] КРИТИЧЕСКАЯ ОШИБКА: GEMINI_API_KEY не установлен в .env файле")
        print(f"[AI Init] Режим: Облачная модель (Google Gemini)")
        genai.configure(api_key=GEMINI_API_KEY)
        # Google требует prefix "models/" для названий моделей
        model_name = GEMINI_MODEL if GEMINI_MODEL.startswith('models/') else f'models/{GEMINI_MODEL}'
        ai_client = genai.GenerativeModel(model_name)
        LLM_MODEL = GEMINI_MODEL
        print(f"[AI Init] ✓ Используется Google Gemini: {model_name}")
    else:
        sys.exit(f"[!] КРИТИЧЕСКАЯ ОШИБКА: Неизвестный провайдер '{CLOUD_PROVIDER}'. Используйте 'openai', 'anthropic' или 'gemini'")
else:
    sys.exit(f"[!] КРИТИЧЕСКАЯ ОШИБКА: Неизвестный режим AI_MODE='{AI_MODE}'. Используйте 'local' или 'cloud'")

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
        if CLOUD_PROVIDER == 'gemini' and AI_MODE == 'cloud':
            # Google Gemini использует свой API
            full_prompt = system_prompt + "\n\nUSER INTENT: " + user_intent + "\n\nJSON OUTPUT:"
            generation_config = {
                'temperature': 0.0,
                'candidate_count': 1,
            }
            response = ai_client.generate_content(
                full_prompt,
                generation_config=generation_config
            )
            json_text = response.text
            
        elif CLOUD_PROVIDER == 'anthropic' and AI_MODE == 'cloud':
            # Anthropic использует другой API
            response = ai_client.messages.create(
                model=LLM_MODEL,
                max_tokens=1024,
                temperature=0.0,
                system=system_prompt,
                messages=[{"role": "user", "content": user_intent}]
            )
            json_text = response.content[0].text
        else:
            # OpenAI и Ollama используют одинаковый API
            response = ai_client.chat.completions.create(
                model=LLM_MODEL,
                messages=[{"role": "system", "content": system_prompt}],
                response_format={"type": "json_object"} if AI_MODE == 'cloud' else None,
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