# 3. Hafta - Uzamsal Filtreler ve Görüntü İyileştirme

Bu hafta OpenCV kullanılarak beş görev gerçekleştirilmiştir.

## Görev 1 - Kontrast Genişletme

Düşük kontrastlı gri görüntünün minimum ve maksimum piksel
değerleri manuel olarak bulunmuştur.

Yeni piksel değeri:

Yeni = 255 * (Eski - Minimum) / (Maksimum - Minimum)

Hazır normalizasyon fonksiyonu kullanılmamıştır.

## Görev 2 - Histogram Equalization

256 seviyeli histogram manuel hesaplanmıştır.
Histogramdan CDF oluşturulmuş ve bu değerlerle görüntü
eşitleme işlemi gerçekleştirilmiştir.

Hazır histogram ve histogram eşitleme fonksiyonları kullanılmamıştır.

## Görev 3 - CLAHE

OpenCV CLAHE uygulanmıştır.

Ayrıca manuel CLAHE fonksiyonu yazılmıştır.
Manuel yöntemde görüntü karolara ayrılmış, histogramlar
sınırlandırılmış, CDF hesaplanmış ve komşu karoların
sonuçları interpolasyon ile birleştirilmiştir.

## Görev 4 - Ortalama Filtresi

Gaussian gürültülü görüntüye 3x3 ortalama filtresi uygulanmıştır.

Konvolüsyon işlemi manuel iç içe döngülerle yapılmıştır.

Ortalama filtresi gürültüyü azaltırken kenarları da yumuşatır.

## Görev 5 - Median Filtresi

Salt-and-Pepper gürültülü görüntü üzerinde OpenCV'nin
5x5 median filtresi uygulanmıştır.

Daha sonra 5x5 median filtresi hazır filtre fonksiyonu
kullanılmadan manuel olarak yazılmıştır.

Median filtresi noktasal gürültüye karşı etkilidir.

## Not

Giriş görüntüsünden düşük kontrastlı, Gaussian gürültülü ve
Salt-and-Pepper gürültülü test görüntüleri üretilmiştir.

Kodlar ve karşılaştırma görselleri ilgili görev klasörlerindedir.
