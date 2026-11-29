import cv2
import numpy as np
import matplotlib.pyplot as plt

klasor = "/content/goruntu-isleme-dersi/3.Hafta"

resim = cv2.imread(
    klasor + "/input/dusuk_kontrast.png",
    cv2.IMREAD_GRAYSCALE
)

# Minimum ve maksimumu elle bul
minimum = 255
maksimum = 0

for y in range(resim.shape[0]):
    for x in range(resim.shape[1]):
        deger = int(resim[y, x])

        if deger < minimum:
            minimum = deger

        if deger > maksimum:
            maksimum = deger

# Min-Max kontrast genisletme
sonuc = np.zeros_like(resim)

if maksimum > minimum:
    for y in range(resim.shape[0]):
        for x in range(resim.shape[1]):
            sonuc[y, x] = round(
                (int(resim[y, x]) - minimum)
                * 255 / (maksimum - minimum)
            )

cv2.imwrite(
    klasor + "/01_Contrast_Stretching/minmax_sonuc.png",
    sonuc
)

print("Minimum:", minimum)
print("Maksimum:", maksimum)

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.imshow(resim, cmap="gray", vmin=0, vmax=255)
plt.title("Dusuk Kontrast")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(sonuc, cmap="gray", vmin=0, vmax=255)
plt.title("Manuel Min-Max (0-255)")
plt.axis("off")

plt.tight_layout()
plt.savefig(
    klasor + "/01_Contrast_Stretching/karsilastirma.png",
    dpi=150
)
plt.show()
