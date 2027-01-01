# Hafta 08 — 8K BMP piksel değerlerini yarıya indirme

Hocanın istediği çözünürlük **8K UHD (7680×4320)**, renkli **3 kanal**, BMP biçimidir. Kaynak kod: `hafta8_gorev2.cpp`.

Kod `input/girdi.png` dosyasını 7680×4320 çözünürlüğe getirip `input/girdi_8k.bmp` olarak kaydeder, sonra **diskteki 8K BMP'yi tekrar okuyarak** her pikselin B/G/R değerlerini tamsayı bölmesiyle ikiye indirir. Yalnızca pikselleri işleyen çift döngünün süresini `std::chrono::steady_clock` ile ölçer. Açma, yeniden boyutlandırma ve BMP kaydetme süreye katılmaz.

## Çalıştırma (Linux / Colab)

```bash
g++ -std=c++17 -O2 Hafta-08/02-Piksel-Yari/hafta8_gorev2.cpp -o /tmp/piksel_yari $(pkg-config --cflags --libs opencv4)
/tmp/piksel_yari
```

Çıktılar: `yarim_piksel_degerleri_8k.bmp`, `8k_sonuc_onizleme.png`, `sure_8k.txt`. Dosyalar program çalıştırıldığında oluşturulur. `sure.txt` ve `yarim_piksel_degerleri.bmp` dosyaları 3840×2160 çözünürlüklü karşılaştırma verileridir; 8K ölçümleri `sure_8k.txt` dosyasında tutulur.

**Not:** Var olan görüntü yükseltilerek 8K çözünürlüğe getirilmektedir; yerel olarak çekilmiş gerçek 8K görüntü ile aynı kaynak ayrıntısını taşımaz. Hocanın özgün 8K görüntüsü varsa `input/girdi.png` yerine onu kullanın. 8K BMP dosyası yaklaşık 100 MB olacağından Google Colab veya yeterli belleğe sahip bilgisayar önerilir.
