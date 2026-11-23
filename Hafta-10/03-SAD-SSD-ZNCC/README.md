
# Hafta 10 - Görev 3
## Stereo Eşleştirmede SAD, SSD ve ZNCC Karşılaştırması

Bu çalışmada stereo eşleştirme algoritmasında blok benzerliğini ölçmek için üç farklı yöntem kullanılmıştır:

- SAD
- SSD
- ZNCC

StereoBM kullanılmamıştır. Kendi blok eşleştirme fonksiyonumuz geliştirilmiş ve SAD, SSD ve ZNCC fonksiyonları aynı parametre sayı ve türleri ile gerçeklenmiştir.

Bu fonksiyonlar ortak blok eşleştirme fonksiyonuna function pointer kullanılarak gönderilmiştir.

## SAD

SAD (Sum of Absolute Differences), sol ve sağ görüntüdeki bloklarda karşılık gelen pikseller arasındaki mutlak farkların toplamını hesaplar.

SAD = Σ |L - R|

En küçük SAD değeri en iyi eşleşme olarak kabul edilir.

## SSD

SSD (Sum of Squared Differences), pikseller arasındaki farkların karesini alarak toplar.

SSD = Σ (L - R)^2

En küçük SSD değeri en iyi eşleşme olarak kabul edilir.

## ZNCC

ZNCC (Zero Mean Normalized Cross Correlation), blokların ortalama değerlerini çıkararak normalize edilmiş korelasyon hesaplar.

ZNCC değeri 1'e yaklaştıkça blokların benzerliği artar.

Bu nedenle SAD ve SSD'den farklı olarak ZNCC için en büyük değer en iyi eşleşmedir.

## Avantaj ve Dezavantajlar

| Yöntem | En iyi eşleşme | Avantaj | Dezavantaj |
|---|---|---|---|
| SAD | En küçük değer | Basit, hızlı ve hesaplama maliyeti düşüktür | Parlaklık değişimlerinden etkilenir |
| SSD | En küçük değer | Büyük piksel farklarını daha fazla cezalandırır | Aykırı farklara ve aydınlatma değişimine duyarlıdır |
| ZNCC | En büyük / 1'e yakın değer | Parlaklık ve kontrast değişimlerine daha dayanıklıdır | Ortalama, normalizasyon ve karekök hesabı nedeniyle daha yavaştır |

## Yorum

SAD mutlak piksel farklarını kullandığı için en basit ve hızlı yöntemdir. SSD farkların karesini aldığı için büyük eşleşme hatalarını daha fazla cezalandırır. ZNCC ise blokların ortalamasını çıkarıp normalize edilmiş korelasyon hesapladığı için aydınlatma değişimlerine karşı daha dayanıklıdır. Ancak ortalama, çarpım ve karekök hesapları nedeniyle SAD ve SSD'ye göre daha yüksek hesaplama maliyetine sahiptir.

Üç yöntem aynı blok eşleştirme algoritması üzerinde test edilmiş ve yalnızca benzerlik ölçütü değiştirilmiştir. SAD, SSD ve ZNCC fonksiyonları aynı parametre yapısına sahip olacak şekilde yazılmış ve function pointer ile ortak blok eşleştirme fonksiyonuna gönderilmiştir.
