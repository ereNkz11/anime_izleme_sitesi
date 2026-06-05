FROM python:3.12-slim

# Python çıktılarının daha okunabilir olması ve gereksiz pyc üretmemesi sağlanır.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Önce bağımlılık dosyaları kopyalanarak Docker katman önbelleği verimli kullanılır.
COPY backend/requirements/base.txt /tmp/requirements-base.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements-base.txt

# Uygulama kodu ve başlangıç betiği container içine alınır.
COPY backend/app /app/app
COPY docker/scripts/backend-entrypoint.sh /usr/local/bin/backend-entrypoint.sh
RUN chmod +x /usr/local/bin/backend-entrypoint.sh

EXPOSE 8000

# Varsayılan başlatma komutu docker-compose tarafından çağrılır.
CMD ["/usr/local/bin/backend-entrypoint.sh"]
