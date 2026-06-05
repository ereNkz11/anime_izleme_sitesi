-- PostgreSQL container ilk kez oluşturulurken bu dosya otomatik çalıştırılır.
-- Bu etapta yalnızca temel eklentiler ve kurulum doğrulaması tanımlanır.
-- Uygulama veritabanı ve kullanıcısı PostgreSQL resmi imajı tarafından
-- POSTGRES_DB ve POSTGRES_USER değişkenleriyle ilk açılışta otomatik oluşturulur.
-- Bu nedenle burada tekrar CREATE DATABASE veya CREATE USER çalıştırılmaz.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Başlangıç mesajı yalnızca kurulum loglarında görünür.
DO $$
BEGIN
    RAISE NOTICE 'Anime İzleme Platformu veritabanı başlangıç ayarları uygulandı.';
END
$$;
