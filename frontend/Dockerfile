FROM node:20-alpine

# Next.js telemetri gönderimini kapatır.
ENV NEXT_TELEMETRY_DISABLED=1

WORKDIR /app

# Bağımlılıklar ayrı katmanda kurulup önbellek avantajı sağlanır.
COPY frontend/package*.json ./
RUN npm install

# Uygulamanın geri kalan kaynak dosyaları ve başlangıç betiği container içine alınır.
COPY frontend /app
COPY docker/scripts/frontend-entrypoint.sh /usr/local/bin/frontend-entrypoint.sh
RUN chmod +x /usr/local/bin/frontend-entrypoint.sh

EXPOSE 3000

# Geliştirme odaklı başlangıç komutu docker-compose içinde de açıkça tanımlanır.
CMD ["/usr/local/bin/frontend-entrypoint.sh"]
