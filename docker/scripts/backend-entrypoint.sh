#!/bin/sh

set -e

MAX_RETRIES="${DB_MAX_RETRIES:-60}"
RETRY_COUNT=0

# Backend başlamadan önce PostgreSQL servisine erişim kontrolü yapılır.
echo "Veritabanı servisi bekleniyor: ${POSTGRES_SERVER}:${POSTGRES_PORT}"

until python -c "import psycopg; psycopg.connect(host='${POSTGRES_SERVER}', port='${POSTGRES_PORT}', dbname='${POSTGRES_DB}', user='${POSTGRES_USER}', password='${POSTGRES_PASSWORD}').close(); print('Veritabanı bağlantısı hazır.')" >/dev/null 2>&1; do
  RETRY_COUNT=$((RETRY_COUNT + 1))
  if [ "$RETRY_COUNT" -ge "$MAX_RETRIES" ]; then
    echo "Veritabanı bağlantısı ${MAX_RETRIES} denemede kurulamadı. Backend başlatma iptal edildi."
    exit 1
  fi

  echo "Veritabanı henüz hazır değil, 2 saniye sonra tekrar denenecek..."
  sleep 2
done

# Uvicorn çalıştırılmadan önce uygulama dizinine geçilir.
cd /app

if [ "${RUN_DB_MIGRATIONS:-true}" = "true" ]; then
  echo "Alembic migration uygulanıyor..."
  alembic upgrade head
fi

if [ "${RUN_DB_SEED:-true}" = "true" ]; then
  echo "Seed verileri kontrol edilip uygulanıyor..."
  python app/db/seed_data.py
fi

echo "Backend servisi başlatılıyor."
exec uvicorn app.main:app --host "${APP_HOST:-0.0.0.0}" --port "${APP_PORT:-8000}" --reload
