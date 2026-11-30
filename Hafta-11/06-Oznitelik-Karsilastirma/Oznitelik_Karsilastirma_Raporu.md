# FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram Özniteliklerinin Karşılaştırılması

**Ders:** Görüntü İşleme — 11. Hafta, Görev 6  
**Rapor türü:** Literatür araştırması ve karşılaştırmalı değerlendirme  
**Tarih:** 30 Kasım 2026

## Özet

Görüntülerden bilgi çıkarmak için farklı türlerde öznitelikler kullanılır. Bu raporda FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram yöntemleri çalışma mantığı, avantajları, dezavantajları ve kullanım alanları açısından incelenmiştir. Yöntemlerin aynı görevi yapmadığı özellikle vurgulanmıştır: FAST bir *anahtar nokta dedektörü*, BRIEF bir *anahtar nokta tanımlayıcısı*, ORB ve SIFT ise hem nokta tespiti hem tanımlama sağlayan yaklaşımlardır. HOG şekil/kenar, LBP doku ve Color Histogram renk dağılımı bilgisini temsil eder. Karşılaştırmalar literatüre dayalı nitel değerlendirmelerdir; bu rapor kapsamında süre veya doğruluk deneyi yapılmamıştır. [1]–[10]

## 1. Amaç ve temel kavramlar

**Amaç:** Yedi öznitelik yaklaşımının ne tür bilgi çıkardığını, hangi koşullarda faydalı olduğunu ve hangi durumlarda sınırlı kaldığını karşılaştırmak.

- **Anahtar nokta dedektörü:** Görüntüde tekrar bulunabilecek köşe veya dikkat çekici bölgelerin konumunu belirler. Tek başına öznitelik vektörü üretmeyebilir.
- **Tanımlayıcı (descriptor):** Bir noktanın çevresini veya bir görüntü bölgesini sayısal/binary bir vektörle ifade eder.
- **Yerel öznitelik:** Belirli noktalar ya da küçük bölgeler için hesaplanır; **global öznitelik** tüm görüntünün genel dağılımını özetleyebilir.
- **Değişmezlik (invariance):** Ölçek, dönme veya aydınlatma gibi değişimlerden daha az etkilenme hedefidir. Değişmezlik her yöntemde aynı düzeyde değildir ve her koşulda garanti edilmez.

## 2. Yöntemlerin ayrı ayrı değerlendirilmesi

### 2.1. FAST — Features from Accelerated Segment Test

**Çalışma prensibi:** FAST, aday pikselin çevresindeki dairesel piksel düzeninde merkezden belirli bir eşik kadar açık veya koyu olan ardışık pikselleri araştırarak köşe benzeri anahtar noktaları belirler. Hızlı karar vermek üzere tasarlanmıştır. [1], [8]

**Avantajları**

1. Hesaplama maliyeti düşüktür; gerçek zamanlı anahtar nokta tespitinde kullanılabilir.
2. Mantığı görece basittir ve görüntü üzerinde çok sayıda aday nokta bulabilir.
3. ORB gibi daha kapsamlı yöntemlerin nokta tespit aşamasına temel oluşturur.

**Dezavantajları**

1. **Tek başına descriptor üretmez;** eşleştirme için BRIEF gibi bir tanımlayıcıya ihtiyaç duyar.
2. Eşik değerine, görüntü gürültüsüne ve kontrast değişimlerine duyarlı olabilir.
3. Temel FAST, noktanın ölçeğini ve baskın yönünü doğrudan hesaplamaz; büyük ölçek farklarında ek düzenek gerekir.

**Kullanım alanı:** Gerçek zamanlı köşe tespiti, görüntü izleme ve ORB tabanlı sistemler.

### 2.2. BRIEF — Binary Robust Independent Elementary Features

**Çalışma prensibi:** BRIEF, önceden tespit edilmiş bir noktanın yakın çevresindeki seçilmiş piksel çiftlerinin parlaklıklarını karşılaştırır. Karşılaştırmalardan elde edilen 0/1 değerleri kısa bir ikili tanımlayıcıya dönüştürülür. BRIEF nokta tespit etmez; yalnızca descriptor hesaplar. [2], [9]

**Avantajları**

