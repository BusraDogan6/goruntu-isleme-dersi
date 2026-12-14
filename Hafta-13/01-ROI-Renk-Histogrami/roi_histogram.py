import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Klasorler
klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-13/01-ROI-Renk-Histogrami"
)

girdi = klasor / "input/meyveler.png"
sonuc = klasor / "sonuc"
sonuc.mkdir(exist_ok=True)

# 1. Resmi oku
resim = cv2.imread(str(girdi))

if resim is None:
    raise FileNotFoundError("Resim bulunamadi!")

# OpenCV BGR okudugu icin RGB'ye cevir
rgb = cv2.cvtColor(resim, cv2.COLOR_BGR2RGB)

H, W = rgb.shape[:2]

# 2. Kirmizi elmanin orta bolgesini ROI olarak sec
# Oransal koordinatlar kullaniyoruz
x = int(W * 0.11)
y = int(H * 0.45)
roi_w = int(W * 0.20)
roi_h = int(H * 0.26)

roi = rgb[y:y + roi_h, x:x + roi_w]

if roi.size == 0:
    raise ValueError("ROI bos!")

print("Resim boyutu:", W, "x", H)
print("ROI baslangici:", x, y)
print("ROI boyutu:", roi_w, "x", roi_h)

# 3. ROI'yi resimde isaretle
isaretli = rgb.copy()

cv2.rectangle(
    isaretli,
    (x, y),
    (x + roi_w, y + roi_h),
    (0, 255, 0),
    5
)

# Resimleri kaydet
cv2.imwrite(
    str(sonuc / "roi_isaretli.png"),
    cv2.cvtColor(isaretli, cv2.COLOR_RGB2BGR)
)

cv2.imwrite(
    str(sonuc / "roi_kesiti.png"),
    cv2.cvtColor(roi, cv2.COLOR_RGB2BGR)
)

# Orijinal ve ROI'yi yan yana goster
fig, axs = plt.subplots(1, 2, figsize=(14, 6))

axs[0].imshow(isaretli)
axs[0].set_title("Orijinal Resim - ROI Isaretli")
axs[0].axis("off")

axs[1].imshow(roi)
axs[1].set_title("Secilen ROI - Kirmizi Elma")
axs[1].axis("off")

plt.tight_layout()
plt.savefig(sonuc / "roi_secimi.png", dpi=150)
plt.show()
plt.close()


# 4. RGB histogramlarini hesapla
# Her kanalda 16 bin kullaniliyor
bin_sayisi = 16

kanallar = ["R", "G", "B"]
renkler = ["red", "green", "blue"]

histogramlar = []

for i in range(3):

    hist = cv2.calcHist(
        [roi],
        [i],
        None,
        [bin_sayisi],
        [0, 256]
    )

    hist = hist.flatten()

    # Histogrami normalize et
    hist = hist / hist.sum()

    histogramlar.append(hist)

    print(
        f"{kanallar[i]} histogram toplami:",
        round(float(hist.sum()), 4)
    )


# 5. RGB histogramlarini goster
fig, axs = plt.subplots(1, 3, figsize=(15, 4))

for i in range(3):

    axs[i].bar(
        range(bin_sayisi),
        histogramlar[i],
        color=renkler[i]
    )

    axs[i].set_title(f"{kanallar[i]} Kanali Histogrami")
    axs[i].set_xlabel("Renk araligi (bin)")
    axs[i].set_ylabel("Normalize frekans")
    axs[i].set_xticks(range(0, 16, 2))
    axs[i].grid(alpha=0.2)

plt.tight_layout()
plt.savefig(sonuc / "rgb_histogramlari.png", dpi=150)
plt.show()
plt.close()


# 6. Histogramlari tek boyutlu vektore donustur
oznitelik_vektoru = np.concatenate(histogramlar)

print("\nOZNITELIK VEKTORU")
print("Vektor boyutu:", oznitelik_vektoru.shape)
print("Toplam oznitelik:", len(oznitelik_vektoru))

print(
    np.array2string(
        oznitelik_vektoru,
        precision=4,
        separator=", "
    )
)


# 7. Oznitelik vektorunu grafikle goster
plt.figure(figsize=(15, 5))

renk_listesi = (
    ["red"] * 16
    + ["green"] * 16
    + ["blue"] * 16
)

plt.bar(
    range(48),
    oznitelik_vektoru,
    color=renk_listesi
)

plt.axvline(15.5, color="black", linestyle="--")
plt.axvline(31.5, color="black", linestyle="--")

plt.xticks(range(0, 48, 2))
plt.xlabel("Oznitelik indeksi")
plt.ylabel("Normalize histogram degeri")
plt.title("ROI Renk Histogramindan Elde Edilen 48 Boyutlu Vektor")
plt.grid(alpha=0.2)

plt.tight_layout()
plt.savefig(
    sonuc / "oznitelik_vektoru.png",
    dpi=150
)
plt.show()
plt.close()


# 8. Oznitelik vektorunu CSV olarak kaydet
satirlar = []

for i, deger in enumerate(oznitelik_vektoru):

    kanal = kanallar[i // 16]
    bin_no = i % 16

    satirlar.append({
        "Oznitelik_No": i + 1,
        "Kanal": kanal,
        "Bin": bin_no,
        "Renk_Araligi": f"{bin_no * 16}-{bin_no * 16 + 15}",
        "Deger": float(deger)
    })

tablo = pd.DataFrame(satirlar)

tablo.to_csv(
    sonuc / "oznitelik_vektoru.csv",
    index=False,
    encoding="utf-8-sig"
)

# NumPy vektoru olarak da kaydet
np.save(
    sonuc / "oznitelik_vektoru.npy",
    oznitelik_vektoru
)

print("\nIlk 10 oznitelik:")
print(tablo.head(10).to_string(index=False))

print("\nTum sonuc dosyalari kaydedildi.")
