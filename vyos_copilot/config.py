# Файл: vyos_copilot/config.py
import os
from dotenv import load_dotenv

# Эта команда ищет файл .env в корневой папке проекта и загружает переменные из него
load_dotenv()

# Создаем словарь с параметрами, читая их из переменных окружения
VYOS_PARAMS = {
    'device_type': 'vyos',
    'host': os.getenv('VYOS_HOST'),
    'username': os.getenv('VYOS_USER'),
    'password': os.getenv('VYOS_PASSWORD'),
}

# --- Настройки AI модели ---
# Режим работы: 'local' (Ollama) или 'cloud' (OpenAI/Anthropic)
AI_MODE = os.getenv('AI_MODE', 'local').lower()

# Настройки для локальной модели (Ollama)
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'phi3:mini')

# Настройки для облачных моделей
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')  # Более доступная модель

ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-flash-latest')  # Автоматически использует последнюю flash модель

# Выбор провайдера для облачного режима
CLOUD_PROVIDER = os.getenv('CLOUD_PROVIDER', 'gemini').lower()  # 'openai', 'anthropic' или 'gemini'

# Проверяем, что все переменные были загружены
if not all(VYOS_PARAMS.values()):
    # Печатаем None, если переменная не найдена, для отладки
    print(f"[!] ОШИБКА: Не все переменные окружения загружены из .env файла. Проверьте VYOS_PARAMS:")
    print(VYOS_PARAMS)
    # Можно добавить sys.exit(1) если требуется жесткая проверка