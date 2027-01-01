# Hafta 08 — 8K BMP Piksel İşleme

## Amaç
7680 × 4320 çözünürlüklü, üç kanallı BMP görüntünün piksel kanal değerlerini ikiye bölmek ve işlem süresini ölçmek.

## Uygulama
Kaynak dosya: `hafta8_gorev2.cpp`.

Program `input/girdi.png` görüntüsünü 8K çözünürlüğe getirip BMP olarak kaydeder ve BMP dosyasını yeniden okuyarak her pikselin B, G, R değerlerini 2'ye böler. Süre ölçümü yalnızca piksel işleme döngülerini kapsar; okuma, yeniden boyutlandırma ve kaydetme işlemleri ölçüme dahil edilmez.

```bash
g++ -std=c++17 -O2 Hafta-08/02-Piksel-Yari/hafta8_gorev2.cpp -o /tmp/piksel_yari $(pkg-config --cflags --libs opencv4)
/tmp/piksel_yari
```

## Çıktılar
`input/girdi_8k.bmp`, `yarim_piksel_degerleri_8k.bmp`, `8k_sonuc_onizleme.png`, `sure_8k.txt`.

`sure.txt` ve `yarim_piksel_degerleri.bmp` dosyaları 3840 × 2160 çözünürlüklü karşılaştırma çalışmasına aittir. 8K işlemin sonuçları ayrı dosya adlarıyla saklanır.

## Değerlendirme
Yeniden boyutlandırma 8K çözünürlük sağlar ancak düşük çözünürlüklü bir kaynağa özgün görüntü ayrıntısı eklemez. 8K çözünürlüğünde çekilmiş bir kaynak da aynı algoritmayla işlenebilir.
