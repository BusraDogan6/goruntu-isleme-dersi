
# Hafta 10 - Görev 4
## Manuel SGBM ve Smoothness Parametresi

Bu çalışmada SGBM (Semi-Global Block Matching) algoritmasının temel mantığı manuel olarak gerçekleştirilmiştir.

OpenCV'nin hazır `StereoSGBM` fonksiyonu kullanılmamıştır.

Algoritmada:

1. Sol ve sağ stereo görüntüler okunmuştur.
2. SAD kullanılarak her piksel ve disparity değeri için eşleşme maliyeti hesaplanmıştır.
3. Bu maliyetler 4 farklı yönde toplanmıştır:
   - Soldan sağa
   - Sağdan sola
   - Yukarıdan aşağıya
   - Aşağıdan yukarıya
4. Komşu disparity değerlerindeki değişimlere P1 ve P2 cezaları uygulanmıştır.
5. Her piksel için toplam maliyeti en küçük olan disparity seçilmiştir.
6. Sonuç renkli disparity haritası olarak gösterilmiştir.

## Smoothness Parametresi

Smoothness, komşu piksellerin disparity değerlerinin gereksiz şekilde ani değişmesini azaltmak amacıyla kullanılır.

SGBM algoritmasında iki temel smoothness cezası vardır:

### P1

Komşu disparity değerleri arasında küçük bir değişim olduğunda uygulanan cezadır.

Örneğin:

d = 10 -> d = 11

gibi bir değişim P1 ile cezalandırılır.

### P2

Komşu disparity değerleri arasında büyük bir değişim olduğunda uygulanan daha yüksek cezadır.

Örneğin:

d = 10 -> d = 25

gibi büyük bir değişim P2 ile cezalandırılır.

Genellikle:

P2 > P1

olmalıdır.

## Smoothness Etkisi

### Düşük Smoothness

P1 ve P2 düşük olduğunda disparity değerleri daha serbest değişebilir.

Avantaj:
- İnce detaylar korunabilir.

Dezavantaj:
- Disparity haritasında daha fazla gürültü ve yanlış eşleşme görülebilir.

### Orta Smoothness

Gürültü azaltma ile detay koruma arasında daha dengeli bir sonuç oluşturur.

### Yüksek Smoothness

P1 ve P2 yüksek olduğunda komşu disparity değerlerinin benzer olması daha güçlü şekilde teşvik edilir.

Avantaj:
- Daha düzgün ve daha az gürültülü disparity haritası oluşur.

Dezavantaj:
- Gerçek nesne sınırları ve küçük detaylar fazla yumuşatılabilir.

## Sonuç

Smoothness parametresi disparity haritasındaki ani ve gereksiz değişimleri azaltır.

P1 küçük disparity değişimlerini, P2 ise büyük disparity değişimlerini cezalandırır.

Smoothness arttıkça disparity haritası daha düzgün hale gelir. Ancak çok yüksek değerler gerçek derinlik sınırlarının ve ince detayların kaybolmasına neden olabilir.

Bu nedenle smoothness değeri, gürültü azaltma ile detay koruma arasında bir denge sağlamalıdır.
