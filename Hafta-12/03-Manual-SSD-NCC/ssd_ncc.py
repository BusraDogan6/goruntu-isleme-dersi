import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/03-Manual-SSD-NCC"
)

girdi = klasor / "input"
cikti = klasor / "sonuc"
cikti.mkdir(exist_ok=True)


# Her olasi sablon bolgesinin toplam piksel degerleri
def bolgeToplamlari(resim, h, w):
    integral = resim.cumsum(axis=0).cumsum(axis=1)
    integral = np.pad(integral, ((1, 0), (1, 0)))

    toplam = (
        integral[h:, w:]
        - integral[:-h, w:]
        - integral[h:, :-w]
        + integral[:-h, :-w]
    )
    return toplam


# Resim ile sablonun carpim toplamlari
# FFT kullanarak kendimiz hesapliyoruz
def carpimToplamlari(resim, sablon):
    H, W = resim.shape
    h, w = sablon.shape

    boyut = (H + h - 1, W + w - 1)

    f_resim = np.fft.rfft2(resim, s=boyut)
    f_sablon = np.fft.rfft2(
        sablon[::-1, ::-1], s=boyut
    )

    carpim = np.fft.irfft2(
        f_resim * f_sablon, s=boyut
    )

    return carpim[h-1:H, w-1:W]


# 1. Kendi SSD fonksiyonumuz
def my_ssd(resim, sablon):
    I = resim.astype(np.float64)
    T = sablon.astype(np.float64)

    h, w = T.shape

    # SSD = toplam(I^2) + toplam(T^2) - 2*toplam(I*T)
    toplam_I2 = bolgeToplamlari(I * I, h, w)
    toplam_T2 = np.sum(T * T)
    toplam_IT = carpimToplamlari(I, T)

    sonuc = toplam_I2 + toplam_T2 - 2 * toplam_IT

    # Sayisal hesaplamadan kaynaklanan kucuk
    # negatif hatalari sifirla
    return np.maximum(sonuc, 0.0)


# 2. Kendi NCC (ZNCC) fonksiyonumuz
def my_ncc(resim, sablon):
    I = resim.astype(np.float64)
    T = sablon.astype(np.float64)

    h, w = T.shape
    N = h * w

    toplam_I = bolgeToplamlari(I, h, w)
    toplam_I2 = bolgeToplamlari(I * I, h, w)

    toplam_T = np.sum(T)
    toplam_T2 = np.sum(T * T)

    toplam_IT = carpimToplamlari(I, T)

    # Ortalama parlaklik etkisini cikar
    pay = toplam_IT - (toplam_I * toplam_T / N)

    # Yerel varyans hesapla
    varyans_I = toplam_I2 - (toplam_I ** 2 / N)
    varyans_T = toplam_T2 - (toplam_T ** 2 / N)

    varyans_I = np.maximum(varyans_I, 0)
    varyans_T = max(float(varyans_T), 0.0)

    # Sabit parlaklikli sablon ozel durumu
    if varyans_T < 1e-12:
        return np.ones_like(toplam_I)

    payda = np.sqrt(varyans_I * varyans_T)

    sonuc = np.zeros_like(pay)

    np.divide(
        pay,
        payda,
        out=sonuc,
        where=payda > 1e-12
    )

    return np.clip(sonuc, -1.0, 1.0)


# En iyi eslesme konumunu bul
def enIyiKonum(harita, yontem):
    if yontem == "SSD":
        y, x = np.unravel_index(
            np.argmin(harita), harita.shape
        )
    else:
        y, x = np.unravel_index(
            np.argmax(harita), harita.shape
        )

    return int(x), int(y)


# Bulunan konumu resim uzerine ciz
def konumCiz(resim, konum, w, h, renk):
    sonuc = resim.copy()

    x, y = konum

    cv2.rectangle(
        sonuc,
        (x, y),
        (x + w, y + h),
        renk,
        3
    )
    return sonuc


butun_sonuclar = []

sablon = cv2.imread(
    str(girdi / "sablon_parca.png"),
    cv2.IMREAD_GRAYSCALE
)

if sablon is None:
    raise FileNotFoundError("Sablon bulunamadi!")

sh, sw = sablon.shape


