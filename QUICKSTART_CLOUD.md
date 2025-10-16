# Быстрый старт с облачной моделью

Этот гайд поможет быстро запустить VyOS-Copilot с облачной моделью для тестирования (не требует мощного железа).

## Шаг 1: Установка зависимостей

```bash
# Клонируем проект
git clone <ваш-репозиторий>
cd vyos-copilot

# Создаем виртуальное окружение
python3.12 -m venv venv
source venv/bin/activate  # на Windows: venv\Scripts\activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

## Шаг 2: Настройка конфигурации

Создайте файл `.env` в корне проекта:

```bash
# --- Параметры VyOS устройства ---
VYOS_HOST=192.168.122.100
VYOS_USER=vyos
VYOS_PASSWORD=vyos

# --- Режим AI: облачный ---
AI_MODE=cloud
CLOUD_PROVIDER=openai

# --- OpenAI настройки ---
OPENAI_API_KEY=sk-proj-ВАШ-КЛЮЧ-ЗДЕСЬ
OPENAI_MODEL=gpt-4o-mini
```

### Как получить OpenAI API ключ:

1. Зарегистрируйтесь на https://platform.openai.com/
2. Перейдите в раздел API Keys: https://platform.openai.com/api-keys
3. Нажмите "Create new secret key"
4. Скопируйте ключ и вставьте в `.env` файл

**Примечание:** На новые аккаунты OpenAI обычно дает $5 бесплатных кредитов. Модель `gpt-4o-mini` очень дешевая (~$0.15 за 1M токенов), этого хватит на тысячи запросов.

## Шаг 3: Сбор базы знаний

```bash
# Запускаем скрипт сбора документации VyOS
python scripts/scraper.py
```

Это создаст папку `knowledge_base/` с текстовыми файлами документации.

## Шаг 4: Запуск

```bash
python -m vyos_copilot.main
```

При первом запуске система проиндексирует базу знаний (5-10 минут). В следующие разы запуск будет мгновенным.

## Пример работы

```
[AI Init] Режим: Облачная модель (OpenAI)
[AI Init] ✓ Используется OpenAI: gpt-4o-mini

--- AI VyOS Controller (Full, Final Version) ---
Готов к работе.

vyos-ai> покажи интерфейсы

[RAG] Ищу релевантный контекст по запросу: 'покажи интерфейсы'
[AI Brain] Отправляю намерение в gpt-4o-mini...
[AI Brain] Намерение распознано. Результат от gpt-4o-mini:
{'action': 'show_interfaces', 'parameters': None, 'target': None}

[Executor] Выполняю 'show' команду...

--- ВЫВОД ОТ УСТРОЙСТВА ---
Codes: S - State, L - Link, u - Up, D - Down, A - Admin Down
Interface        IP Address                        S/L  Description
---------        ----------                        ---  -----------
eth0             10.0.2.15/24                      u/u  OUTSIDE
eth1             192.168.1.1/24                    u/u  
...
```

## Стоимость

Типичный запрос использует ~500-1000 токенов:
- Запрос (prompt): ~400 токенов (RAG контекст + примеры)
- Ответ (completion): ~100 токенов

**Цена одного запроса с gpt-4o-mini:** ~$0.00005 (0.005 центов) 💰

100 запросов ≈ $0.005 (пол цента)
1000 запросов ≈ $0.05 (5 центов)

## Альтернатива: Anthropic Claude

Если хотите использовать Claude (обычно более точный):

```bash
# Установите библиотеку
pip install anthropic

# В .env измените:
CLOUD_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-ВАШ-КЛЮЧ
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

API ключ Claude: https://console.anthropic.com/

## Переход на локальную модель

Когда будете готовы перейти на локальную модель:

```bash
# Установите Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Скачайте модель
ollama run phi3:mini

# В .env измените:
AI_MODE=local
OLLAMA_MODEL=phi3:mini
```

## Troubleshooting

### Ошибка "OPENAI_API_KEY не установлен"
Проверьте, что файл `.env` находится в корне проекта и содержит правильный ключ.

### Ошибка "Rate limit exceeded"
Вы превысили лимит запросов OpenAI. Подождите минуту или добавьте средства на счет.

### Ошибка "Model not found"
Убедитесь, что у вас есть доступ к модели `gpt-4o-mini`. Если нет, попробуйте `gpt-3.5-turbo`.

### Медленная индексация базы знаний
Это нормально при первом запуске. Индексация происходит только один раз.

