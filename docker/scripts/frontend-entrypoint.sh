#!/bin/sh

set -e

# Frontend container açıldığında bağımlılıklar eksikse otomatik yüklenir.
if [ ! -d "/app/node_modules/next" ]; then
  echo "Frontend bağımlılıkları yükleniyor..."
  npm install
fi

# Next.js geliştirme sunucusu dış erişime açık şekilde başlatılır.
echo "Frontend servisi başlatılıyor."
exec npm run dev -- --hostname 0.0.0.0 --port 3000