# Hafta 12 - Gorev 1: Template Matching

## Gorevin Amaci

Hocanin verdigi `fikstur_A.png` goruntusunda
`sablon_parca.png` sablonunu OpenCV `matchTemplate`
fonksiyonunun alti farkli yontemiyle aramak.

Her yontemde `minMaxLoc` kullanilarak en iyi eslesme
bulunmus ve alti skor haritasi gorsellestirilmistir.

## Veri Seti

- Ana goruntu: `fikstur_A.png`
- Sablon: `sablon_parca.png`
- Referans: `fikstur_A_dogru_cevap.json`

Ana goruntude 24 cep bulunmaktadir.

- 20 cepte dogru yonlu parca
- 1 cepte 90 derece dondurulmus parca
- 3 bos cep

Sablon boyutu 68x68 pikseldir.

## Kullanilan Yontemler

1. TM_SQDIFF
2. TM_SQDIFF_NORMED
3. TM_CCORR
4. TM_CCORR_NORMED
5. TM_CCOEFF
6. TM_CCOEFF_NORMED

SQDIFF yontemlerinde minimum skor,
diger yontemlerde maksimum skor secilmistir.

## Sonuc Tablosu

| Yontem | Bulunan Merkez | Cep (Satir, Sutun) | Sonuc |
|---|---|---|---|
| TM_SQDIFF | (100, 320) | (2, 0) | Dogru |
| TM_SQDIFF_NORMED | (100, 320) | (2, 0) | Dogru |
| TM_CCORR | (430, 210) | (1, 3) | Dogru |
| TM_CCORR_NORMED | (100, 320) | (2, 0) | Dogru |
| TM_CCOEFF | (210, 210) | (1, 1) | Dogru |
| TM_CCOEFF_NORMED | (100, 320) | (2, 0) | Dogru |

## Degerlendirme

Toplam 6/6 yontem dogru yonlu bir parcayi bulmustur.

TM_SQDIFF, TM_SQDIFF_NORMED, TM_CCORR_NORMED
ve TM_CCOEFF_NORMED ayni konumu (100, 320) secmistir.

TM_CCORR (430, 210) merkezindeki parcayi,
TM_CCOEFF ise (210, 210) merkezindeki parcayi
bulmustur.

Bu konumlarin tamami referans JSON dosyasina gore
dogru yonlu dolu ceplerdir.

Bu nedenle bu deneyde yanlis eslesme yapan
bir yontem bulunmamistir.

### Yontemlerin Farkli Konumlar Secmesinin Nedeni

Goruntude birbirine cok benzeyen birden fazla parca
bulunmaktadir. Yontemler farkli matematiksel
benzerlik olcutleri kullandigi icin en iyi skoru
farkli ceplerde bulabilmektedir.

- SQDIFF: Piksel farklarinin karelerini kullanir.
  Kucuk skor iyidir; parlaklik farklarindan etkilenebilir.

- SQDIFF_NORMED: Kareli farki normalize eder.
  Kucuk skor iyidir.

- CCORR: Piksel carpimlarinin toplamini kullanir.
  Yuksek parlaklikli bolgelerden etkilenebilir.

- CCORR_NORMED: Korelasyonu normalize eder.
  Carpimsal parlaklik farklarinin etkisini azaltabilir.

- CCOEFF: Ortalama parlakligi cikararak
  korelasyon hesaplar.

- CCOEFF_NORMED: Ortalama cikarilmis korelasyonu
  normalize eder. Parlaklik ve kontrast
  farklarina karsi daha dayanikli olabilir.

Bu goruntude alti yontem de basarilidir.
Ancak diger goruntulerde ayni basari garanti edilemez.

## Skor Haritalari

![Alti skor haritasi](sonuc/alti_skor_haritasi.png)

## Bulunan Eslesmeler

![Alti yontem](sonuc/alti_yontem_karsilastirma.png)

## Dosyalar

- `template_matching.py`: Uygulama kodu
- `input/`: Hocanin veri setinden kullanilan dosyalar
- `sonuc/sonuclar.csv`: Eslesme koordinatlari ve skorlari
- `sonuc/dogrulama.csv`: Referans JSON ile dogrulama
- `sonuc/`: Skor haritalari ve isaretlenmis goruntuler

## Kullanilan Teknolojiler

Python, OpenCV, NumPy, Pandas ve Matplotlib.

## Kaynak

OpenCV Template Matching Tutorial:
https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html
