# 14. Hafta - Görev 5

## Amaç
Caltech-101 üzerinde sınıflandırıcıların doğruluklarını,
karmaşıklık matrislerini ve öznitelik gruplarını karşılaştırmak.

## Veri Kümesi
- Caltech-101
- 5 sınıf: airplanes, Motorbikes, watch, bonsai, butterfly
- Eğitim: 344 görüntü
- Test: 147 görüntü
- Seed: 42
- Öznitelikler: Renk (48), LBP (256), HOG (8100)

## En İyi Sınıflandırıcı

- Model: **SVM_Linear**
- Test doğruluğu: **%93.20**
- Doğru tahmin: **137 / 147**
- Yanlış tahmin: **10**

## Tüm Modellerin Karşılaştırılması

| Model | Doğru | Toplam | Doğruluk (%) |
|---|---:|---:|---:|
| SVM_Linear | 137 | 147 | 93.20 |
| SVM_RBF | 136 | 147 | 92.52 |
| Random_Trees | 133 | 147 | 90.48 |
| Kendi_Manhattan_k1 | 130 | 147 | 88.44 |
| Kendi_Manhattan_k3 | 130 | 147 | 88.44 |
| Kendi_Manhattan_k5 | 130 | 147 | 88.44 |
| Kendi_Kosinus_k3 | 119 | 147 | 80.95 |
| Kendi_Oklid_k3 | 119 | 147 | 80.95 |
| Kendi_Kosinus_k5 | 115 | 147 | 78.23 |
| Kendi_Oklid_k5 | 115 | 147 | 78.23 |
| Kendi_Kosinus_k1 | 114 | 147 | 77.55 |
| Kendi_Oklid_k1 | 114 | 147 | 77.55 |
| OpenCV_KNearest_k1 | 114 | 147 | 77.55 |
| OpenCV_KNearest_k5 | 113 | 147 | 76.87 |
| OpenCV_KNearest_k3 | 112 | 147 | 76.19 |

## Öznitelik Karşılaştırması - SVM_Linear

| Öznitelik | Boyut | Doğru | Doğruluk (%) |
|---|---:|---:|---:|
| Renk | 48 | 73 | 49.66 |
| LBP | 256 | 106 | 72.11 |
| HOG | 8100 | 139 | 94.56 |
| Hepsi | 8404 | 137 | 93.20 |

## Yanlış Sınıflandırılan 5 Görüntü

Aşağıdaki açıklamalar olası nedenlerdir.
Tek başına görsellerden kesin hata nedeni belirlenemez.

**1. image_0368.jpg**

- Gerçek sınıf: Motorbikes
- Tahmin: bonsai
- Olası neden: Motosikletin pozu ve karmaşık arka plan etkili olabilir.

**2. image_0218.jpg**

- Gerçek sınıf: watch
- Tahmin: butterfly
- Olası neden: Yansıma, saat şekli veya küçük nesne ölçeği etkili olabilir.

**3. image_0109.jpg**

- Gerçek sınıf: watch
- Tahmin: bonsai
- Olası neden: Yansıma, saat şekli veya küçük nesne ölçeği etkili olabilir.

**4. image_0206.jpg**

- Gerçek sınıf: watch
- Tahmin: airplanes
- Olası neden: Yansıma, saat şekli veya küçük nesne ölçeği etkili olabilir.

**5. image_0020.jpg**

- Gerçek sınıf: butterfly
- Tahmin: watch
- Olası neden: Kanat deseni, poz veya çiçekli arka plan etkili olabilir.


## Yöntem ve Değerlendirme

- Kendi k-NN ve OpenCV KNearest k=1, 3, 5 ile denenmiştir.
- Linear SVM, RBF SVM ve Random Trees karşılaştırılmıştır.
- Karmaşıklık matrisinde satırlar gerçek sınıfı,
  sütunlar tahmin edilen sınıfı gösterir.
- Öznitelik karşılaştırmasında eğitim/test ayrımı korunmuştur.
- Test verileri model eğitiminde kullanılmamıştır.

**Metodolojik sınırlılık:** En iyi model, aynı test kümesindeki
doğruluk sonuçları karşılaştırılarak seçilmiştir. Bu nedenle
seçilen modelin başarısı bağımsız ve tarafsız bir nihai
genelleme tahmini olarak değerlendirilmemelidir.
Bu karşılaştırma keşifsel niteliktedir.

## Dosyalar

- main.cpp: Öznitelik karşılaştırması yapan C++ programı
- tum_model_sonuclari.csv: 15 sınıflandırıcının doğrulukları
- karmasiklik_matrisleri.csv: Sayısal karmaşıklık matrisleri
- karmasiklik_gorselleri/: Her modelin matrisi
- tum_karmasiklik_matrisleri.png: Toplu matris görseli
- en_iyi_model_karmasiklik.png: En iyi modelin matrisi
- tum_modeller_dogruluk.png: Model karşılaştırma grafiği
- oznitellik_karsilastirma.csv: Dört öznitelik karşılaştırması
- oznitellik_tahminleri.csv: Dört grubun test tahminleri
- oznitellik_dogruluk.png: Öznitelik karşılaştırma grafiği
- yanlis_siniflandirilan_5_ornek.png: Hatalı örnekler
- yanlis_ornek_analizi.csv: Olası hata nedenleri
- tum_hatalar.csv: Yanlış tahmin edilen bütün test örnekleri

## Kaynak
https://data.caltech.edu/records/mzrjq-6wc02
