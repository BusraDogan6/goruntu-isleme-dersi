# 14. Hafta - Görev 2

## Amaç
Caltech-101 görüntülerinden renk histogramı,
LBP ve HOG öznitelikleri çıkarılarak birleştirilmesi.

## Yöntem
- Dil: C++17
- Kütüphane: OpenCV
- ROI: Görüntünün tamamı, 128x128'e yeniden boyutlandırma
- Renk histogramı: BGR, kanal başına 16 bin (48)
- LBP: 8 komşulu temel LBP histogramı (256)
- HOG: 16x16 blok, 8x8 blok adımı,
  8x8 hücre, 9 yön (8100)
- Normalizasyon: Her öznitelik grubu için L2,
  birleşik vektör için yeniden L2
- Toplam öznitelik: 8404

## Veri Dağılımı
- Eğitim: 344 görüntü
- Test: 147 görüntü
- Sınıf sayısı: 5
- Önceki görevdeki seed: 42
- Veri sızıntısı: Eğitim/test ayrımı korunur.

## Veri Türleri
- Öznitelik matrisleri: CV_32F
- Etiket vektörleri: CV_32S

## Sınıf Etiketleri
0: airplanes
1: Motorbikes
2: watch
3: bonsai
4: butterfly

## Dosyalar
- main.cpp: C++ kaynak kodu
- egitim.yml.gz: Eğitim öznitelikleri ve etiketleri
- test.yml.gz: Test öznitelikleri ve etiketleri
- etiketler.csv: Sınıf/etiket eşleştirmesi
- roi_ornekleri.png: Eğitim görüntülerinden ROI örnekleri
- lbp_ornekleri.png: LBP örnek görüntüleri

## Önemli
Test verileri eğitim aşamasında kullanılmaz.
Öznitelik normalizasyonu her görüntü üzerinde
bağımsız gerçekleştirilir.

Veri kümesi: https://data.caltech.edu/records/mzrjq-6wc02
