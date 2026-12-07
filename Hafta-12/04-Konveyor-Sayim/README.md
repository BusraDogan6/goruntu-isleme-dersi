# Hafta 12 – Görev 4: Videoda Parça Sayımı

## Görevin Amacı

OpenCV kullanarak `konveyor_kolay.mp4` ve
`konveyor_zor.mp4` videolarında parçaları tespit etmek
ve x = 480 çizgisini soldan sağa geçen nesneleri
yalnızca bir kez saymak.

## Kullanılan Yöntem

1. Videolar OpenCV ile kare kare okunmuştur.
2. `sablon_konveyor.png` ile şablon eşleştirme yapılmıştır.
3. `TM_CCOEFF_NORMED` ile eşleşme skorları hesaplanmıştır.
4. Örtüşen adaylar NMS ile azaltılmıştır.
5. Tespit edilen nesneler kareler arasında takip edilmiştir.
6. Her nesneye bir takip ID'si atanmıştır.
7. x = 480 çizgisini soldan sağa geçen nesneler sayılmıştır.
8. Sayım sonuçları video üzerine yazılarak kaydedilmiştir.

## Zor Video İçin İyileştirme

İlk sürümde 14 hedef parça ve 4 farklı parça,
toplam 18 nesne sayılmıştır.

Geçiş doğrulamasında üç altıgen parçanın
kaçırıldığı görülmüştür.

İkinci sürümde şekil tabanlı tespit eklenerek
hedef ve diğer nesneler için ayrı sayaçlar oluşturulmuştur.

## Doğru Cevap Karşılaştırması

| Video | Hedef Gerçek | Hedef Tahmin | Diğer Gerçek | Diğer Tahmin | Toplam Gerçek | Toplam Tahmin | Toplam Hata |
|---|---:|---:|---:|---:|---:|---:|---:|
| kolay | 19 | 19 | 0 | 0 | 19 | 19 | +0 |
| zor | 14 | 14 | 7 | 7 | 21 | 21 | +0 |

## Sonuç ve Değerlendirme

Kolay videonun ilk sürümünde 19 hedef parça doğru
sayılmış ve geçiş zamanları referansla eşleşmiştir.

Zor videonun ilk sürümünde hedef parçaların tamamı
bulunmuş ancak üç altıgen parça kaçırılmıştır.

İkinci sürümün sonuçları yukarıdaki tabloda verilmiştir.
Toplam sayıların eşleşmesi tek başına bütün nesnelerin
doğru sınıflandırıldığı anlamına gelmez.

Şablon eşleştirme benzer görünüşlü nesnelerde
başarılı olabilirken farklı şekilleri kaçırabilir.

Şekil tabanlı tespit bu eksikliği azaltmayı amaçlar;
ancak eşik değerleri, gürültü ve nesnelerin
örtüşmesi sonuçları etkileyebilir.

## Çıktı Videoları

- [Kolay video – sayımlı](sonuc/konveyor_kolay_sayimli.mp4)
- [Zor video – ilk sürüm](sonuc/konveyor_zor_sayimli.mp4)
- [Zor video – geliştirilmiş sürüm](sonuc/konveyor_zor_sayimli_v2.mp4)

## Kullanılan Teknolojiler

- Python
- OpenCV
- NumPy
- Pandas
- Google Colab

## Kaynaklar

OpenCV Template Matching:
https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html

OpenCV VideoCapture:
https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html
