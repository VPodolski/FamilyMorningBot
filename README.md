# FamilyMorningBot

Telegram-бот для семьи, который отправляет утренний дайджест с полезной информацией: погода, дни рождения, задачи и меню на день.

## Установка и запуск

### Локальный запуск

1. Установите Python 3.11
2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` на основе `.env.example` и укажите необходимые переменные:
```env
BOT_TOKEN=your_telegram_bot_token
WEATHER_API_KEY=your_openweathermap_api_key
TIMEZONE=Europe/Moscow
DEFAULT_CITY=Moscow
MORNING_TIME_HOUR=8
MORNING_TIME_MINUTE=0
```

4. Создайте миграции базы данных:
```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

5. Запустите бота:
```bash
python -m app.main
```

### Запуск в Docker

1. Убедитесь, что у вас установлен Docker и docker-compose
2. Создайте файл `.env` как описано выше
3. Запустите бота:
```bash
docker-compose up -d
```

## Функционал

- Утренний дайджест с погодой, днями рождения и задачами
- Управление членами семьи
- Управление днями рождения
- Управление задачами
- Управление меню на неделю
- Интеграция с OpenWeatherMap для получения погоды
- Планировщик утренних сообщений

## Структура проекта

```
FamilyMorningBot/
├── app/                 # Основной код приложения
│   ├── __init__.py
│   ├── main.py          # Точка входа
│   ├── config.py        # Конфигурация
│   ├── db/              # Работа с базой данных
│   ├── models/          # Модели SQLAlchemy
│   ├── services/        # Бизнес-логика
│   ├── handlers/        # Обработчики команд бота
│   ├── scheduler/       # Планировщик задач
│   └── utils/           # Вспомогательные функции
├── alembic/             # Миграции базы данных
├── tests/               # Тесты
├── requirements.txt     # Зависимости
├── Dockerfile           # Docker-контейнер
├── docker-compose.yml   # Docker Compose конфигурация
└── README.md
```

## Миграции базы данных

Для создания и применения миграций используйте команды Alembic:

1. Создание новой миграции:
```bash
alembic revision --autogenerate -m "Описание миграции"
```

2. Применение миграций:
```bash
alembic upgrade head
```

3. Откат миграций:
```bash
alembic downgrade -1
```

## Тестирование

Для запуска тестов используйте команду:
```bash
pytest
```

Для запуска тестов с покрытием:
```bash
pytest --cov=app
```

## Линтер и форматтер

Для проверки кода с помощью линтера:
```bash
ruff check
```

Для автоматического форматирования кода:
```bash
black .