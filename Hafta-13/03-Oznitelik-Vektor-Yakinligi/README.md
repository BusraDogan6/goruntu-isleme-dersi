# Hafta 13 - Görev 3: Öznitelik Vektörlerinin Yakınlığı

## Amaç

İki öznitelik vektörünün birbirine ne kadar yakın
olduğunu hesaplayacak bir ölçüt yazmak ve gerçeklemek.

## Kullanılan Yöntem

Öklid uzaklığı (Euclidean Distance) kullanılmıştır.

Formül:

d(A,B) = sqrt(sum((A_i - B_i)^2))

Uzaklık küçüldükçe iki vektör birbirine daha yakındır.
Aynı vektörün kendisiyle uzaklığı sıfırdır.

## Kullanılan Görsel ve ROI

Önceki görevlerde kullanılan meyve görseli seçilmiştir.

Üç ROI kullanılmıştır:

1. Kırmızı elma - birinci bölge
2. Kırmızı elma - yakınındaki ikinci bölge
3. Yeşil elma

Önceki görevden elde edilen kırmızı elmanın
RGB histogram öznitelik vektörü yeniden kullanılmıştır.

## Öznitelik Çıkarma

Her ROI için:

- Kırmızı kanalda 16 histogram aralığı
- Yeşil kanalda 16 histogram aralığı
- Mavi kanalda 16 histogram aralığı

Toplam 48 boyutlu öznitelik vektörü oluşturulmuştur.

Histogramlar normalize edilmiştir.
Karşılaştırılan bütün vektörler aynı boyuttadır.

## Deney Sonuçları

| Karşılaştırma | Öklid Uzaklığı |
|---|---:|
| Kirmizi 1 - Kendisi | 0.000000 |
| Kirmizi 1 - Kirmizi 2 | 0.188196 |
| Kirmizi 1 - Yesil Elma | 0.712112 |

## Sonuçların Yorumlanması

Kirmizi elmanin iki bolgesi arasindaki uzaklik, kirmizi ve yesil elma arasindaki uzakliktan kucuktur.

Öklid uzaklığı, vektörler arasındaki sayısal
farkı ölçer. Buradaki sonuçlar RGB histogramına
göre renk dağılımlarının yakınlığını gösterir.

Renk histogramı piksellerin konumlarını dikkate
almadığından iki farklı nesne de benzer renk
dağılımlarına sahipse yakın vektörler üretebilir.

Bu nedenle küçük uzaklık her zaman iki nesnenin
aynı nesne olduğunu kanıtlamaz.

## Sonuç Görselleri

### Karşılaştırılan ROI Bölgeleri

![ROI](sonuc/roi_karsilastirma.png)

### Öznitelik Vektörleri

![Vektörler](sonuc/vektor_karsilastirma.png)

### Öklid Uzaklıkları

![Uzaklıklar](sonuc/uzaklik_grafigi.png)

## Kaydedilen Dosyalar

- Vektör yakınlık hesaplama kaynak kodu
- 48 boyutlu öznitelik vektörleri (CSV ve NPY)
- Öklid uzaklığı sonuçları (CSV)
- ROI ve karşılaştırma grafikleri

## Kullanılan Teknolojiler

Python, OpenCV, NumPy, Pandas ve Matplotlib.
