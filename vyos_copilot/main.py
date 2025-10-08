# Файл: vyos_copilot/main.py
import sys
import chromadb
from .knowledge import setup_and_index_knowledge_base, find_relevant_context
from .ai_brain import translate_intent_to_json
from .orchestrator import generate_vyos_config
from .executor import execute_config_change, execute_show_command

def main():
    vyos_params = { 'device_type': 'vyos', 'host': '192.168.0.200', 'username': 'vyos', 'password': 'vyos' }
    db_client = chromadb.PersistentClient(path="vyos_db")
    vyos_collection = db_client.get_or_create_collection(name="vyos_full_docs")
    setup_and_index_knowledge_base(vyos_collection, knowledge_dir="knowledge_base")
    print("\n--- AI VyOS Controller (RAG Edition, Final) ---")
    print("Готов к работе.")
    
    while True:
        try:
            user_intent_text = input("\nvyos-ai> ")
            if not user_intent_text.strip(): continue
            if user_intent_text.lower() in ['exit', 'quit']: break
            
            context = find_relevant_context(user_intent_text, vyos_collection)
            intent_json = translate_intent_to_json(user_intent_text, context)
            action = intent_json.get("action")
            
            if not isinstance(action, str):
                print("[!] AI не смог определить действие."); continue

            if action.startswith("set_"):
                vyos_config_list = generate_vyos_config(intent_json)
                execute_config_change(vyos_config_list, vyos_params)
            elif action.startswith("show_"):
                execute_show_command(intent_json, vyos_params)
            else:
                print(f"[!] Неизвестный тип действия: '{action}'.")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\n[!] Произошла непредвиденная ошибка: {e}")
    print("\nЗавершаю работу. До свидания!")

if __name__ == "__main__":
    main()