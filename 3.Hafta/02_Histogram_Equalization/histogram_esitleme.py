import cv2
import numpy as np
import matplotlib.pyplot as plt

klasor = "/content/goruntu-isleme-dersi/3.Hafta"

resim = cv2.imread(
    klasor + "/input/dusuk_kontrast.png",
    cv2.IMREAD_GRAYSCALE
)

# Histogrami elle hesaplayan fonksiyon
def histogramHesapla(goruntu):
    histogram = [0] * 256

    for y in range(goruntu.shape[0]):
        for x in range(goruntu.shape[1]):
            deger = int(goruntu[y, x])
            histogram[deger] += 1

    return histogram


histogram = histogramHesapla(resim)

# CDF hesapla
cdf = [0] * 256
toplam = 0

for i in range(256):
    toplam += histogram[i]
    cdf[i] = toplam

# İlk sıfır olmayan CDF değeri
cdf_min = next(
    (deger for deger in cdf if deger > 0),
    0
)

piksel_sayisi = resim.size

# Histogram esitleme tablosu
tablo = [0] * 256

for i in range(256):
    if piksel_sayisi > cdf_min:
        yeni = (
            (cdf[i] - cdf_min) * 255
            / (piksel_sayisi - cdf_min)
        )
        tablo[i] = max(0, min(255, round(yeni)))

# Tabloyu görüntüye uygula
sonuc = np.zeros_like(resim)

for y in range(resim.shape[0]):
    for x in range(resim.shape[1]):
        sonuc[y, x] = tablo[int(resim[y, x])]

yeni_histogram = histogramHesapla(sonuc)

cv2.imwrite(
    klasor + "/02_Histogram_Equalization/esitlenmis.png",
    sonuc
)

# Histogram ve CDF verilerini kaydet
with open(
    klasor + "/02_Histogram_Equalization/histogram_cdf.txt",
    "w"
) as dosya:
    dosya.write("Deger Histogram CDF\n")

    for i in range(256):
        dosya.write(
            f"{i} {histogram[i]} {cdf[i]}\n"
        )

# Karsilastirma
plt.figure(figsize=(13, 9))

plt.subplot(2, 2, 1)
plt.imshow(resim, cmap="gray", vmin=0, vmax=255)
plt.title("Orijinal Dusuk Kontrast")
plt.axis("off")

plt.subplot(2, 2, 2)
plt.imshow(sonuc, cmap="gray", vmin=0, vmax=255)
plt.title("Manuel Histogram Equalization")
plt.axis("off")

plt.subplot(2, 2, 3)
plt.bar(range(256), histogram, width=1)
plt.title("Orijinal Histogram")
plt.xlim(0, 255)

plt.subplot(2, 2, 4)
plt.bar(range(256), yeni_histogram, width=1)
plt.title("Esitlenmis Histogram")
plt.xlim(0, 255)

plt.tight_layout()

plt.savefig(
    klasor + "/02_Histogram_Equalization/karsilastirma.png",
    dpi=150
)

plt.show()

print("Histogram, CDF ve manuel esitleme tamamlandi.")
