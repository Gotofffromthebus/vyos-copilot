# Файл: vyos_copilot/main.py (Финальная, исправленная версия с валидацией)
import sys
import unicodedata
import chromadb

# --- Импортируем все наши модули и функции ---
# Модуль конфигурации, который читает .env файл
from .config import VYOS_PARAMS 
# Функции для работы с базой знаний (RAG)
from .knowledge import setup_and_index_knowledge_base, find_relevant_context
# Наш "мозг"
from .ai_brain import translate_intent_to_json
# Наш "оркестратор"
from .orchestrator import generate_vyos_config
# Наш "исполнитель" со всеми навыками
from .executor import execute_config_change, execute_show_command, wait_for_device, check_inventory_status
# Валидатор команд
from .command_validator import validate_command


def _sanitize_text(text: str) -> str:
    """Очищает ввод от не печатаемых/битых символов и нормализует пробелы."""
    if not isinstance(text, str):
        return ""
    try:
        # Удаляем непечатаемые символы и NUL-байты
        cleaned = text.replace("\x00", "")
        cleaned = "".join(ch for ch in cleaned if ch.isprintable())
        # Нормализуем пробелы
        cleaned = " ".join(cleaned.split())
        return cleaned
    except Exception:
        return text or ""


def main():
    # --- ШАГ 1: Предполетная проверка ---
    # Контроллер будет терпеливо ждать, пока устройство не появится в сети
    # Параметры подключения он берет из импортированного VYOS_PARAMS
    if not wait_for_device(VYOS_PARAMS):
        sys.exit(1) # Завершаем работу, если ошибка не связана с ожиданием (например, неверный пароль)

    # --- ШАГ 2: Подготовка базы знаний RAG ---
    db_client = chromadb.PersistentClient(path="vyos_db")
    vyos_collection = db_client.get_or_create_collection(name="vyos_full_docs")
    setup_and_index_knowledge_base(vyos_collection, knowledge_dir="knowledge_base")

    print("\n--- AI VyOS Controller (Full, Final Version) ---")
    print("Готов к работе.")
    
    # --- ШАГ 3: Основной интерактивный цикл ---
    while True:
        try:
            user_intent_text = input("\nvyos-ai> ")
            if not user_intent_text.strip(): continue
            if user_intent_text.lower() in ['exit', 'quit']: break

            # Санитизируем ввод прежде чем отдавать в RAG/LLM
            safe_user_text = _sanitize_text(user_intent_text)

            context = find_relevant_context(safe_user_text, vyos_collection)
            intent_json = translate_intent_to_json(safe_user_text, context)
            
            action = intent_json.get("action")
            
            if not isinstance(action, str):
                print("[!] AI не смог определить действие."); continue

            # === ВАЛИДАЦИЯ КОМАНДЫ ===
            is_valid, validation_errors = validate_command(intent_json)
            if not is_valid:
                print("[!] Ошибки валидации команды:")
                for error in validation_errors:
                    print(f"  - {error}")
                continue

            # Распределяем задачи в зависимости от действия
            if action.startswith("set_") or action.startswith("configure_") or action.startswith("create_") or action.startswith("add_"):
                vyos_config_list = generate_vyos_config(intent_json)
                execute_config_change(vyos_config_list, VYOS_PARAMS)
            elif action.startswith("show_"):
                execute_show_command(intent_json, VYOS_PARAMS)
            elif action == "check_inventory":
                # Передаем имя файла из нашего инвентаря
                check_inventory_status("inventory.yaml")
            else:
                print(f"[!] Неизвестный тип действия: '{action}'.")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\n[!] Произошла непредвиденная ошибка: {e}")
    print("\nЗавершаю работу. До свидания!")

if __name__ == "__main__":
    main()