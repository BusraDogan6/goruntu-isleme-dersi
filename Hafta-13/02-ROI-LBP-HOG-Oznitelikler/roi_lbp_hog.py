import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Dosya yollari
klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-13/02-ROI-LBP-HOG-Oznitelikler"
)
cikti = klasor / "sonuc"
cikti.mkdir(exist_ok=True)

# 1. Resmi oku
resim_bgr = cv2.imread(str(klasor / "input/meyveler.png"))

if resim_bgr is None:
    raise FileNotFoundError("meyveler.png bulunamadi!")

resim = cv2.cvtColor(resim_bgr, cv2.COLOR_BGR2RGB)
H, W = resim.shape[:2]

# 2. Gorev 1'deki ayni kirmizi elma ROI'sini sec
x = int(W * 0.11)
y = int(H * 0.45)
w = int(W * 0.20)
h = int(H * 0.26)

roi = resim[y:y+h, x:x+w]

# HOG ve LBP icin standart boyut
roi128 = cv2.resize(
    roi, (128, 128), interpolation=cv2.INTER_AREA
)
gri = cv2.cvtColor(roi128, cv2.COLOR_RGB2GRAY)

isaretli = resim.copy()
cv2.rectangle(
    isaretli, (x, y), (x+w, y+h), (0,255,0), 5
)

cv2.imwrite(
    str(cikti / "roi_isaretli.png"),
    cv2.cvtColor(isaretli, cv2.COLOR_RGB2BGR)
)
cv2.imwrite(
    str(cikti / "roi_kesiti.png"),
    cv2.cvtColor(roi, cv2.COLOR_RGB2BGR)
)


# 3. LBP: 3x3 komsuluk ile kendi fonksiyonumuz
def lbp_hesapla(gri_resim):

    yukseklik, genislik = gri_resim.shape
    merkez = gri_resim[1:-1, 1:-1]

    kodlar = np.zeros(merkez.shape, dtype=np.uint8)

    komsular = [
        (-1, -1), (-1, 0), (-1, 1), (0, 1),
        (1, 1), (1, 0), (1, -1), (0, -1)
    ]

    for bit, (dy, dx) in enumerate(komsular):

        komsu = gri_resim[
            1+dy:yukseklik-1+dy,
            1+dx:genislik-1+dx
        ]

        kodlar |= (
            (komsu >= merkez).astype(np.uint8) << bit
        )

    histogram = np.bincount(
        kodlar.ravel(), minlength=256
    ).astype(np.float32)

    histogram /= histogram.sum()

    return kodlar, histogram


lbp_harita, lbp_vektor = lbp_hesapla(gri)


# 4. HOG: Gradyan, hucre ve blok hesaplamalari
def hog_hesapla(gri_resim):

    g = gri_resim.astype(np.float32)

    # Yatay ve dikey gradyanlar
    dx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=1)
    dy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=1)

    buyukluk = cv2.magnitude(dx, dy)

    # Yonler 0-180 derece arasinda
    aci = (np.degrees(np.arctan2(dy, dx)) + 180) % 180

    # 9 yon araligi, her biri 20 derece
    yon_kutusu = np.minimum(
        (aci / 20).astype(np.int32), 8
    )

    # Her hucre 8x8 piksel
    hucre = 8
    satir = g.shape[0] // hucre
    sutun = g.shape[1] // hucre

    histler = np.zeros(
        (satir, sutun, 9), dtype=np.float32
    )

    for i in range(satir):
        for j in range(sutun):

            ys = slice(i*8, (i+1)*8)
            xs = slice(j*8, (j+1)*8)

            histler[i, j] = np.bincount(
                yon_kutusu[ys, xs].ravel(),
                weights=buyukluk[ys, xs].ravel(),
                minlength=9
            )

    # Komsu 2x2 hucrelerden blok olustur
    # Her blok 2*2*9 = 36 oznitelik
    bloklar = []

    for i in range(satir-1):
        for j in range(sutun-1):

            blok = histler[
                i:i+2, j:j+2, :
            ].ravel()

            # L2 normalizasyonu
            blok = blok / np.sqrt(
                np.sum(blok**2) + 1e-6
            )

            bloklar.append(blok)

    return (
        np.concatenate(bloklar).astype(np.float32),
        histler
    )


hog_vektor, hucre_histleri = hog_hesapla(gri)


# 5. RGB histogrami: 16 + 16 + 16
rgb_parcalari = []

for kanal in range(3):

    hist = cv2.calcHist(
        [roi], [kanal], None, [16], [0,256]
    ).ravel()

    rgb_parcalari.append(
        (hist / hist.sum()).astype(np.float32)
    )

rgb_vektor = np.concatenate(rgb_parcalari)


# 6. Gri seviye histogrami: 16
gri_buyuk = cv2.cvtColor(
    roi, cv2.COLOR_RGB2GRAY
)

gri_hist = cv2.calcHist(
    [gri_buyuk], [0], None, [16], [0,256]
).ravel()

gri_vektor = (
    gri_hist / gri_hist.sum()
).astype(np.float32)


# 7. Her ozniteligi ayri vektor olarak kaydet
vektorler = {
    "lbp": lbp_vektor,
    "hog": hog_vektor,
    "rgb": rgb_vektor,
    "gri": gri_vektor
}

normalize_vektorler = []

