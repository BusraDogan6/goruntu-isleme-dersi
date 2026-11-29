import cv2
import numpy as np
import matplotlib.pyplot as plt

klasor = "/content/goruntu-isleme-dersi/3.Hafta"

resim = cv2.imread(
    klasor + "/input/gauss_gurultulu.png",
    cv2.IMREAD_GRAYSCALE
)

# 3x3 ortalama cekirdegi
kernel = [
    [1/9, 1/9, 1/9],
    [1/9, 1/9, 1/9],
    [1/9, 1/9, 1/9]
]

tampon = np.pad(resim, 1, mode="edge")
sonuc = np.zeros_like(resim)

# Manuel konvolusyon
for y in range(resim.shape[0]):
    for x in range(resim.shape[1]):

        toplam = 0.0

        for ky in range(3):
            for kx in range(3):

                toplam += (
                    int(tampon[y + ky, x + kx])
                    * kernel[ky][kx]
                )

        sonuc[y, x] = round(toplam)

cv2.imwrite(
    klasor + "/04_Mean_Filter/ortalama_3x3.png",
    sonuc
)

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.imshow(resim, cmap="gray", vmin=0, vmax=255)
plt.title("Gaussian Gurultulu")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(sonuc, cmap="gray", vmin=0, vmax=255)
plt.title("Manuel 3x3 Ortalama Filtresi")
plt.axis("off")

plt.tight_layout()
plt.savefig(
    klasor + "/04_Mean_Filter/karsilastirma.png",
    dpi=150
)
plt.show()

print("3x3 manuel konvolusyon tamamlandi.")
