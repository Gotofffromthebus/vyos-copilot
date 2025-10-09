#!/bin/sh
# Файл: entrypoint.sh

# Устанавливаем строгий режим. Если любая команда завершится с ошибкой, скрипт остановится.
set -e

# Путь к папке с базой знаний внутри контейнера
KNOWLEDGE_DIR="/app/knowledge_base"

# Проверяем, пуста ли директория
if [ -z "$(ls -A $KNOWLEDGE_DIR)" ]; then
  echo "[Entrypoint] База знаний не найдена. Запускаю сборщик (scraper.py)..."
  # Запускаем Python, чтобы он запустил скрипт сборщика
  python scripts/scraper.py
else
  echo "[Entrypoint] База знаний найдена. Пропускаю этап сбора."
fi

# После того как база знаний готова, запускаем основное приложение.
# exec "$@" позволяет docker-compose передавать сюда CMD из Dockerfile,
# но для простоты мы запустим его напрямую.
echo "[Entrypoint] Запускаю основной контроллер..."
exec python -m vyos_copilot.main