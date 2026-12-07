import cv2
import csv
from pathlib import Path
import matplotlib.pyplot as plt

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/01-Template-Matching"
)

# Hocanin verdigi dosyalari oku
resim = cv2.imread(str(klasor / "input/fikstur_A.png"))
sablon = cv2.imread(str(klasor / "input/sablon_parca.png"))

if resim is None or sablon is None:
    raise ValueError("Girdi veya sablon okunamadi!")

# Gri tona cevir
gri = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)
gri_sablon = cv2.cvtColor(sablon, cv2.COLOR_BGR2GRAY)

h, w = gri_sablon.shape

if h > gri.shape[0] or w > gri.shape[1]:
    raise ValueError("Sablon ana goruntuden buyuk!")

# OpenCV'nin alti sablon eslestirme yontemi
yontemler = {
    "TM_SQDIFF": cv2.TM_SQDIFF,
    "TM_SQDIFF_NORMED": cv2.TM_SQDIFF_NORMED,
    "TM_CCORR": cv2.TM_CCORR,
    "TM_CCORR_NORMED": cv2.TM_CCORR_NORMED,
    "TM_CCOEFF": cv2.TM_CCOEFF,
    "TM_CCOEFF_NORMED": cv2.TM_CCOEFF_NORMED
}

sonuclar = []
haritalar = []

# Alti yontemi sirayla uygula
for ad, yontem in yontemler.items():

    # Sablon eslestirmeyi yap
    skor_haritasi = cv2.matchTemplate(
        gri,
        gri_sablon,
        yontem
    )

    # Minimum, maksimum ve konumlari bul
    min_deger, max_deger, min_konum, max_konum = (
        cv2.minMaxLoc(skor_haritasi)
    )

    # SQDIFF yontemlerinde minimum en iyidir
    if ad.startswith("TM_SQDIFF"):
        en_iyi_konum = min_konum
        en_iyi_skor = min_deger
        secim = "Minimum"
    else:
        en_iyi_konum = max_konum
        en_iyi_skor = max_deger
        secim = "Maksimum"

    x, y = en_iyi_konum

    # Eslesen nesneyi yesil dikdortgen ile goster
    isaretli = resim.copy()

    cv2.rectangle(
        isaretli,
        (x, y),
        (x + w, y + h),
        (0, 255, 0),
        3
    )

    # Sonuc goruntusunu kaydet
    cv2.imwrite(
        str(klasor / "sonuc" / f"{ad}_sonuc.png"),
        isaretli
    )

    haritalar.append((ad, skor_haritasi, en_iyi_konum))

    sonuclar.append({
        "Yontem": ad,
        "Secim": secim,
        "X": x,
        "Y": y,
        "Skor": float(en_iyi_skor)
    })

    print(
        ad,
        "-> Konum:", en_iyi_konum,
        "Skor:", round(float(en_iyi_skor), 5)
    )

# Sonuclari CSV olarak kaydet
with open(
    klasor / "sonuc/sonuclar.csv",
    "w",
    newline="",
    encoding="utf-8"
) as dosya:

    yazici = csv.DictWriter(
        dosya,
        fieldnames=["Yontem", "Secim", "X", "Y", "Skor"]
    )

    yazici.writeheader()
    yazici.writerows(sonuclar)


# Alti skor haritasini yan yana goster
fig, eksenler = plt.subplots(2, 3, figsize=(18, 10))

for ax, (ad, harita, konum) in zip(
    eksenler.flat,
    haritalar
):
    ax.imshow(harita, cmap="viridis")

    # En iyi eslesme noktasini isaretle
    ax.plot(
        konum[0],
        konum[1],
        "r+",
        markersize=13,
        markeredgewidth=2
    )

    ax.set_title(ad)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")

fig.suptitle("Alti Template Matching Skor Haritasi", fontsize=16)
plt.tight_layout()

plt.savefig(
    klasor / "sonuc/alti_skor_haritasi.png",
    dpi=150
)
plt.show()


# Alti yontemin buldugu nesneleri goster
fig, eksenler = plt.subplots(2, 3, figsize=(18, 10))

for ax, sonuc in zip(eksenler.flat, sonuclar):

    ad = sonuc["Yontem"]

    isaretli = cv2.imread(
        str(klasor / "sonuc" / f"{ad}_sonuc.png")
    )

    ax.imshow(
        cv2.cvtColor(isaretli, cv2.COLOR_BGR2RGB)
    )

    ax.set_title(
        f"{ad}\nKonum: ({sonuc['X']}, {sonuc['Y']})"
    )

    ax.axis("off")

fig.suptitle("Alti Yontemin Buldugu Eslesmeler", fontsize=16)
plt.tight_layout()

plt.savefig(
    klasor / "sonuc/alti_yontem_karsilastirma.png",
    dpi=150
)
plt.show()

print("\nTum islemler tamamlandi.")
