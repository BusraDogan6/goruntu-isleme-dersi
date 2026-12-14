# Hafta 13 - Görev 2: ROI LBP, HOG ve Diğer Öznitelikler

## Amaç

Bir görüntünün belirli bir bölgesinden (ROI)
LBP, HOG, RGB ve gri seviye histogramları çıkararak
her birini sayısal öznitelik vektörüne dönüştürmek.

## Kullanılan Görüntü

Önceki görevde kullanılan meyve resmi kullanılmıştır.
Kırmızı elmanın belirli bir bölgesi ROI olarak seçilmiştir.

## Uygulanan Yöntemler

### LBP (Local Binary Pattern)

- ROI gri seviyeye dönüştürülmüştür.
- 3x3 komşuluk kullanılmıştır.
- Komşu pikseller merkez piksel ile karşılaştırılmıştır.
- 256 aralıklı normalize LBP histogramı oluşturulmuştur.

### HOG (Histogram of Oriented Gradients)

- ROI 128x128 piksele yeniden boyutlandırılmıştır.
- Sobel ile yatay ve dikey gradyanlar hesaplanmıştır.
- 8x8 piksellik hücreler kullanılmıştır.
- Her hücrede 9 yön aralığı hesaplanmıştır.
- 2x2 hücreli bloklara L2 normalizasyonu uygulanmıştır.
- Basitleştirilmiş HOG yöntemi kullanılmıştır.

### RGB Histogramı

- Kırmızı, yeşil ve mavi kanallar ayrı ayrı incelenmiştir.
- Her kanal için 16 aralık kullanılmıştır.
- Toplam 48 boyutlu vektör oluşturulmuştur.

### Gri Seviye Histogramı

- ROI'nin parlaklık dağılımı hesaplanmıştır.
- 16 aralıklı histogram oluşturulmuştur.

## Elde Edilen Öznitelik Vektörleri

| Öznitelik | Vektör Boyutu |
|---|---:|
| LBP | 256 |
| HOG | 8100 |
| RGB | 48 |
| Gri seviye | 16 |
| Birleştirilmiş | 8420 |

Bütün öznitelikler CSV ve NPY dosyalarına kaydedilmiştir.

Birleştirilmiş vektör oluşturulurken her öznitelik
grubu L2 normalizasyonuyla ölçeklendirilmiştir.

## Sonuç Görselleri

### ROI, LBP, HOG ve RGB

![Öznitelik Özeti](sonuc/oznitelik_ozet.png)

### HOG Görselleştirmesi

![HOG](sonuc/hog_gorsellestirme.png)

### LBP Kod Haritası

![LBP](sonuc/lbp_haritasi.png)

### Gri Seviye Histogramı

![Gri Histogram](sonuc/gri_histogrami.png)

## Sonuç ve Yorum

LBP görüntünün yerel dokusunu temsil eder.

HOG görüntüdeki kenar yönelimlerini temsil eder.

RGB histogramı renk dağılımını gösterir.

Gri seviye histogramı parlaklık dağılımını gösterir.

Farklı öznitelikler birleştirilerek ROI'nin renk,
doku ve kenar bilgilerini içeren sayısal bir
görüntü tanımı elde edilmiştir.

## Kullanılan Teknolojiler

- Python
- OpenCV
- NumPy
- Pandas
- Matplotlib
- Google Colab
