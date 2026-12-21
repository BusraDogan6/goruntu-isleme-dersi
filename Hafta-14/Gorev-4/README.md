# 14. Hafta - Görev 4

## Amaç
Caltech-101 veri kümesi üzerinde SVM Linear,
SVM RBF ve Random Trees modellerini eğitmek.

## Veri
- Eğitim: 344 görüntü
- Test: 147 görüntü
- Öznitelik: 8404
- Sınıf sayısı: 5
- Ön işleme: Görev 2

## Kullanılan Teknolojiler
C++17 ve OpenCV ML.

## SVM
- C_SVC sınıflandırma
- Linear ve RBF çekirdekleri
- Parametre seçimi: trainAuto()
- 3 katlı çapraz doğrulama
- C adayları: 0.1, 1, 10
- RBF gamma adayları: 0.1, 1, 10

## Random Trees
- En fazla 60 ağaç
- Maksimum derinlik: 15
- Minimum örnek sayısı: 2

## Model Kaydetme
Modeller modeller/ klasörüne kaydedilir.

Test aşamasında modeller dosyadan tekrar yüklenir.
Orijinal ve yüklenmiş model tahminleri karşılaştırılır.

## Dosyalar
- main.cpp
- modeller/svm_linear.yml
- modeller/svm_rbf.yml
- modeller/random_trees.yml
- model_sonuclari.csv
- tahminler.csv
- test_resimleri.csv
- parametreler.txt
- README.md

## Veri Sızıntısı
trainAuto yalnızca eğitim verilerini kullanır.
147 test görüntüsü sadece değerlendirmede kullanılır.

## Veri Kümesi
https://data.caltech.edu/records/mzrjq-6wc02
