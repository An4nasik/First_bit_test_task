# Mermaid Diagram Generator


## Быстрый старт (Docker)

```bash
# Скопировать конфиг
cp .env.example .env

# Отредактировать .env (указать API ключ)

# Запустить
docker compose run --rm mermaid-gen "Создай диаграмму Ганта для веб-проекта" -o diagram.png
```

## Использование

```bash
# Базовое использование
mermaid-gen "Создай flowchart процесса авторизации" -o auth.png

# С превью кода перед рендерингом
mermaid-gen "Sequence diagram для API" -o api.png --preview

# С темой и debug-логами
mermaid-gen "Pie chart продаж" -o sales.png -t dark -v

# Справка
mermaid-gen --help
```

### Опции CLI

| Опция | Описание |
|-------|----------|
| `-o, --output` | Путь к выходному файлу (по умолчанию: `diagram.png`) |
| `-p, --preview` | Показать код перед рендерингом |
| `-t, --theme` | Тема диаграммы: default, forest, dark, neutral, base |
| `-s, --save-theme` | Сохранить тему в .env как дефолтную |
| `-v, --verbose` | Включить debug-логирование |
| `--json-logs` | Выводить логи в JSON формате |

## Конфигурация (.env)

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `OPENAI_API_KEY` | API ключ | - |
| `OPENAI_BASE_URL` | URL API | `https://litellm.1bitai.ru` |
| `OPENAI_MODEL` | Модель | `gpt-4.1-mini` |
| `MERMAID_THEME` | Тема диаграммы | `default` |
| `MERMAID_BACKGROUND` | Цвет фона | `white` |
| `MERMAID_TIMEOUT` | Таймаут рендеринга (сек) | `60` |
| `PUPPETEER_CONFIG_PATH` | Путь к конфигу puppeteer | - |

## Разработка

```bash
# Установка с dev-зависимостями
pip install -e ".[dev]"

# Запуск тестов
pytest

# Линтинг
ruff check src/
```

## Сборка Docker образа

```bash
docker compose build
```

## Структура проекта

```
First_bit_test_task/
├── src/mermaid_generator/
│   ├── __init__.py          # Версия пакета
│   ├── ai_client.py         # Генерация Mermaid через AI + retry
│   ├── cli.py               # CLI интерфейс (Typer)
│   ├── config.py            # Настройки (Pydantic Settings)
│   ├── config_writer.py     # Безопасная запись в .env
│   ├── exceptions.py        # Исключения
│   ├── logging.py           # Настройка structlog
│   └── renderer.py          # Рендеринг через mermaid-cli
├── tests/
│   ├── __init__.py
│   ├── test_config.py       # Тесты конфигурации
│   └── test_unit.py         # Unit-тесты
├── .env                     # Конфигурация (не в git)
├── .env.example             # Пример конфигурации
├── .gitignore
├── Dockerfile               # Multi-stage сборка
├── docker-compose.yml
├── puppeteer-config.json    # Конфиг для Chromium в Docker
├── pyproject.toml           # Зависимости и метаданные
├── pytest.ini               # Конфиг pytest
└── README.md
```

