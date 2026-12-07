# Hafta 12 - Görev 1
## OpenCV ile Şablon Eşleştirme (Template Matching)

### Görevin Amacı

OpenCV matchTemplate() fonksiyonunu kullanarak, aynı nesnenin
birden fazla benzerinin bulunduğu bir görüntü üzerinde
şablon eşleştirme işlemi gerçekleştirmek.

### Kullanılan Yöntem

1. Altı benzer madeni para çizimi içeren test görüntüsü oluşturuldu.
2. Görüntü içerisinden bir madeni para şablon olarak seçildi.
3. Ana görüntü ve şablon gri tona dönüştürüldü.
4. OpenCV matchTemplate() fonksiyonu uygulandı.
5. TM_CCOEFF_NORMED yöntemi kullanıldı.
6. Benzerlik eşiği 0.88 olarak belirlendi.
7. Eşik üzerindeki uygun eşleşmeler tespit edildi.
8. Aynı nesnenin tekrar sayılmasını önlemek için yakın
   eşleşme bölgeleri bastırıldı.
9. Bulunan nesneler dikdörtgenlerle işaretlendi.

### Kullanılan Teknolojiler

- C++
- OpenCV
- Google Colab
- Matplotlib (sonuçları görselleştirmek için)

### Sonuç

Kontrollü test görüntüsünde bulunan altı benzer para,
seçilen şablon yardımıyla tespit edilmiştir.

Benzerlik skorları ve nesne konumları ayrıca
eslesmeler.txt dosyasına kaydedilmiştir.

### Avantajları

- Kullanımı kolaydır.
- Belirli bir nesneyi görüntüde aramak için uygundur.
- Aynı boyut ve benzer görünümdeki nesnelerde etkili olabilir.

### Dezavantajları

- Nesnenin ölçeği değiştiğinde başarı azalabilir.
- Döndürülmüş nesnelerde eşleşme zorlaşabilir.
- Aydınlatma, örtülme ve görünüm farkları sonuçları etkileyebilir.
- Benzer görünümlü farklı nesneler yanlış eşleşmelere neden olabilir.

### Kaynak

OpenCV Template Matching:
https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html
