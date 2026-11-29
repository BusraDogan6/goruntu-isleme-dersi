import cv2
import numpy as np
import matplotlib.pyplot as plt
import math

klasor = "/content/goruntu-isleme-dersi/3.Hafta"

resim = cv2.imread(
    klasor + "/input/dusuk_kontrast.png",
    cv2.IMREAD_GRAYSCALE
)

# 1. OpenCV CLAHE
clahe = cv2.createCLAHE(
    clipLimit=2.0,
    tileGridSize=(8, 8)
)

opencv_sonuc = clahe.apply(resim)


# 2. Manuel CLAHE
def manuelCLAHE(goruntu, karoSayisi=8, clipLimit=2.0):

    H, W = goruntu.shape

    karoH = math.ceil(H / karoSayisi)
    karoW = math.ceil(W / karoSayisi)

    # Kenarlari tamamla
    ekH = karoH * karoSayisi - H
    ekW = karoW * karoSayisi - W

    tamamlanmis = np.pad(
        goruntu,
        ((0, ekH), (0, ekW)),
        mode="edge"
    )

    # Her karo icin donusum tablosu
    tablolar = np.zeros(
        (karoSayisi, karoSayisi, 256),
        dtype=np.uint8
    )

    for ty in range(karoSayisi):
        for tx in range(karoSayisi):

            karo = tamamlanmis[
                ty * karoH:(ty + 1) * karoH,
                tx * karoW:(tx + 1) * karoW
            ]

            histogram = np.zeros(256, dtype=np.int32)

            # Histogrami elle hesapla
            for piksel in karo.flat:
                histogram[int(piksel)] += 1

            alan = karo.size

            sinir = max(
                1,
                round(clipLimit * alan / 256)
            )

            # Histogram sinirlama
            fazlalik = 0

            for i in range(256):
                if histogram[i] > sinir:
                    fazlalik += histogram[i] - sinir
                    histogram[i] = sinir

            # Fazla pikselleri histogramda dagit
            esitPay = fazlalik // 256
            kalan = fazlalik % 256

            for i in range(256):
                histogram[i] += esitPay

                if i < kalan:
                    histogram[i] += 1

            # CDF ve esitleme tablosu
            toplam = 0

            for i in range(256):
                toplam += histogram[i]

                tablolar[ty, tx, i] = round(
                    255 * toplam / alan
                )

    # Komşu karolar arasinda interpolasyon
    sonuc = np.zeros_like(goruntu)

    for y in range(H):

        gy = (y + 0.5) / karoH - 0.5

        y0 = math.floor(gy)
        wy = gy - y0

        if y0 < 0:
            y0 = y1 = 0
            wy = 0
        elif y0 >= karoSayisi - 1:
            y0 = y1 = karoSayisi - 1
            wy = 0
        else:
            y1 = y0 + 1

        for x in range(W):

            gx = (x + 0.5) / karoW - 0.5

            x0 = math.floor(gx)
            wx = gx - x0

            if x0 < 0:
                x0 = x1 = 0
                wx = 0
            elif x0 >= karoSayisi - 1:
                x0 = x1 = karoSayisi - 1
                wx = 0
            else:
                x1 = x0 + 1

            p = int(goruntu[y, x])

            a = tablolar[y0, x0, p]
            b = tablolar[y0, x1, p]
            c = tablolar[y1, x0, p]
            d = tablolar[y1, x1, p]

            deger = (
                (1 - wy) * ((1 - wx) * a + wx * b)
                + wy * ((1 - wx) * c + wx * d)
            )

            sonuc[y, x] = round(deger)

    return sonuc


manuel_sonuc = manuelCLAHE(resim)

cv2.imwrite(
    klasor + "/03_CLAHE/clahe_opencv.png",
    opencv_sonuc
)

cv2.imwrite(
    klasor + "/03_CLAHE/clahe_manuel.png",
    manuel_sonuc
)

plt.figure(figsize=(16, 5))

for i, (gorsel, baslik) in enumerate([
    (resim, "Orijinal"),
    (opencv_sonuc, "OpenCV CLAHE"),
    (manuel_sonuc, "Manuel CLAHE")
]):
    plt.subplot(1, 3, i + 1)
    plt.imshow(gorsel, cmap="gray", vmin=0, vmax=255)
    plt.title(baslik)
    plt.axis("off")

plt.tight_layout()
plt.savefig(
    klasor + "/03_CLAHE/karsilastirma.png",
    dpi=150
)
plt.show()

print("OpenCV ve manuel CLAHE tamamlandi.")
