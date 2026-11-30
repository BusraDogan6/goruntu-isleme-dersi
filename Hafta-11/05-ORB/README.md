# Hafta 11 - Görev 5
## ORB (Oriented FAST and Rotated BRIEF)

Bu uygulamada verilen bir görüntüden ORB öznitelikleri çıkarılmış
ve tespit edilen anahtar noktalar görselleştirilmiştir.

## Kullanılan Yöntem

1. Görüntü OpenCV ile okunmuştur.
2. Görüntü gri tona dönüştürülmüştür.
3. OpenCV ORB algoritması oluşturulmuştur.
4. detectAndCompute() ile anahtar noktalar tespit edilmiştir.
5. Her anahtar noktanın ORB öznitelikleri hesaplanmıştır.
6. Anahtar noktalar görüntü üzerinde işaretlenmiştir.
7. Ölçek ve yön bilgileri ayrıca görselleştirilmiştir.
8. Öznitelikler CSV dosyasına kaydedilmiştir.

## ORB Özellikleri

ORB iki temel yöntemden oluşur:

- Oriented FAST: Anahtar noktaların tespiti ve yönlerinin belirlenmesi.
- Rotated BRIEF: Anahtar noktalar için ikili öznitelik oluşturulması.

Her anahtar nokta için konum, ölçek ve yön bilgisi elde edilir.

Varsayılan ORB tanımlayıcısı 32 bayt, yani 256 bittir.

## Kullanılan Parametreler

| Parametre | Değer |
|---|---|
| Algoritma | ORB |
| İstenen maksimum anahtar nokta | 800 |
| Tanımlayıcı boyutu | 32 bayt |
| Tanımlayıcı türü | Binary |
| Görselleştirme | drawKeypoints |

## Sonuç ve Yorum

ORB algoritması görüntüdeki köşe ve belirgin yerel
yapıları tespit etmek için kullanılmıştır.

Tespit edilen anahtar noktalar görüntü üzerinde
yeşil işaretlerle gösterilmiştir.

Ayrıca noktaların ölçek ve yön bilgileri
çemberler ve çizgilerle görselleştirilmiştir.

ORB, SIFT algoritmasına göre genellikle daha düşük
hesaplama maliyetine sahiptir.

Bu nedenle gerçek zamanlı görüntü işleme,
nesne tanıma ve görüntü eşleştirme
uygulamalarında kullanılabilir.

## Kullanılan Teknolojiler

- C++
- OpenCV
- ORB
- Matplotlib
- Google Colab

Bu uygulamada OpenCV'nin hazır ORB algoritması kullanılmıştır.