for ad, vektor in vektorler.items():

    np.save(
        cikti / f"{ad}_vektoru.npy", vektor
    )

    pd.DataFrame({
        "Indeks": np.arange(len(vektor)),
        "Deger": vektor
    }).to_csv(
        cikti / f"{ad}_vektoru.csv",
        index=False
    )

    # Birlestirmeden once her vektore L2 norm uygula
    norm = np.linalg.norm(vektor)

    if norm > 0:
        normalize_vektorler.append(vektor / norm)
    else:
        normalize_vektorler.append(vektor)


# 8. Birlestirilmis oznitelik vektoru
birlesik = np.concatenate(normalize_vektorler)

# Birlesik vektoru de normalize et
birlesik = birlesik / np.linalg.norm(birlesik)

np.save(
    cikti / "birlesik_vektor.npy", birlesik
)

pd.DataFrame({
    "Indeks": np.arange(len(birlesik)),
    "Deger": birlesik
}).to_csv(
    cikti / "birlesik_vektor.csv",
    index=False
)


# 9. HOG yonlerini gorsellestir
olcek = 3

hog_zemin = cv2.resize(
    gri, (384,384),
    interpolation=cv2.INTER_NEAREST
)

hog_cizim = cv2.cvtColor(
    (hog_zemin * 0.45).astype(np.uint8),
    cv2.COLOR_GRAY2BGR
)

for i in range(16):
    for j in range(16):

        hist = hucre_histleri[i,j]
        en_buyuk = float(hist.max())

        if en_buyuk < 1e-6:
            continue

        cx = int((j*8+4) * olcek)
        cy = int((i*8+4) * olcek)

        for b, deger in enumerate(hist):

            uzunluk = 9 * float(deger) / en_buyuk

            if uzunluk < 1:
                continue

            theta = np.deg2rad(
                (b+0.5)*20 + 90
            )

            ex = np.cos(theta)*uzunluk
            ey = np.sin(theta)*uzunluk

            cv2.line(
                hog_cizim,
                (int(cx-ex), int(cy-ey)),
                (int(cx+ex), int(cy+ey)),
                (0,230,255), 1,
                cv2.LINE_AA
            )

cv2.imwrite(
    str(cikti / "hog_gorsellestirme.png"),
    hog_cizim
)

cv2.imwrite(
    str(cikti / "lbp_haritasi.png"),
    lbp_harita
)


# 10. Sonuclari grafiklerle goster
fig, axs = plt.subplots(2, 3, figsize=(17, 10))

axs[0,0].imshow(isaretli)
axs[0,0].set_title("1. Kirmizi Elmadaki ROI")

axs[0,1].imshow(lbp_harita, cmap="gray")
axs[0,1].set_title("2. LBP Kod Haritasi")

axs[0,2].imshow(
    cv2.cvtColor(hog_cizim, cv2.COLOR_BGR2RGB)
)
axs[0,2].set_title("3. HOG Kenar Yonleri")

for ax in axs[0]:
    ax.axis("off")

axs[1,0].bar(
    np.arange(256), lbp_vektor,
    color="dimgray", width=1
)
axs[1,0].set_title("LBP Histogrami - 256 Deger")
axs[1,0].set_xlabel("LBP kodu")

axs[1,1].plot(
    hog_vektor[:144],
    color="darkorange"
)
axs[1,1].set_title(
    "HOG Vektorunun Ilk 144 Degeri / 8100"
)
axs[1,1].set_xlabel("Oznitelik indeksi")

for i, renk in enumerate(["red", "green", "blue"]):

    axs[1,2].plot(
        range(16),
        rgb_parcalari[i],
        color=renk,
        label="RGB"[i]
    )

axs[1,2].set_title("RGB Histogramlari")
axs[1,2].set_xlabel("Renk araligi")
axs[1,2].legend()

for ax in axs[1]:
    ax.grid(alpha=0.2)

plt.tight_layout()
plt.savefig(
    cikti / "oznitelik_ozet.png", dpi=150
)
plt.show()
plt.close(fig)


# Gri seviye histogramini ayri kaydet
plt.figure(figsize=(9, 4))

plt.bar(
    range(16), gri_vektor,
    color="gray"
)

plt.title("ROI Gri Seviye Histogrami")
plt.xlabel("Parlaklik araligi")
plt.ylabel("Normalize frekans")
plt.tight_layout()

plt.savefig(
    cikti / "gri_histogrami.png", dpi=150
)

plt.show()
plt.close()


# 11. Sayisal sonuclari kontrol et
print("\nROI:", (x, y, w, h))
print("HOG/LBP gorsel boyutu: 128x128")

for ad, vektor in vektorler.items():
    print(
        f"{ad.upper()}: {len(vektor)} boyut"
    )
    print(
        "Ilk 10 deger:",
        np.round(vektor[:10], 4)
    )

print(
    "\nBIRLESIK VEKTOR:",
    len(birlesik), "boyut"
)

print(
    "LBP histogram toplami:",
    round(float(lbp_vektor.sum()), 5)
)

print(
    "RGB kanal toplamlari:",
    [round(float(h.sum()), 5) for h in rgb_parcalari]
)

print(
    "Gri histogram toplami:",
    round(float(gri_vektor.sum()), 5)
)

assert len(lbp_vektor) == 256
assert len(hog_vektor) == 8100
assert len(rgb_vektor) == 48
assert len(gri_vektor) == 16
assert len(birlesik) == 8420
assert np.all(np.isfinite(birlesik))

print("\nTum kontroller basarili!")
print("Sonuc dosyalari kaydedildi.")
