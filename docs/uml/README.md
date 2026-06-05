# UML Paket İçeriği

Bu klasör, repo içinde doğrulanabilir UML kaynak setini içerir. Tüm dosyalar Mermaid formatındadır ve IDE eklentisi veya Mermaid CLI ile render edilebilir.

## Diyagram Listesi

- `use-case.mmd`: Kullanıcı rollerine göre ana use-case akışları
- `class-diagram.mmd`: Temel domain sınıfları ve ilişkiler
- `sequence-watch-flow.mmd`: Bölüm izleme + izleme geçmişi güncelleme sırası
- `activity-custom-list.mmd`: Özel liste (watchlist/custom list) aktivite akışı

Not: İzleme sequence diyagramında premium bölümler için backend seviyesinde aktif abonelik zorunluluğu gösterilir.

## Doğrulama

- Kaynak doğrulama: Mermaid syntax kontrolü
- İçerik doğrulama: endpoint ve model isimleri kod tabanıyla birebir eşleştirildi
- Güncelleme kuralı: yeni modül eklendiğinde ilgili `.mmd` dosyası güncellenir
