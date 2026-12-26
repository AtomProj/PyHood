# Базовый минимальный образ с Python 3.12 (воспроизводимость на любом сервере!)
FROM python:3.12-slim

# Отключаем буферизацию stdout (чтобы JSON-логи сразу попадали в docker logs)
# и запрещаем создание .pyc файлов внутри контейнера
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1. Сначала копируем ТОЛЬКО requirements.txt — Docker закэширует слой с библиотеками,
#    и пересборка после правок кода будет занимать 1 секунду вместо минуты!
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Копируем исходники и учебную базу знаний (без .env — секреты передаём при запуске!)
COPY app/ ./app/
COPY data/docs/ ./data/docs/
COPY evals/ ./evals/

# 3. Запускаем контейнер от непривилегированного пользователя (правило безопасности!)
RUN useradd -m appuser && mkdir -p /app/data && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Автоматическая проверка живости сервиса
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health').read()"

CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
