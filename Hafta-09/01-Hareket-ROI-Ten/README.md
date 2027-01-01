# Hafta 09 — Hareketli ROI ve Ten Rengi Tespiti

## Amaç
Web kamerasından alınan canlı görüntü üzerinde hareketli bölgeyi ROI olarak seçmek ve bu bölgede ten rengi segmentasyonu uygulamak.

## Yöntem
- `cv2.VideoCapture` ile canlı kareler okunur.
- MOG2 arka plan çıkarma ve morfolojik işlemlerle hareket maskesi oluşturulur.
- En büyük uygun hareketli bölge ROI seçilir.
- RGB, HSV ve YCrCb koşullarından en az ikisine uyan pikseller ten rengi kabul edilir.
- ROI içindeki ten rengi dışındaki pikseller kırmızı gösterilir.

## Çalıştırma
```bash
pip install opencv-python numpy
python Hafta-09/01-Hareket-ROI-Ten/kamera_roi_ten.py --camera 0
```

`S`: Kare, hareket maskesi ve ROI görselini kaydet. `Q` veya Esc: çıkış.

Uygulama, işletim sisteminin kameraya erişebildiği bir bilgisayarda çalıştırılır. Standart bulut Colab oturumunda doğrudan yerel kamera erişimi bulunmayabilir.

## Çıktılar
Orijinal kare, hareket maskesi ve ROI üzerindeki ten segmentasyonu. Ortamın ışık ve hareket koşullarına bağlı olarak eşik değerleri ayarlanabilir.
