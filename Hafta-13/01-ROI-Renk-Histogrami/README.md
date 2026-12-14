# Hafta 13 - Gorev 1: ROI Renk Histogrami

## Amac

Bir resmin belirli bir bolgesindeki renk histogramini
hesaplayarak sayisal bir oznitelik vektorune donusturmek.

## Kullanilan Gorsel

Kirmizi elma, yesil elma, muz ve portakal
iceren meyve gorseli kullanilmistir.

Kirmizi elmanin belirli bir bolgesi ROI olarak secilmistir.

## Uygulanan Yontem

1. Resim OpenCV ile okunmustur.
2. Kirmizi elma uzerinde ROI belirlenmistir.
3. ROI'nin RGB histogramlari hesaplanmistir.
4. Her renk kanali icin 16 histogram araligi kullanilmistir.
5. Histogramlar normalize edilmistir.
6. Uc histogram birlestirilerek 48 boyutlu
   oznitelik vektoru elde edilmistir.

## Sonuc

- Kirmizi histogram: 16 oznitelik
- Yesil histogram: 16 oznitelik
- Mavi histogram: 16 oznitelik
- Toplam: 48 oznitelik

Her kanalin normalize histogram toplami 1'dir.

## ROI Secimi

![ROI](sonuc/roi_secimi.png)

## RGB Histogramlari

![Histogramlar](sonuc/rgb_histogramlari.png)

## Oznitelik Vektoru

![Vektor](sonuc/oznitelik_vektoru.png)

## Kullanilan Teknolojiler

Python, OpenCV, NumPy, Pandas, Matplotlib.
