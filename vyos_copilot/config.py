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

# Проверяем, что все переменные были загружены
if not all(VYOS_PARAMS.values()):
    # Печатаем None, если переменная не найдена, для отладки
    print(f"[!] ОШИБКА: Не все переменные окружения загружены из .env файла. Проверьте VYOS_PARAMS:")
    print(VYOS_PARAMS)
    # Можно добавить sys.exit(1) если требуется жесткая проверка