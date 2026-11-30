# Hafta 11 - Görev 2
## LBP (Local Binary Patterns) Öznitelik Çıkarma

Bu uygulamada bir görüntüden LBP öznitelikleri manuel olarak çıkarılmıştır.

### Kullanılan Yöntem

1. Görüntü OpenCV ile açılmış ve gri tona dönüştürülmüştür.
2. Her piksel için 3x3 komşuluk incelenmiştir.
3. Merkez pikselin çevresindeki 8 piksel, merkez piksel ile karşılaştırılmıştır.
4. Komşu piksel merkezden büyük veya eşitse 1, küçükse 0 atanmıştır.
5. Elde edilen 8 bit birleştirilerek 0-255 arasında bir LBP kodu hesaplanmıştır.
6. Her pikselin LBP kodu çıktı görüntüsüne yazılmıştır.
7. LBP öznitelik görüntüsü ve histogramı görselleştirilmiştir.

### LBP Hesaplama

Komşu piksel >= Merkez piksel ise bit = 1

Komşu piksel < Merkez piksel ise bit = 0

LBP = Toplam(bit[i] x 2^i)

Komşular sol üstten başlayarak saat yönünde incelenmiştir.

### Sonuç ve Yorum

LBP, doğrudan piksel parlaklığını değil, komşu pikseller arasındaki yerel parlaklık ilişkilerini temsil eder.

Bu nedenle LBP görüntüsü orijinal görüntüden farklı görünür.

LBP sayesinde görüntüdeki dokular ve yerel örüntüler incelenebilir.

LBP yöntemi doku analizi, yüz tanıma ve örüntü tanıma uygulamalarında kullanılabilir.

Düşük kontrastlı veya gürültülü bölgelerde LBP kodları değişkenlik gösterebilir.

### Kullanılan Teknolojiler

- C++
- OpenCV
- Manuel 3x3 LBP algoritması
- Matplotlib ile görselleştirme

Hazır LBP fonksiyonu kullanılmamıştır.
