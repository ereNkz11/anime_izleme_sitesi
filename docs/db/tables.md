# Veritabanı Tablo Açıklamaları

## users

- Platform kullanıcıları
- Alanlar: kimlik, ad/soyad, e-posta, şifre hash, avatar URL, rol, hesap durumu, zaman damgaları

## roles

- Rol tanımları (`member`, `content_manager`, `admin`)

## animes

- Anime ana kayıtları
- Alanlar: başlık, slug, açıklama, yıl, yaş derecesi, kapak URL, oluşturan kullanıcı

## genres

- Tür sözlüğü (Action, Fantasy vb.)

## anime_genres

- Anime ve türler arasında çoktan-çoğa ilişki tablosu

## seasons

- Animeye ait sezon kayıtları
- `anime_id` ile `animes` tablosuna bağlı

## episodes

- Sezona ait bölüm kayıtları
- Premium/ücretsiz ayrımı ve süre bilgisi içerir

## favorites

- Kullanıcıların favori anime kayıtları
- `user_id + anime_id` tekillik kuralı uygulanır

## user_lists

- Favoriler dışında kullanıcıya ait özel liste başlıkları (ör. Watchlist, Sonra İzle)
- `user_id + name` tekillik kuralı uygulanır

## user_list_items

- Özel listeler içindeki anime üyelik kayıtları
- `list_id + anime_id` tekillik kuralı uygulanır

## reviews

- Kullanıcı yorumları
- Moderasyon durumu: `pending`, `approved`, `rejected`

## ratings

- Kullanıcı puanları
- `user_id + anime_id` tekillik kuralı ile upsert mantığı desteklenir

## watch_history

- Kullanıcının bölüm bazlı izleme ilerlemesi
- İzlenen süre ve tamamlanma işareti tutulur

## subscriptions

- Kullanıcı abonelik kayıtları
- Plan adı, başlangıç/bitiş tarihleri ve aktiflik kontrolü için tarih alanları bulunur
