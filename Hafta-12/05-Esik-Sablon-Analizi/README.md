# Hafta 12 - Gorev 5: Esik ve Sablon Analizi

## Amac

Konveyor zor videosunda template matching esigini
0.50 ile 0.90 arasinda degistirerek sayim
sonuclarini karsilastirmak.

Hedef parcalarinin hangi esiklerde kacirildigini,
kare pul ve somunlarin hangi esiklerde
yanlis sayildigini incelemek.

Ayrica fikstur sablonunu konveyor videosunda
deneyerek iki sablonu karsilastirmak.

## Veri Seti

- konveyor_zor.mp4
- sablon_konveyor.png
- sablon_parca.png
- konveyor_zor_dogru_cevap.json

Referans veriye gore:
- Hedef parca: 14
- Kare pul: 4
- Somun (altigen): 3

## Kullanilan Yontem

1. Video kare kare okunmustur.
2. TM_CCOEFF_NORMED ile eslesmeler bulunmustur.
3. Tekrarlanan eslesmeler NMS ile elenmistir.
4. Onceki gorevin takip algoritmasi kullanilmistir.
5. Dokuz esik icin bagimsiz sayaclar tutulmustur.
6. Gecis zamanlari referans JSON ile karsilastirilmistir.
7. Fikstur ve konveyor sablonlari video karelerinde denenmistir.

Referans JSON, tespit ve sayim islemlerinde
kullanilmamistir; yalnizca degerlendirmede kullanilmistir.

## Esik Sonuclari

| Esik | Toplam Sayim | Dogru Hedef | Kacirilan Hedef | Yanlis Kare Pul | Yanlis Somun | Eslesmeyen Fazla |
|---|---:|---:|---:|---:|---:|---:|
| 0.50 | 21 | 14 | 0 | 4 | 3 | 0 |
| 0.55 | 21 | 14 | 0 | 4 | 3 | 0 |
| 0.60 | 18 | 14 | 0 | 4 | 0 | 0 |
| 0.65 | 18 | 14 | 0 | 4 | 0 | 0 |
| 0.70 | 18 | 14 | 0 | 4 | 0 | 0 |
| 0.75 | 14 | 14 | 0 | 0 | 0 | 0 |
| 0.80 | 14 | 14 | 0 | 0 | 0 | 0 |
| 0.85 | 14 | 14 | 0 | 0 | 0 | 0 |
| 0.90 | 10 | 10 | 4 | 0 | 0 | 0 |

## Kritik Esikler

- Hedeflerin kacirildigi ilk test esigi
  (0.50'den yukariya): 0.90

- Kare pullarin yanlis sayildigi en yuksek test esigi
  (0.90'dan asagiya): 0.70

- Somunlarin yanlis sayildigi en yuksek test esigi
  (0.90'dan asagiya): 0.55

Bu sonuclar test edilen ayrik esik degerlerine aittir.
Kesin matematiksel sinirlar olarak yorumlanmamalidir.

## Esiklerin Etkisi

Dusuk esikler daha fazla eslesmenin kabul
edilmesini saglar. Bu durum gercek hedeflerin
yakalanmasini kolaylastirabilir ancak kare pul
ve somun gibi baska nesnelerin de yanlislikla
sayilmasina yol acabilir.

Yuksek esikler daha secicidir. Yanlis eslesmeler
azalabilir ancak benzerlik skoru dusuk olan
gercek hedefler de kacirilmaya baslayabilir.

## Fikstur Sablonunun Video Uzerinde Testi

Konveyor sablonunun ornek karelerdeki ortalama
maksimum skoru: 0.9196

Fikstur sablonunun ornek karelerdeki ortalama
maksimum skoru: 0.6927

Bu sayilar ornek karelerdeki en yuksek skorlardir.
Tek baslarina dogru eslesme orani degildir.

### Sablon Neden Ayni Sahneden Alinmali?

Template matching piksel duzenine dayali bir
benzerlik hesabidir.

Farkli ortamlardan alinan sablonlar su
nedenlerle ayni nesneyle bile uyusmayabilir:

- Farkli nesne boyutu ve olcek
- Kamera perspektifi
- Aydinlatma farki
- Bulaniklik ve goruntu kalitesi
- Donme acisi
- Nesnenin arka planinin farkli olmasi

Bu nedenle konveyor videosundaki parcalari
aramak icin ayni videodan veya benzer cekim
kosullarindan alinan sablon daha uygundur.

## Gorseller

### Esik Grafigi

![Esik analizi](sonuc/esik_analizi_grafigi.png)

### Sablon Karsilastirmasi

![Sablonlar](sonuc/sablon_karsilastirmasi.png)

### Sablon Skor Grafigi

![Sablon skorlari](sonuc/sablon_skor_grafigi.png)

## Sinirlamalar

Sonuclar, onceki gorevde yazilan takip
algoritmasinin tespitlerine dayanmaktadir.

Esik disinda takip parametreleri degistirilmemistir.

Zaman eslestirmesinde 8 kare tolerans
kullanilmistir. Bu nedenle rapor hem sayim
hem de referans gecis zamanlari dikkate
alinarak yorumlanmalidir.

## Kullanilan Teknolojiler

Python, OpenCV, NumPy, Pandas ve Matplotlib.

## Kaynak

OpenCV Template Matching:
https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html
