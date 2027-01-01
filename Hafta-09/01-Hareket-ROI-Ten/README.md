# Hafta 09 — Hareketli kamera ROI ve ten rengi tespiti

`kamera_roi_ten.py` gerçek web kamerasından **anlık görüntü** alır (`cv2.VideoCapture`). `MOG2` arka plan çıkarma ve morfolojik filtreleme ile hareketi bulur, en büyük hareketli bölgeyi ROI seçer. ROI içinde RGB / HSV / YCrCb koşullarından en az ikisine uyan pikseller ten rengi kabul edilir; ten olmayan pikseller **kırmızı** yapılır. Kare üzerinde ROI dikdörtgeni gösterilir.

## Çalıştırma

Yerel bilgisayarda OpenCV'nin pencere ve kamera erişimi bulunan ortamda:

```bash
pip install opencv-python numpy
python Hafta-09/01-Hareket-ROI-Ten/kamera_roi_ten.py --camera 0
```

`S`: Orijinal kare, hareket maskesi ve ROI/ten sonucu üçlü kayıt. `Q` veya Esc: çıkış.

**Uygulama notu:** Klasördeki JPG dosyaları örnek görsellerdir. Canlı kamera performansı yerel kamera erişimi bulunan bir bilgisayarda sınanmalıdır. Standart Google Colab sunucusunda `cv2.VideoCapture(0)` kişisel web kamerasına erişemez. Kamera testi sırasında `S` tuşuyla üretilen orijinal kare, hareket maskesi ve ROI sonucu karşılaştırılabilir.

Hareket ve ten rengi eşikleri ışığa/arka plana duyarlıdır. Bu uygulama insanların kimliğini belirlemez.
