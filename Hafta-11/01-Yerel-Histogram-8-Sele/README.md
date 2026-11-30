# Hafta 11 - Görev 1
## Yerel 8 Seleli Parlaklık Histogramı

Bu uygulamada her pikselin çevresindeki 7x7 komşuluk için 8 seleli parlaklık histogramı hesaplanmıştır.

### Yöntem

1. Görüntü OpenCV ile açılmış ve gri tona dönüştürülmüştür.
2. Her pikselin 7x7 komşuluğundaki parlaklık değerleri incelenmiştir.
3. 0-255 aralığı, 32 genişliğinde 8 histogram selesine ayrılmıştır.
4. En fazla piksel içeren selenin ID değeri bulunmuştur.
5. Çıktı pikseline bu ID yazılmıştır.
6. Son görüntüde piksel değerleri 32 ile çarpılarak kaydedilmiştir.

### Kullanılan Formül

Sele ID = Parlaklık / 32

Çıktı = En yüksek frekanslı sele ID x 32

### Sele Aralıkları

| Sele ID | Parlaklık aralığı | Çıktı |
|---|---|---|
| 0 | 0-31 | 0 |
| 1 | 32-63 | 32 |
| 2 | 64-95 | 64 |
| 3 | 96-127 | 96 |
| 4 | 128-159 | 128 |
| 5 | 160-191 | 160 |
| 6 | 192-223 | 192 |
| 7 | 224-255 | 224 |

### Sonuç ve Yorum

Çıktı görüntüsü en fazla 8 farklı gri seviyeden oluşmaktadır.

Her pikselin doğrudan kendi parlaklığı yerine komşuluğundaki en sık görülen parlaklık sınıfı kullanılmıştır.

Bu işlem küçük parlaklık değişimlerini azaltabilir, ancak bazı görüntü detaylarının kaybolmasına neden olabilir.

### Uygulama

- Dil: C++
- Kütüphane: OpenCV
- Komşuluk: 7x7
- Histogram sele sayısı: 8
- Histogram hesabı: Manuel iç içe döngüler

Hazır histogram hesaplama fonksiyonu kullanılmamıştır.