for fikstur in ["A", "B"]:

    print("\n" + "=" * 45)
    print("FIKSTUR:", fikstur)

    renkli = cv2.imread(
        str(girdi / f"fikstur_{fikstur}.png")
    )

    if renkli is None:
        raise FileNotFoundError(
            f"Fikstur {fikstur} okunamadi!"
        )

    gri = cv2.cvtColor(
        renkli, cv2.COLOR_BGR2GRAY
    )

    if gri.shape[0] < sh or gri.shape[1] < sw:
        raise ValueError("Sablon resimden buyuk!")

    haritalar = {}

    yontemler = [
        ("SSD", my_ssd, cv2.TM_SQDIFF),
        ("NCC", my_ncc, cv2.TM_CCOEFF_NORMED)
    ]

    for ad, fonksiyon, opencv_yontemi in yontemler:

        # Kendi fonksiyonumuzun suresi
        baslangic = time.perf_counter()

        kendi = fonksiyon(gri, sablon)

        kendi_sure = (
            time.perf_counter() - baslangic
        ) * 1000

        # OpenCV fonksiyonunun suresi
        baslangic = time.perf_counter()

        opencv = cv2.matchTemplate(
            gri,
            sablon,
            opencv_yontemi
        )

        opencv_sure = (
            time.perf_counter() - baslangic
        ) * 1000

        # Her iki sonuc haritasini karsilastir
        fark = np.abs(
            kendi - opencv.astype(np.float64)
        )

        mae = float(np.mean(fark))
        en_buyuk_fark = float(np.max(fark))

        # SSD ve NCC farklari farkli olceklerde
        # oldugundan goreli hatayi da kaydet
        goreli_mae = mae / (
            float(np.mean(np.abs(opencv))) + 1e-12
        )

        kendi_konum = enIyiKonum(kendi, ad)
        opencv_konum = enIyiKonum(opencv, ad)

        haritalar[ad] = {
            "kendi": kendi,
            "opencv": opencv,
            "fark": fark,
            "konum": kendi_konum
        }

        butun_sonuclar.append({
            "Fikstur": fikstur,
            "Yontem": ad,
            "Kendi_Sure_ms": round(kendi_sure, 3),
            "OpenCV_Sure_ms": round(opencv_sure, 3),
            "Piksel_MAE": mae,
            "En_Buyuk_Fark": en_buyuk_fark,
            "Goreli_MAE": goreli_mae,
            "Kendi_X": kendi_konum[0],
            "Kendi_Y": kendi_konum[1],
            "OpenCV_X": opencv_konum[0],
            "OpenCV_Y": opencv_konum[1]
        })

        print("\nYontem:", ad)
        print("Kendi konum:", kendi_konum)
        print("OpenCV konum:", opencv_konum)
        print("Ortalama mutlak fark:", round(mae, 6))
        print("Goreli MAE:", f"{goreli_mae:.8f}")
        print("Kendi sure:", round(kendi_sure, 3), "ms")
        print("OpenCV sure:", round(opencv_sure, 3), "ms")

    # SSD ve NCC haritalarini yan yana goster
    fig, axs = plt.subplots(2, 3, figsize=(17, 10))

    for i, ad in enumerate(["SSD", "NCC"]):
        bilgiler = haritalar[ad]

        basliklar = [
            f"my_{ad.lower()}",
            f"OpenCV {ad}",
            f"{ad} - Mutlak Fark"
        ]

        resimler = [
            bilgiler["kendi"],
            bilgiler["opencv"],
            bilgiler["fark"]
        ]

        for j in range(3):
            ax = axs[i, j]
            im = ax.imshow(resimler[j], cmap="viridis")
            ax.set_title(basliklar[j])
            ax.axis("off")
            fig.colorbar(im, ax=ax, shrink=0.75)

    fig.suptitle(
        f"Fikstur {fikstur} - NumPy ve OpenCV Karsilastirmasi",
        fontsize=15
    )

    plt.tight_layout()

    plt.savefig(
        cikti / f"fikstur_{fikstur}_skor_haritalari.png",
        dpi=150
    )
    plt.show()
    plt.close(fig)

    # En iyi eslesmeleri fotograf uzerinde goster
    fig, axs = plt.subplots(1, 2, figsize=(15, 6))

    for ax, ad in zip(axs, ["SSD", "NCC"]):
        konum = haritalar[ad]["konum"]

        isaretli = konumCiz(
            renkli, konum, sw, sh,
            (0, 255, 0)
        )

        cv2.imwrite(
            str(cikti / f"fikstur_{fikstur}_{ad}_tespit.png"),
            isaretli
        )

        ax.imshow(
            cv2.cvtColor(isaretli, cv2.COLOR_BGR2RGB)
        )

        ax.set_title(f"my_{ad.lower()} - {konum}")
        ax.axis("off")

    plt.tight_layout()

    plt.savefig(
        cikti / f"fikstur_{fikstur}_eslesmeler.png",
        dpi=150
    )
    plt.show()
    plt.close(fig)


# Tum sonuc tablosunu kaydet
tablo = pd.DataFrame(butun_sonuclar)

tablo.to_csv(
    cikti / "ssd_ncc_karsilastirma.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTUM KARŞILASTIRMALAR")
print(tablo.to_string(index=False))
print("\nIslem tamamlandi.")
