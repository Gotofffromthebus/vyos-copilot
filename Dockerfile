# Файл: Dockerfile
FROM python:3.12-slim
WORKDIR /app

# Копируем файл с зависимостями и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все компоненты нашего проекта
COPY vyos_copilot/ ./vyos_copilot/
COPY knowledge_base/ ./knowledge_base/
COPY scripts/ ./scripts/
COPY .env .
# ... добавьте сюда другие файлы типа inventory.yaml, если используете
COPY tests/ ./tests/

# <<< НОВЫЙ ШАГ >>>
# Копируем наш скрипт точки входа
COPY entrypoint.sh .
# Делаем его исполняемым
RUN chmod +x ./entrypoint.sh

# Указываем Docker, что при запуске контейнера нужно выполнять этот скрипт
ENTRYPOINT ["./entrypoint.sh"]