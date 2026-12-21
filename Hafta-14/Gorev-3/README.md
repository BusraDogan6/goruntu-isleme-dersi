# 14. Hafta - Görev 3

## Amaç
Kendi k-NN sınıflandırıcımızın OpenCV KNearest
ile karşılaştırılması.

## Veri
- Caltech-101: 5 sınıf
- Eğitim: 344 görüntü
- Test: 147 görüntü
- Öznitelikler: Renk + LBP + HOG
- Boyut: 8404
- Ön işleme: Görev 2

## Yöntemler
C++ ile sıfırdan k-NN sınıflandırıcı yazılmıştır.

Yakınlık ölçüleri:
- Öklid uzaklığı
- Kosinüs uzaklığı
- Manhattan uzaklığı

Öklid hesaplamasında sıralama için kareli
uzaklık kullanılmıştır; komşu sırası aynıdır.

OpenCV tarafında:
cv::ml::KNearest / BRUTE_FORCE

k değerleri: 1, 3, 5.

Eşit oylarda kendi sınıflandırıcımız
toplam komşu uzaklığını, sonra sınıf
numarasını kullanır. OpenCV'nin
eşitlik çözümü farklı olabilir.

## Dosyalar
- main.cpp: C++ kodu
- sonuclar.csv: Doğruluk karşılaştırması
- tahminler.csv: Test görüntülerinin tahminleri
- knn_karsilastirma.png: Doğruluk grafiği
- README.md: Görev açıklaması

## Veri sızıntısı kontrolü
Yalnızca eğitim kümesindeki 344 öznitelik
ve etiket model için kullanılmıştır.

Test kümesindeki 147 örnek yalnızca
tahmin ve doğruluk hesabında kullanılmıştır.

## Not
Geçen haftaki yakınlık ölçütünün kaynak
koduyla eşleşmesi ayrıca doğrulanmalıdır.
