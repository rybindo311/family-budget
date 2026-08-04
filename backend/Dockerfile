# --- Этап 1: Сборка зависимостей ---
FROM python:3.14-slim AS builder

# Установка системных утилит для сборки (если пригодятся для некоторых пакетов)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Настройка переменных окружения для Poetry
ENV POETRY_VERSION=2.3.3 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1

# Установка Poetry в систему
RUN pip install --no-cache-dir "poetry==$POETRY_VERSION"
# Добавляем Poetry в PATH сборщика, чтобы применить конфиг
ENV PATH="$POETRY_HOME/bin:$PATH"

WORKDIR /app

# Копируем только файлы зависимостей для эффективного кэширования слоев Docker
COPY pyproject.toml poetry.lock* ./

# ИСПРАВЛЕНО ДЛЯ POETRY 2.x: Жестко заставляем создать .venv внутри /app
RUN poetry config virtualenvs.in-project true \
    && poetry install --no-root --only main


# --- Этап 2: Финальный легковесный образ ---
FROM python:3.14-slim AS runner

WORKDIR /app

# Настройка Python, чтобы логи выводились сразу, без буферизации
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Копируем созданное виртуальное окружение из этапа сборки
COPY --from=builder /app/.venv /app/.venv

# Активируем виртуальное окружение через PATH
ENV PATH="/app/.venv/bin:$PATH"

# Копируем исходный код приложения
COPY ./src /app/src

# Открываем порт для FastAPI (по умолчанию 8000)
EXPOSE 8000

# ИСПРАВЛЕНО: Добавлен лог-уровень uvicorn, чтобы в PyCharm сразу пошли логи
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--log-level", "debug"]
