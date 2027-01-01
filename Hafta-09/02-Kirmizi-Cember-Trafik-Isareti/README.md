# Hafta 09 — Kırmızı Çemberli Trafik İşaretlerinin Tespiti

## Amaç
RGB, HSV ve CIE Lab renk uzayları ile kırmızı bölgeleri belirlemek ve Hough Circle algoritmasıyla kırmızı çember içeren trafik işaretlerini tespit etmek.

## Yöntem
1. RGB, HSV ve Lab dönüşümleri uygulanır.
2. Her renk uzayında kırmızı maske oluşturulur.
3. En az iki maskede kırmızı olarak belirlenen pikseller birleştirilir.
4. Morfolojik açma ve kapama işlemleriyle gürültü azaltılır.
5. `cv2.HoughCircles` ile dairesel adaylar elde edilir.
6. Adayların çember halkasındaki kırmızı piksel oranıyla tespit kararı verilir.

## Uygulama
Kaynak dosya: `trafik_isareti_tespit.py`.

Almanya, İngiltere ve ABD trafik işaretleri veri kümesi:
https://www.kaggle.com/datasets/tabishalam0/traffic-signs-dataset-germany-uk-usa

Görüntüler `input/` klasörüne veya alt klasörlerine yerleştirilir.

```bash
pip install opencv-python numpy
python Hafta-09/02-Kirmizi-Cember-Trafik-Isareti/trafik_isareti_tespit.py --input Hafta-09/02-Kirmizi-Cember-Trafik-Isareti/input
```

## Çıktılar
Her görüntü için kırmızı maske, çember tespit görseli ve `sonuc/tespit_raporu.csv` dosyası oluşturulur. `renk_uzaylari_hough_karsilastirma.png` renk uzayları ve Hough yönteminin görsel analizini sunar.

## Değerlendirme
Kısmen örtülü işaretler ve düşük çözünürlük tespitleri zorlaştırabilir. Etiketli örnekler üzerinde precision ve recall değerleri ile başarı değerlendirilebilir.
