import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-13/03-Oznitelik-Vektor-Yakinligi"
)

girdi = klasor / "input"
cikti = klasor / "sonuc"
cikti.mkdir(exist_ok=True)

# 1. Resmi oku
resim = cv2.imread(str(girdi / "meyveler.png"))

if resim is None:
    raise FileNotFoundError("Meyveler resmi bulunamadi!")

rgb = cv2.cvtColor(resim, cv2.COLOR_BGR2RGB)
H, W = rgb.shape[:2]


# 2. RGB histogramindan 48 boyutlu vektor olustur
def rgbVektor(roi):

    histogramlar = []

    for kanal in range(3):

        hist = cv2.calcHist(
            [roi],
            [kanal],
            None,
            [16],
            [0, 256]
        ).flatten().astype(np.float64)

        # Piksel sayisindan bagimsiz hale getir
        hist = hist / hist.sum()

        histogramlar.append(hist)

    return np.concatenate(histogramlar)


# 3. Oklid uzakligini kendimiz hesapla
def oklidUzakligi(vektor1, vektor2):

    if vektor1.shape != vektor2.shape:
        raise ValueError("Vektor boyutlari ayni olmali!")

    toplam = 0.0

    for i in range(len(vektor1)):
        fark = float(vektor1[i] - vektor2[i])
        toplam += fark * fark

    return float(np.sqrt(toplam))


# 4. ROI koordinatlari
# Birinci ROI onceki gorevle ayni
bolgeler = {
    "Kirmizi_1": (
        int(W * 0.11),
        int(H * 0.45),
        int(W * 0.20),
        int(H * 0.26)
    ),
    "Kirmizi_2": (
        int(W * 0.13),
        int(H * 0.49),
        int(W * 0.19),
        int(H * 0.24)
    ),
    "Yesil_Elma": (
        int(W * 0.61),
        int(H * 0.55),
        int(W * 0.13),
        int(H * 0.19)
    )
}

# 5. ROI'lerden vektor cikar
vektorler = {}
kesitler = {}

for ad, (x, y, w, h) in bolgeler.items():

    roi = rgb[y:y+h, x:x+w]

    if roi.size == 0:
        raise ValueError(f"ROI bos: {ad}")

    kesitler[ad] = roi
    vektorler[ad] = rgbVektor(roi)

    np.save(
        cikti / f"{ad.lower()}_vektoru.npy",
        vektorler[ad]
    )


# 6. Birinci vektoru onceki gorevle dogrula
referans = np.load(
    girdi / "kirmizi_elma_referans.npy"
)

if not np.allclose(
    referans,
    vektorler["Kirmizi_1"],
    atol=1e-6
):
    raise ValueError(
        "Gorev 2 ile ayni ROI veya histogram kullanilmamis!"
    )

# Gercek karsilastirmada onceki gorevin vektorunu kullan
vektorler["Kirmizi_1"] = referans.astype(np.float64)

print("Onceki gorevdeki RGB vektoru dogrulandi.")


# 7. Vektorlerin uzakliklarini hesapla
v1 = vektorler["Kirmizi_1"]
v2 = vektorler["Kirmizi_2"]
v3 = vektorler["Yesil_Elma"]

sonuclar = [
    {
        "Karsilastirma": "Kirmizi 1 - Kendisi",
        "Oklid_Uzakligi": oklidUzakligi(v1, v1)
    },
    {
        "Karsilastirma": "Kirmizi 1 - Kirmizi 2",
        "Oklid_Uzakligi": oklidUzakligi(v1, v2)
    },
    {
        "Karsilastirma": "Kirmizi 1 - Yesil Elma",
        "Oklid_Uzakligi": oklidUzakligi(v1, v3)
    }
]

tablo = pd.DataFrame(sonuclar)

tablo.to_csv(
    cikti / "uzaklik_sonuclari.csv",
    index=False,
    encoding="utf-8-sig"
)

# Vektor degerlerini de CSV olarak kaydet
pd.DataFrame({
    "Oznitelik": range(1, 49),
    "Kirmizi_1": v1,
    "Kirmizi_2": v2,
    "Yesil_Elma": v3
}).to_csv(
    cikti / "oznitelik_vektorleri.csv",
    index=False,
    encoding="utf-8-sig"
)


# 8. ROI'leri orijinal resim uzerinde goster
fig, ax = plt.subplots(figsize=(13, 8))

ax.imshow(rgb)

renkler = {
    "Kirmizi_1": "red",
    "Kirmizi_2": "yellow",
    "Yesil_Elma": "lime"
}

for ad, (x, y, w, h) in bolgeler.items():

    dikdortgen = Rectangle(
        (x, y), w, h,
        fill=False,
        edgecolor=renkler[ad],
        linewidth=3
    )

    ax.add_patch(dikdortgen)

    ax.text(
        x, y-10, ad,
        color="white",
        fontsize=10,
        fontweight="bold",
        bbox={"facecolor": "black", "alpha": 0.7}
    )

ax.set_title("Karsilastirilan ROI Bolgeleri")
ax.axis("off")
plt.tight_layout()

plt.savefig(
    cikti / "roi_karsilastirma.png",
    dpi=150
)
plt.close()


# 9. Uc ROI'nin histogram vektorlerini karsilastir
fig, ax = plt.subplots(figsize=(15, 5))

for ad in ["Kirmizi_1", "Kirmizi_2", "Yesil_Elma"]:

    ax.plot(
        range(48),
        vektorler[ad],
        label=ad,
        linewidth=1.8
    )

ax.axvline(15.5, color="gray", linestyle="--")
ax.axvline(31.5, color="gray", linestyle="--")

ax.set_xlabel("Oznitelik indeksi")
ax.set_ylabel("Normalize histogram degeri")
ax.set_title("48 Boyutlu RGB Oznitelik Vektorleri")
ax.legend()
ax.grid(alpha=0.25)

plt.tight_layout()

plt.savefig(
    cikti / "vektor_karsilastirma.png",
    dpi=150
)
plt.close()


# 10. Oklid uzakliklarini grafikle goster
fig, ax = plt.subplots(figsize=(11, 5))

etiketler = [
    "Ayni vektor",
    "Kirmizi - Kirmizi",
    "Kirmizi - Yesil"
]

uzakliklar = tablo["Oklid_Uzakligi"].to_numpy()

ax.bar(
    etiketler,
    uzakliklar,
    color=["gray", "orange", "steelblue"]
)

for i, uzaklik in enumerate(uzakliklar):
    ax.text(
        i,
        uzaklik + 0.01,
        f"{uzaklik:.4f}",
        ha="center"
    )

ax.set_ylabel("Oklid uzakligi")
ax.set_title("Oznitelik Vektorlerinin Yakinligi")
ax.set_ylim(0, max(0.1, float(max(uzakliklar)) * 1.2))
ax.grid(axis="y", alpha=0.2)

plt.tight_layout()

plt.savefig(
    cikti / "uzaklik_grafigi.png",
    dpi=150
)
plt.close()


# 11. Sonuc tablosu
print("\nOZNITELIK VEKTORLERININ YAKINLIGI")
print(tablo.to_string(index=False))

print("\nVektor boyutlari:")
for ad, vektor in vektorler.items():
    print(ad, ":", len(vektor))

# Kontroller
assert len(v1) == len(v2) == len(v3) == 48
assert np.isclose(oklidUzakligi(v1, v1), 0)
assert np.isclose(
    oklidUzakligi(v1, v2),
    oklidUzakligi(v2, v1)
)

print("\nTum kontroller basarili!")
print("Grafikler ve CSV dosyalari kaydedildi.")
