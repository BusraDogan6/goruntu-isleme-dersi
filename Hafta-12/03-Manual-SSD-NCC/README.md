# Hafta 12 - Görev 3: Manuel SSD ve NCC

## Amaç

Bu çalışmada NumPy kullanılarak `my_ssd` ve `my_ncc`
fonksiyonları yazılmıştır.

Sonuçlar OpenCV'nin `TM_SQDIFF` ve
`TM_CCOEFF_NORMED` yöntemleriyle karşılaştırılmıştır.

Ayrıca iki fonksiyon Fikstür B üzerinde denenmiş,
eğimli aydınlatmanın etkisi incelenmiştir.

## Kullanılan Formüller

SSD = Toplam((I - T)^2)

NCC = Toplam((I - Ortalama_I) * (T - Ortalama_T))
      / sqrt(Toplam((I - Ortalama_I)^2)
      * Toplam((T - Ortalama_T)^2))

Bu çalışmadaki NCC ortalama çıkarılmış
normalize çapraz korelasyondur (ZNCC).

## Uygulama

- Görüntüler gri seviyede okunmuştur.
- SSD ve NCC hesaplamaları NumPy ile yazılmıştır.
- Tam skor haritaları hesaplanmıştır.
- Hesaplama hızını artırmak için NumPy FFT ve
  kümülatif toplam işlemleri kullanılmıştır.
- OpenCV matchTemplate yalnızca referans
  sonuçları üretmek için kullanılmıştır.
- İki yöntem Fikstür A ve B üzerinde karşılaştırılmıştır.

## Sonuç Tablosu

| Fikstür | Yöntem | NumPy (ms) | OpenCV (ms) | MAE | Göreli MAE | NumPy Konumu | OpenCV Konumu |
|---|---|---:|---:|---:|---:|---|---|
| A | SSD | 211.929 | 24.222 | 0.068577 | 0.00000001 | (66, 286) | (66, 286) |
| A | NCC | 125.371 | 19.597 | 0.000002 | 0.00003436 | (66, 396) | (66, 396) |
| B | SSD | 71.703 | 19.492 | 0.183026 | 0.00000001 | (506, 286) | (506, 286) |
| B | NCC | 76.650 | 12.784 | 0.000002 | 0.00002882 | (506, 286) | (506, 286) |

## Fikstür B - Eğimli Işık Değerlendirmesi

SSD, iki görüntü bölgesindeki doğrudan piksel farklarını
kullandığından aydınlatma değişimlerine duyarlıdır.

NCC, yerel ortalamayı çıkarıp normalizasyon uyguladığı
için sabit parlaklık ve pozitif kontrast değişimlerine
karşı daha dayanıklıdır.

Fikstür B üzerindeki sonuçların değerlendirilmesinde
yalnızca skorlar değil, seçilen eşleşme konumları da
dikkate alınmalıdır.

NCC, uzamsal olarak değişen eğimli aydınlatmanın
etkisini tamamen ortadan kaldıramaz.

## Fikstür A - Skor Haritaları

![Fikstur A](sonuc/fikstur_A_skor_haritalari.png)

## Fikstür B - Skor Haritaları

![Fikstur B](sonuc/fikstur_B_skor_haritalari.png)

## Fikstür B - Eşleşme Konumları

![B eslesmeler](sonuc/fikstur_B_eslesmeler.png)

## Çalışma Süreleri

![Sureler](sonuc/sure_karsilastirma.png)

## Sonuç

NumPy ile yazılan fonksiyonların skor haritaları,
OpenCV referanslarıyla sayısal olarak karşılaştırılmıştır.

Küçük farklar kayan nokta hesaplama hassasiyetinden
ve farklı hesaplama yöntemlerinden kaynaklanabilir.

NumPy uygulamasında FFT ve kümülatif toplam kullanıldığı
için doğrudan dört iç içe Python döngüsü kullanılmamıştır.

## Kaynaklar

- OpenCV Template Matching:
  https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html
- NumPy FFT:
  https://numpy.org/doc/stable/reference/routines.fft.html


## Olculen Deney Sonuclari

| Fikstur | Yontem | NumPy (ms) | OpenCV (ms) | MAE | Eslesme |
|---|---|---:|---:|---:|---|
| A | SSD | 211.929 | 24.222 | 0.068577 | Ayni konum |
| A | NCC | 125.371 | 19.597 | 0.000002 | Ayni konum |
| B | SSD | 71.703 | 19.492 | 0.183026 | Ayni konum |
| B | NCC | 76.650 | 12.784 | 0.000002 | Ayni konum |

### Degerlendirme

Manuel SSD ve NCC fonksiyonlari her iki fiksturde
OpenCV ile ayni eslesme konumlarini bulmustur.

Skor haritalari arasindaki sayisal farklar kucuktur.
OpenCV uygulamasi bu testlerde daha hizli calismistir.

Fikstur B'de SSD ve NCC ayni konumu secmistir.
Dolayisiyla bu deney tek basina NCC'nin daha dogru
eslesme yaptigini kanitlamamaktadir.

NCC, ortalama parlakligi cikarip normalize ettigi icin
sabit parlaklik kaymasina ve pozitif kontrast
olceklenmesine SSD'den daha dayaniklidir.

Ancak uzamsal olarak degisen egimli isikta
NCC de etkilenebilir.

Calisma sureleri tek olcum oldugu icin
ortama gore degisebilir.
