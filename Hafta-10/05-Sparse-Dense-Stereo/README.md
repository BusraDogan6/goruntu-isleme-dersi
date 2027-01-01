# Hafta 10 — Görev 5: Kenar Tabanlı Sparse ve Dense Stereo Karşılaştırması

## Amaç

Rektifiye stereo görüntüler üzerinde **sparse (seyrek)** ve **dense (yoğun)** stereo eşleştirmeyi uygulamak, çalışma süresi, disparity haritası kapsamı ve doğruluk farklarını analiz etmek.

## Yöntem

**Sparse stereo:** Sol ve sağ görüntülere Canny kenar tespiti uygulanır. Sol kenarlardaki pikseller için sağ görüntünün aynı epipolar satırındaki kenar adayları 7 × 7 **SAD blok eşleştirmesi** ile incelenir. Sadece eşleşen kenar noktalarının disparity değerleri hesaplanır.

**Dense stereo:** OpenCV StereoSGBM, görüntüdeki tüm uygun piksellerin disparity haritasını hesaplar. İki algoritma da aynı rektifiye sol/sağ görüntü çifti üzerinde denenir. Hesaplama süreleri ayrı ayrı ölçülür.

## Çalıştırma

```bash
pip install opencv-python numpy matplotlib
python Hafta-10/05-Sparse-Dense-Stereo/sparse_dense_stereo.py
```

Girdiler `Hafta-10/01-Stereo-Matching/input/sol.png` ve `sag.png` dosyalarından okunur.

## Gerçek disparity ile doğruluk analizi

Middlebury Tsukuba veri kümesi, eşleşen referans kamera için gerçek (ground-truth) disparity haritası da sunar:

https://vision.middlebury.edu/stereo/data/scenes2001/

**Önemli:** Ground-truth haritası, kullanılan sol kamera görüntüsüyle **aynı bakış açısına, aynı geometriye ve aynı orijinal çözünürlüğe** ait olmalıdır. Middlebury Tsukuba 2001 PGM verilerinde disparity kod değerleri 8 ile ölçeklidir. Eşleşen ground-truth dosyası temin edilirse:

```bash
python Hafta-10/05-Sparse-Dense-Stereo/sparse_dense_stereo.py --ground-truth tsukuba_gt.pgm --gt-scale 8
```

İki yöntem için gerçek disparity karşılaştırması `ground_truth_hata_raporu.csv` dosyasına kaydedilir: **MAE**, medyan mutlak disparity hatası, **1 piksel üzeri hata yüzdesi** ve referans piksellerde kapsam yüzdesi.

Etiketli gerçek disparity dosyası verilmediğinde, ortak kenarlardaki iki yöntem arasındaki **±2 piksel uyumu** ve medyan disparity farkı da raporlanır. Bunlar **gerçek doğruluk ölçümü değil**, yöntemler arası tutarlılık ölçümleridir.

## Çıktılar

- `sparse_dense_karsilastirma.csv`: Süre, nokta sayısı, kapsam ve yöntemler arası uyuşma.
- `sparse_dense_karsilastirma.png`: Sol görüntü, Canny kenarları, sparse ve dense disparity görselleri.
- `sparse_disparity.npy`, `dense_disparity.npy`: Ham disparity haritaları.
- `karsilastirma_yorumu.txt`: Çalışmanın yorumları.
- `ground_truth_hata_raporu.csv`: Gerçek disparity sağlandığında hata analizi.

Tüm çalışma süreleri programın çalıştırıldığı bilgisayarda ölçülür.
