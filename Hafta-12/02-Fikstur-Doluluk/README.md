# Hafta 12 - Görev 2: Fikstür Doluluk Kontrolü

## Amaç

Bu çalışmada `fikstur_A.png` ve `fikstur_B.png` görüntülerindeki
parçalar `cv2.matchTemplate()` kullanılarak aranmıştır.

`TM_CCOEFF_NORMED` yöntemi uygulanmış, 0.6 ve 0.8
eşiklerinde elde edilen adaylar `cv2.dnn.NMSBoxes()`
ile filtrelenmiştir.

Ardından her cep için dört sınıftan biri tahmin edilmiştir:
doğru, boş, ters/eğik veya kusurlu.

## Yöntem

1. Görüntüler gri seviyeye dönüştürüldü.
2. Normal şablonla eşleşme haritası hesaplandı.
3. Eşik üzerindeki yerel maksimumlar aday olarak seçildi.
4. NMSBoxes ile örtüşen kutular elendi.
5. Cep parlaklığı ve döndürülmüş şablon skorları incelendi.
6. Her cep için dört sınıftan biri tahmin edildi.
7. Tahminler öğretmenin JSON cevaplarıyla karşılaştırıldı.

Cep merkezlerinin koordinatları JSON dosyalarından alınmıştır.
JSON içindeki durum etiketleri tahmin aşamasında kullanılmamış,
yalnızca sonuç değerlendirmesinde kullanılmıştır.

## Eşik Karşılaştırması

| Fikstür | Eşik | NMS Kutusu | Doğru Parça Tespiti | Kaçırılan Doğru Parça | Diğer Durumlara Eşleşme |
|---|---|---|---|---|---|
| A | 0.6 | 20 | 20 | 0 | 0 |
| A | 0.8 | 20 | 20 | 0 | 0 |
| B | 0.6 | 19 | 17 | 0 | 2 |
| B | 0.8 | 18 | 17 | 0 | 1 |

## Fikstür B: 0.6 ve 0.8 Eşiklerinin Yorumlanması

0.6 eşiğinde 19 NMS kutusu,
0.8 eşiğinde 18 NMS kutusu elde edilmiştir.

0.6 eşiğinde 17 doğru parça,
0.8 eşiğinde 17 doğru parça
tespit edilmiştir.

0.6 eşiğinde 2,
0.8 eşiğinde 1 adet
doğru sınıfı dışındaki cebe de eşleşme atanmıştır.

0.6 eşiği daha düşük benzerlik skorlarını kabul ettiği
için daha fazla aday üretebilir. Bu duyarlılığı artırırken
yanlış eşleşmeleri de artırabilir.

0.8 eşiği daha seçicidir. Zayıf eşleşmeleri elediği için
yanlış tespitleri azaltabilir fakat bazı gerçek parçalar
da kaçırılabilir.

Bu nedenle uygun eşik seçimi yalnızca toplam kutu sayısına
göre değil, doğru tespit ve kaçırma sayılarıyla birlikte
değerlendirilmelidir.

## Dört Sınıflı Tahminlerin Değerlendirilmesi

- Fikstür A: 24/24 cep doğru sınıflandırıldı.
- Fikstür B: 23/24 cep doğru sınıflandırıldı.

## Sınırlamalar

Tek bir normal parça şablonuyla boş, ters/eğik ve kusurlu
parçaları kesin olarak ayırmak mümkün değildir.

Bu uygulamadaki dört sınıflı sınıflandırma, merkez
parlaklığı, dönmüş şablon karşılaştırmaları ve normal
şablon eşleşme gücü üzerinden oluşturulan bir sezgisel
yöntemdir.

Özellikle kusurlu parçalar ile zayıf eşleşen doğru
parçalar karıştırılabilir. Başarı, referans JSON
dosyalarıyla ayrıca ölçülmüştür.

## Görseller

### Fikstür A - 0.6 NMS

![A NMS](sonuc/fikstur_A_NMS_0.6.png)

### Fikstür B - 0.6 NMS

![B 0.6](sonuc/fikstur_B_NMS_0.6.png)

### Fikstür B - 0.8 NMS

![B 0.8](sonuc/fikstur_B_NMS_0.8.png)

### Dört Sınıflı Tahminler

![A sınıflandırma](sonuc/fikstur_A_siniflandirma.png)

![B sınıflandırma](sonuc/fikstur_B_siniflandirma.png)

## Kaynaklar

- [OpenCV Template Matching](https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html)
- [OpenCV NMSBoxes](https://docs.opencv.org/4.x/d6/d0f/group__dnn.html)