1. Binary tanımlayıcılar az bellek kullanır.
2. Hesaplama ve Hamming uzaklığıyla eşleştirme genellikle hızlıdır.
3. FAST gibi farklı dedektörlerle birlikte kullanılabilir.

**Dezavantajları**

1. **Tek başına anahtar nokta tespit edemez.**
2. Standart BRIEF, görüntü düzlemindeki büyük dönmelere karşı güçlü değildir.
3. Büyük ölçek değişimleri ve yerel görüntü bozulmaları eşleştirmeyi zorlaştırabilir.

**Kullanım alanı:** Hızlı yerel nokta eşleştirme, düşük kaynaklı sistemler.

### 2.3. ORB — Oriented FAST and Rotated BRIEF

**Çalışma prensibi:** ORB, FAST temelli nokta tespitine yön tayini ekler ve BRIEF benzeri binary tanımlayıcıyı tespit edilen yöne göre döndürülmüş karşılaştırma deseniyle üretir. Görüntü piramidi sayesinde birden fazla ölçekte nokta arar. [3]

**Avantajları**

1. Anahtar nokta tespiti ile descriptor üretimini birlikte sağlar.
2. Binary tanımlayıcıları sayesinde depolama ve Hamming tabanlı eşleştirme verimlidir.
3. Yön tayini ve çok ölçekli yaklaşım, temel FAST+BRIEF bileşimine göre dönme ve ölçek farklılıklarına daha iyi uyum sağlar.
4. Gerçek zamanlı uygulamalar için uygundur.

**Dezavantajları**

1. Büyük bakış açısı, şiddetli perspektif veya aydınlatma değişimlerinde eşleşmeler bozulabilir.
2. Zayıf dokulu alanlarda yeterli sayıda kararlı nokta bulamayabilir.
3. Zor görüntü eşleştirme senaryolarında SIFT kadar ayırt edici olmayabilir; performans veri ve ayarlara bağlıdır.

**Kullanım alanı:** Görüntü eşleştirme, mobil uygulamalar, görsel konumlama ve izleme.

### 2.4. HOG — Histogram of Oriented Gradients

**Çalışma prensibi:** HOG, görüntüyü hücrelere böler; her hücrede gradyan yönlerini ve büyüklüklerini histogramda toplar. Komşu hücrelerden oluşan bloklarda normalizasyon yaparak özellikle kenar ve şekil dağılımını betimler. [4]

**Avantajları**

1. Yerel kenar ve şekil bilgisini etkili biçimde temsil eder.
2. Blok normalizasyonu, bazı aydınlatma ve yerel kontrast değişimlerinin etkisini azaltır.
3. İnsan ve nesne silueti gibi belirgin yapıların klasik sınıflandırma yöntemleriyle analizinde yararlıdır.

**Dezavantajları**

1. Standart HOG kendiliğinden ölçek veya dönme değişmez değildir; sabit hizalama/pencere boyutu önemli olabilir.
2. Öznitelik vektörü çok sayıda hücre ve blok kullanıldığında büyüyebilir.
3. Renk bilgisini doğrudan temsil etmez; arka plan karmaşası ve örtülmeden etkilenebilir.

**Kullanım alanı:** Klasik yaya tespiti, şekil sınıflandırma, nesne görünümü betimleme.

### 2.5. SIFT — Scale-Invariant Feature Transform

**Çalışma prensibi:** SIFT, ölçek uzayındaki DoG (Difference of Gaussians) ekstremumlarından aday anahtar noktalar çıkarır; konum/ölçek belirleme ve baskın yön tayininin ardından gradyan histogramlarına dayalı yerel descriptor üretir. Geleneksel SIFT tanımlayıcısı 128 boyutludur. [5]

**Avantajları**

1. Ölçek ve görüntü düzlemindeki dönme değişimlerine karşı güçlüdür.
2. Ayırt edici yerel tanımlayıcılar, farklı görüntülerde aynı yapının eşleştirilmesini kolaylaştırabilir.
3. Belirli ölçüde aydınlatma ve görüş açısı değişimlerine dayanıklıdır.

**Dezavantajları**

1. FAST veya ORB gibi hafif yaklaşımlara kıyasla genellikle daha fazla hesaplama gerektirir.
2. 128 kayan noktalı değer, binary tanımlayıcılardan daha fazla bellek ve eşleştirme maliyeti doğurabilir.
3. Tekdüze veya dokusuz yüzeylerde yeterli sayıda güvenilir nokta üretmeyebilir.

