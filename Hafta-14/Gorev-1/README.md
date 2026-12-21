# 14. Hafta - Görev 1

## Veri Kümesi
Caltech-101

Kaynak:
https://data.caltech.edu/records/mzrjq-6wc02

## Kullanılan Sınıflar
- airplanes
- Motorbikes
- watch
- bonsai
- butterfly

## Görev Açıklaması
Her sınıftan en fazla 100 görüntü seçilmiştir.

Veriler sınıf oranları korunarak:
- %70 eğitim
- %30 test

şeklinde rastgele ayrılmıştır.

Rastgelelik tohumu (seed): 42

## Kullanılan Teknolojiler
- C++17
- Google Colab
- std::filesystem
- std::mt19937
- std::shuffle

## Veri Dağılımı

| Sınıf | Eğitim | Test | Toplam |
|---|---:|---:|---:|
| airplanes | 70 | 30 | 100 |
| Motorbikes | 70 | 30 | 100 |
| watch | 70 | 30 | 100 |
| bonsai | 70 | 30 | 100 |
| butterfly | 64 | 27 | 91 |
| TOPLAM | 344 | 147 | 491 |

## Dosyalar
- main.cpp: Veri ayırma işlemini yapan C++ kaynak kodu
- veri_ayrimi.csv: Görüntülerin eğitim/test listesi
- ornek_gorseller.png: Eğitim kümesinden örnekler
- README.md: Görev açıklaması

## Derleme ve Çalıştırma
Kaynak görüntüler main.cpp dosyasında belirtilen
Colab klasörüne çıkarıldıktan sonra:

```bash
g++ main.cpp -std=c++17 -O2 -Wall -o program
./program
```

## Sonuç
Toplam 491 görüntü kullanılmıştır.

344 eğitim ve 147 test görüntüsü ayrılmıştır.

Eğitim ve test kümeleri arasında ortak
görüntü bulunmadığı kontrol edilmiştir.

Test görüntüleri eğitim için kullanılmamıştır.

Veri kümesinin tamamı GitHub'a yüklenmemiştir.
