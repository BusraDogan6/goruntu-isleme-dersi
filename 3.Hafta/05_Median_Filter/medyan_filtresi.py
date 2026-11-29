import cv2
import numpy as np
import matplotlib.pyplot as plt

klasor = "/content/goruntu-isleme-dersi/3.Hafta"

resim = cv2.imread(
    klasor + "/input/salt_pepper.png",
    cv2.IMREAD_GRAYSCALE
)

# 1. OpenCV Median
opencv_sonuc = cv2.medianBlur(resim, 5)

# 2. Manuel 5x5 Median
tampon = np.pad(
    resim,
    2,
    mode="edge"
)

manuel_sonuc = np.zeros_like(resim)

for y in range(resim.shape[0]):
    for x in range(resim.shape[1]):

        degerler = []

        # 5x5 = 25 piksel
        for ky in range(5):
            for kx in range(5):

                degerler.append(
                    int(tampon[y + ky, x + kx])
                )

        # 25 degeri sirala
        degerler.sort()

        # Ortadaki = 13. eleman
        manuel_sonuc[y, x] = degerler[12]

cv2.imwrite(
    klasor + "/05_Median_Filter/median_opencv.png",
    opencv_sonuc
)

cv2.imwrite(
    klasor + "/05_Median_Filter/median_manuel.png",
    manuel_sonuc
)

plt.figure(figsize=(16, 5))

for i, (gorsel, baslik) in enumerate([
    (resim, "Salt-Pepper Gurultulu"),
    (opencv_sonuc, "OpenCV Median 5x5"),
    (manuel_sonuc, "Manuel Median 5x5")
]):
    plt.subplot(1, 3, i + 1)
    plt.imshow(gorsel, cmap="gray", vmin=0, vmax=255)
    plt.title(baslik)
    plt.axis("off")

plt.tight_layout()
plt.savefig(
    klasor + "/05_Median_Filter/karsilastirma.png",
    dpi=150
)
plt.show()

farkli_piksel = np.count_nonzero(
    opencv_sonuc != manuel_sonuc
)

print("OpenCV ve manuel sonuc arasindaki farkli piksel:", farkli_piksel)