**Kullanım alanı:** Görüntü eşleştirme, nesne tanıma, panorama ve geometrik hizalama.

### 2.6. LBP — Local Binary Patterns

**Çalışma prensibi:** LBP, bir pikselin komşularını merkez piksel ile karşılaştırır; eşiklenen sonuçları ikili bir koda dönüştürür. Kodların görüntüde veya bölgelerdeki histogramı doku betimi için kullanılabilir. [6]

**Avantajları**

1. Algoritması basit ve hesaplama maliyeti düşüktür.
2. Yerel dokuları, ince yüzey örüntülerini ve tekrar eden desenleri ifade eder.
3. Sıralamayı koruyan tekdüze gri-seviye dönüşümlerine karşı temel karşılaştırma yapısı genellikle korunur.

**Dezavantajları**

1. Merkeze yakın parlaklıklarda küçük gürültüler bitleri değiştirebilir.
2. **Temel 3×3 LBP kendiliğinden dönme değişmez değildir;** bunun için özel LBP çeşitleri gerekir.
3. Büyük ölçekli şekil ve nesne geometrisini tek başına yeterince açıklamaz.

**Kullanım alanı:** Doku sınıflandırma, yüz dokusu inceleme, yüzey ve malzeme analizi.

### 2.7. Color Histogram — Renk Histogramı

**Çalışma prensibi:** Renk histogramı, RGB veya HSV gibi bir renk uzayında piksellerin belirli renk aralıklarına düşme sıklığını sayar. Tüm görüntü üzerinde hesaplanırsa genel renk dağılımını verir; bölgesel hesaplanırsa sınırlı konumsal bilgi de elde edilebilir. [7], [10]

**Avantajları**

1. Hesaplaması basit ve genellikle hızlıdır.
2. Görüntünün baskın renklerini sayısal olarak özetler.
3. Global histogram, piksellerin yer değiştirmesinden ve geometrik yerleşimden doğrudan etkilenmez; renge dayalı görüntü aramada faydalıdır.

**Dezavantajları**

1. **Global histogram, renklerin görüntünün neresinde olduğunu göstermez;** aynı renklere sahip farklı sahneler benzer histogram üretebilir.
2. Aydınlatma, beyaz dengesi ve kamera koşulları renk dağılımını değiştirebilir.
3. Şekil, doku ve köşe bilgisi vermez; arka plan renkleri sonucu baskılayabilir.

**Kullanım alanı:** Renge dayalı görüntü arama, basit sahne/ürün gruplama ve renk analizi.

## 3. Karşılaştırma tablosu

| Yöntem | Temel işlevi | Başlıca avantaj | Başlıca sınırlama | Örnek kullanım |
|---|---|---|---|---|
| FAST | Anahtar nokta tespiti | Çok hızlı köşe bulma | Descriptor üretmez | Görüntü izleme |
| BRIEF | Yerel binary descriptor | Düşük bellek ve hızlı eşleştirme | Standart sürüm dönmeye hassas | Hızlı eşleştirme |
| ORB | Nokta tespiti + binary descriptor | Hızlı ve yön bilgili | Zor görüş değişimlerinde zorlanabilir | Mobil eşleştirme |
| HOG | Bölgesel gradyan/şekil | Kenar ve siluet bilgisi | Standart sürüm ölçek/dönme değişmez değil | Yaya tespiti |
| SIFT | Nokta tespiti + yerel descriptor | Ölçek ve dönme dayanıklılığı | Görece yüksek maliyet | Panorama |
| LBP | Yerel doku kodu | Basit ve hızlı doku betimi | Gürültüye duyarlı | Doku sınıflandırma |
| Color Histogram | Renk dağılımı | Kolay ve hızlı renk özeti | Konumsal/şekil bilgisi zayıf | Renge göre arama |

**Önemli not:** Bu tabloda belirtilen hız ve dayanıklılık ifadeleri, algoritmaların genel özelliklerine ilişkin nitel değerlendirmelerdir; aynı veri kümesinde yapılmış bir performans kıyaslaması değildir. Dedektör ile descriptor yöntemlerinin süreleri doğrudan aynı iş yükü olarak karşılaştırılamaz.

