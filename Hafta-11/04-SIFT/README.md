# Hafta 11 - Görev 4
## SIFT (Scale-Invariant Feature Transform)

Bu uygulamada bir görüntüden SIFT öznitelikleri çıkarılmış
ve tespit edilen anahtar noktalar görselleştirilmiştir.

## Kullanılan Yöntem

1. Görüntü OpenCV ile okunmuştur.
2. Görüntü gri tona dönüştürülmüştür.
3. OpenCV SIFT algoritması oluşturulmuştur.
4. detectAndCompute() ile anahtar noktalar ve öznitelikler hesaplanmıştır.
5. Anahtar noktalar görüntü üzerinde gösterilmiştir.
6. SIFT öznitelikleri CSV dosyasına kaydedilmiştir.

## SIFT Özellikleri

SIFT, görüntüdeki ayırt edici anahtar noktaları tespit eder.

Her anahtar nokta için:
- X ve Y koordinatları
- Ölçek bilgisi
- Yön bilgisi
- 128 boyutlu öznitelik vektörü

elde edilir.

## Görselleştirme

Anahtar noktalar OpenCV drawKeypoints() fonksiyonu ile çizilmiştir.

DRAW_RICH_KEYPOINTS kullanılarak noktaların
ölçek ve yön bilgileri görselleştirilmiştir.

## Sonuç ve Yorum

SIFT, görüntüdeki belirgin yerel yapıları tespit etmek için
kullanılan bir öznitelik çıkarma algoritmasıdır.

Anahtar noktalar özellikle köşe, kenar ve belirgin
desenlerin bulunduğu bölgelerde tespit edilebilir.

SIFT, ölçek ve dönme değişimlerine karşı dayanıklıdır.

Nesne tanıma, görüntü eşleştirme ve panorama oluşturma
gibi uygulamalarda kullanılabilir.

## Kullanılan Teknolojiler

- C++
- OpenCV
- SIFT
- Matplotlib
- Google Colab

Bu uygulamada OpenCV'nin hazır SIFT fonksiyonu kullanılmıştır.
