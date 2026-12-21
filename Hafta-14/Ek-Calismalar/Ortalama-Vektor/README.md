# Ek Çalışma — Ortalama Vektör ile Görüntü Sınıflandırma

## 1. Amaç

Bu çalışmada 14. hafta Görev 3'te gerçekleştirilen
k-NN sınıflandırıcısına alternatif olarak,
ortalama öznitelik vektörüne dayalı sınıflandırma
yöntemi denenmiştir.

Bu deney zorunlu görevlere ek olarak hazırlanmıştır.

## 2. Veri Kümesi

- Caltech-101
- Sınıf sayısı: 5
- Eğitim görüntüsü: 344
- Test görüntüsü: 147
- Öznitelik boyutu: 8404
- Renk histogramı + LBP + HOG

## 3. Yöntem

Nearest Centroid (En Yakın Sınıf Merkezi)
yaklaşımı kullanılmıştır.

Her sınıftaki eğitim görüntülerinin öznitelik
vektörlerinin aritmetik ortalaması hesaplanmıştır.

Matematiksel ifade:

mu_c = (1 / N_c) * sum(x_i)

Burada:
- mu_c: Sınıfın ortalama vektörü
- N_c: Sınıftaki eğitim görüntüsü sayısı
- x_i: Görüntünün öznitelik vektörü

Yeni bir test görüntüsü, beş sınıfın ortalama
vektörlerine göre değerlendirilmiştir.

Kullanılan uzaklık ölçüleri:
- Öklid uzaklığı
- Kosinüs uzaklığı

## 4. Ortalama Vektör Sonuçları

| Yöntem | Doğru / Test | Doğruluk |
|---|---:|---:|
| Ortalama_Oklid | 93/147 | %63.27 |
| Ortalama_Kosinus | 93/147 | %63.27 |

## 5. k-NN ile Karşılaştırma

| Yöntem | k | Doğruluk |
|---|---:|---:|
| Kendi_Oklid | 1 | %77.55 |
| OpenCV_KNearest | 1 | %77.55 |
| Kendi_Oklid | 3 | %80.95 |
| OpenCV_KNearest | 3 | %76.19 |
| Kendi_Oklid | 5 | %78.23 |
| OpenCV_KNearest | 5 | %76.87 |

## 6. Değerlendirme

Ortalama vektör yöntemi, bütün bir sınıfı tek
bir temsilci vektör ile ifade eder.

Avantajları:
- Daha az uzaklık hesabı gerektirir.
- Sınıflandırma işlemi basitleşir.
- Eğitim kümesi beş ortalama vektörle temsil edilir.

Dezavantajları:
- Aynı sınıftaki farklı görünüşleri tek merkezde toplar.
- Sınıf içi çeşitlilik kaybolabilir.
- Sınıflar birbirine yakın ortalamalara sahip olabilir.

Bu deneyde k-NN, ortalama vektör yönteminden
daha yüksek test doğruluğu sağlamıştır.

Öklid ve kosinüs yöntemlerinin aynı doğruluğa
ulaşması bütün görüntüler için aynı tahminleri
yaptıkları anlamına gelmez.

## 7. Dosyalar

- main.cpp: C++ kaynak kodu
- sonuclar.csv: Doğruluk sonuçları
- tahminler.csv: Test tahminleri
- karmasiklik_matrisleri.csv: Karmaşıklık matrisleri
- ortalama_vektorler.yml.gz: Sınıf ortalamaları
- karsilastirma.png: Karşılaştırma grafiği

## 8. Veri Güvenliği

Sınıf ortalamaları yalnızca eğitim görüntülerinden
hesaplanmıştır. Test görüntüleri eğitimde kullanılmamıştır.

## Veri Kümesi

https://data.caltech.edu/records/mzrjq-6wc02