## 4. Hangi problem için hangi yöntem?

- **Gerçek zamanlı köşe tespiti:** FAST tercih edilebilir. Noktaları eşleştirmek gerekiyorsa yanına descriptor eklenmelidir.
- **Hızlı ikili nokta eşleştirme:** BRIEF uygun bir dedektörle kullanılabilir; dönme farkı bekleniyorsa ORB genellikle daha uygundur.
- **Ölçek farkı içeren fotoğraf eşleştirme:** SIFT güçlü bir seçenektir; daha az maliyet gereken senaryolarda ORB denenebilir.
- **Kenar ve insan silueti:** HOG, sınıflandırıcı ile birlikte anlamlı olabilir.
- **Yüzey veya doku sınıflandırma:** LBP pratik bir başlangıç yöntemidir.
- **Renk ağırlıklı arama veya filtreleme:** Color Histogram, hızlı bir ilk aşama sunar; şekil gerekiyorsa başka özniteliklerle birleştirilmelidir.

Bu seçimler kesin kurallar değildir. Görüntü çözünürlüğü, gürültü, dönme/ölçek değişimi, donanım ve kullanılan sınıflandırıcı sonuca etki eder.

## 5. Sonuç

İncelenen yedi yöntem aynı görüntü bilgisini temsil etmez. FAST ile BRIEF birbirini tamamlayan iki ayrı aşamadır; ORB bunları geliştirilmiş biçimde bir araya getirir. SIFT, farklı ölçek ve açılarda ayırt edici yerel noktaları eşleştirmek için güçlü bir seçenektir; bunun karşılığında genellikle daha fazla hesaplama gerektirir. HOG özellikle kenar/şekil, LBP doku, Color Histogram ise renk dağılımı açısından anlamlıdır. Bu nedenle **tek bir yöntemi tüm görevler için en iyi kabul etmek doğru değildir**. En uygun öznitelik, çözülmek istenen problem ve çalışma koşullarına göre seçilmelidir.

## 6. Kaynakça

[1] Rosten, E. ve Drummond, T. (2006). *Machine Learning for High-Speed Corner Detection*. European Conference on Computer Vision (ECCV). https://doi.org/10.1007/11744023_34

[2] Calonder, M., Lepetit, V., Strecha, C. ve Fua, P. (2010). *BRIEF: Binary Robust Independent Elementary Features*. ECCV, 778–792. https://doi.org/10.1007/978-3-642-15561-1_56

[3] Rublee, E., Rabaud, V., Konolige, K. ve Bradski, G. (2011). *ORB: An Efficient Alternative to SIFT or SURF*. IEEE International Conference on Computer Vision. https://doi.org/10.1109/ICCV.2011.6126544

[4] Dalal, N. ve Triggs, B. (2005). *Histograms of Oriented Gradients for Human Detection*. IEEE CVPR. https://doi.org/10.1109/CVPR.2005.177

[5] Lowe, D. G. (2004). *Distinctive Image Features from Scale-Invariant Keypoints*. International Journal of Computer Vision, 60, 91–110. https://doi.org/10.1023/B:VISI.0000029664.99615.94

[6] Ojala, T., Pietikäinen, M. ve Mäenpää, T. (2002). *Multiresolution Gray-Scale and Rotation Invariant Texture Classification with Local Binary Patterns*. IEEE Transactions on Pattern Analysis and Machine Intelligence, 24(7), 971–987. https://doi.org/10.1109/TPAMI.2002.1017623

[7] Swain, M. J. ve Ballard, D. H. (1991). *Color Indexing*. International Journal of Computer Vision, 7, 11–32. https://doi.org/10.1007/BF00130487

[8] OpenCV Documentation. *FAST Algorithm for Corner Detection*. https://docs.opencv.org/4.10.0/df/d0c/tutorial_py_fast.html

[9] OpenCV Documentation. *BRIEF (Binary Robust Independent Elementary Features)*. https://docs.opencv.org/3.4.3/dc/d7d/tutorial_py_brief.html

[10] OpenCV Documentation. *Histogram Calculation*. https://docs.opencv.org/4.12.0/d8/dbc/tutorial_histogram_calculation.html
