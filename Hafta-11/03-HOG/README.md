# Hafta 11 - Görev 3
## HOG (Histogram of Oriented Gradients) Öznitelik Çıkarma

Bu çalışmada verilen bir görüntüden HOG öznitelikleri çıkarılmış ve öznitelik görüntüsü görselleştirilmiştir.

OpenCV'nin hazır HOGDescriptor fonksiyonu kullanılmamıştır. HOG öznitelik hesaplama işlemleri manuel olarak gerçekleştirilmiştir.

## Kullanılan Yöntem

1. Görüntü gri tona dönüştürülmüştür.
2. Sobel ile yatay ve dikey gradyanlar hesaplanmıştır.
3. Her pikselin gradyan büyüklüğü ve yönü bulunmuştur.
4. Görüntü 8x8 piksel boyutunda hücrelere ayrılmıştır.
5. Her hücre için 9 yönlü gradyan histogramı oluşturulmuştur.
6. Komşu 2x2 hücrelik bloklarda L2 normalizasyonu uygulanmıştır.
7. HOG öznitelik vektörü elde edilmiştir.
8. Gradyan yönleri çizgilerle görselleştirilmiştir.

## HOG Parametreleri

| Parametre | Değer |
|---|---|
| Hücre boyutu | 8x8 piksel |
| Histogram sele sayısı | 9 |
| Yön aralığı | 0-180 derece |
| Her selenin genişliği | 20 derece |
| Blok boyutu | 2x2 hücre |
| Normalizasyon | L2 |

## Sonuç ve Yorum

HOG öznitelikleri görüntüdeki kenar ve şekil bilgilerini temsil eder.

Gradyan büyüklüğü, parlaklık değişiminin ne kadar güçlü olduğunu; gradyan yönü ise değişimin yönünü gösterir.

HOG görselleştirmesinde çizgilerin yönü ilgili hücredeki gradyan yönünü, uzunluğu ise göreli gradyan gücünü temsil etmektedir.

HOG görüntüsü orijinal fotoğrafa benzemek zorunda değildir çünkü doğrudan renk veya parlaklık yerine yerel gradyan özelliklerini göstermektedir.

Blok normalizasyonu sayesinde yerel parlaklık ve kontrast değişimlerinin etkisi azaltılabilir.

## LBP ile Farkı

LBP, komşu piksellerin merkez piksele göre büyük veya küçük olmasını inceleyerek yerel doku kodları oluşturur.

HOG ise gradyan büyüklüklerini ve yönlerini kullanarak görüntünün kenar ve şekil özelliklerini temsil eder.

## Kullanılan Teknolojiler

- C++
- OpenCV
- Manuel HOG histogram hesabı
- 2x2 blok normalizasyonu
- Matplotlib ile görselleştirme
