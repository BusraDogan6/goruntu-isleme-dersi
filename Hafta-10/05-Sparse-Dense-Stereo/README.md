# Hafta 10 — Görev 5: Sparse ve Dense Stereo

Kenar tabanlı sparse stereo, OpenCV Canny ile bulunan sol kenar pikselleri için sağ görüntünün aynı satırındaki kenar adaylarını 7×7 manuel SAD ile eşleştirir. Dense stereo, OpenCV StereoSGBM kullanır.

Her iki yöntem aynı boyuttaki rektifiye stereo görüntülerde çalışır. Hesaplama süreleri, geçerli disparity piksel sayısı/kapsamı ve ortak kenar bölgelerinde disparity farkları ölçülür.

**Doğruluk hakkında önemli sınırlama:** Depoda ground-truth disparity olmadığı için mutlak doğruluk ölçülemez. Kod ortak kenarlarda medyan mutlak disparity farkı ve ±2 piksel uyuşma yüzdesini raporlar; bu iki yöntemin kendi aralarındaki *tutarlılığıdır*, gerçek derinliğe göre accuracy değildir. Etiketli gerçek disparity sağlanırsa hata ölçümü ilave edilmelidir.

Çalıştırma: Python paketleri opencv-python, numpy, matplotlib; ardından terminalde python Hafta-10/05-Sparse-Dense-Stereo/sparse_dense_stereo.py çalıştırın. Girdi: Hafta-10/01-Stereo-Matching/input içindeki sol.png ve sag.png.

Çıktı: sparse_dense_karsilastirma.csv, sparse_dense_karsilastirma.png, sparse_disparity.npy, dense_disparity.npy, karsilastirma_yorumu.txt. Zamanlar gerçek çalışma sırasında oluşturulur; tahmini süre yazılmamıştır.
