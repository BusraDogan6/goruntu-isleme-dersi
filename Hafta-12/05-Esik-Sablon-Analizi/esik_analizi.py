import cv2
import json
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/05-Esik-Sablon-Analizi"
)

girdi = klasor / "input"
sonuc = klasor / "sonuc"
sonuc.mkdir(exist_ok=True)

# 4. gorevde yazdigimiz fonksiyonlari kullaniyoruz
sys.path.insert(
    0,
    str(klasor.parent / "04-Konveyor-Sayim")
)

from konveyor_sayim import parcalariBul, takipGuncelle

# Deneyecegimiz dokuz esik
esikler = [round(float(e), 2) for e in np.arange(0.5, 0.901, 0.05)]

# Iki farkli sablonu oku
sablon_video = cv2.imread(
    str(girdi / "sablon_konveyor.png"),
    cv2.IMREAD_GRAYSCALE
)

sablon_fikstur = cv2.imread(
    str(girdi / "sablon_parca.png"),
    cv2.IMREAD_GRAYSCALE
)

if sablon_video is None or sablon_fikstur is None:
    raise FileNotFoundError("Sablonlardan biri bulunamadi!")

# Hocanin cevaplari
with open(
    girdi / "konveyor_zor_dogru_cevap.json",
    encoding="utf-8-sig"
) as f:
    cevap = json.load(f)

gercek_gecisler = cevap["gecisler"]

# Her esik icin ayri takip listesi ve sayac
durumlar = {}

for esik in esikler:
    durumlar[esik] = {
        "takipler": [],
        "sayac": 0,
        "sonraki_id": 1,
        "gecisler": []
    }


# Iki sablonun en iyi eslesme skorunu bul
def enIyiSkor(gri, sablon):
    harita = cv2.matchTemplate(
        gri,
        sablon,
        cv2.TM_CCOEFF_NORMED
    )

    _, skor, _, konum = cv2.minMaxLoc(harita)

    return float(skor), konum


# Tahmin gecislerini JSON ile eslestir
# Tolerans: 8 kare
def gecisDogrula(tahminler, gercekler):

    adaylar = []

    for i, tahmin in enumerate(tahminler):
        for j, gercek in enumerate(gercekler):

            fark = abs(
                int(tahmin["kare"]) - int(gercek["kare"])
            )

            if fark <= 8:
                adaylar.append((fark, i, j))

    adaylar.sort()

    eslesen_tahmin = set()
    eslesen_gercek = set()

    tur_sayilari = {
        "hedef": 0,
        "square": 0,
        "hex": 0
    }

    for fark, i, j in adaylar:

        if i in eslesen_tahmin or j in eslesen_gercek:
            continue

        eslesen_tahmin.add(i)
        eslesen_gercek.add(j)

        tur = gercekler[j]["tur"]

        if tur in tur_sayilari:
            tur_sayilari[tur] += 1

    toplam_hedef = sum(
        g["tur"] == "hedef"
        for g in gercekler
    )

    return {
        "Hedef_Dogru": tur_sayilari["hedef"],
        "Kare_Pul_Yanlis": tur_sayilari["square"],
        "Somun_Yanlis": tur_sayilari["hex"],
        "Hedef_Kacirilan": toplam_hedef - tur_sayilari["hedef"],
        "Eslesmeyen_Fazla": len(tahminler) - len(eslesen_tahmin)
    }


# Zor videoyu oku
video = cv2.VideoCapture(
    str(girdi / "konveyor_zor.mp4")
)

if not video.isOpened():
    raise FileNotFoundError("Zor video acilamadi!")

fps = video.get(cv2.CAP_PROP_FPS)

if fps <= 0:
    fps = 30

kare_no = 0

sablon_testleri = []
ornek_kare = None
ornek_skorlar = None

# Tum videoyu bir kez isle
while True:

    ok, kare = video.read()

    if not ok:
        break

    gri = cv2.cvtColor(
        kare,
        cv2.COLOR_BGR2GRAY
    )

    # Bir kere, en dusuk esikle parcalari bul
    adaylar = parcalariBul(
        gri,
        sablon_video,
        0.50
    )

    # Ayni karede dokuz farkli esik icin takip
    for esik in esikler:

        uygunlar = [
            parca for parca in adaylar
            if parca["skor"] >= esik
        ]

        d = durumlar[esik]

        d["sayac"], d["sonraki_id"] = takipGuncelle(
            d["takipler"],
            uygunlar,
            kare_no,
            fps,
            d["sayac"],
            d["sonraki_id"],
            d["gecisler"]
        )

    # Fikstur sablonunu da videoda test et
    # 30 karede bir ve onemli gecis anlarinda
    if kare_no % 30 == 0 or kare_no in [
        113, 125, 209, 333, 455, 549
    ]:

        video_skor, video_konum = enIyiSkor(
            gri, sablon_video
        )

        fikstur_skor, fikstur_konum = enIyiSkor(
            gri, sablon_fikstur
        )

        sablon_testleri.append({
            "Kare": kare_no,
            "Video_Sablon_Skor": video_skor,
            "Fikstur_Sablon_Skor": fikstur_skor,
            "Video_X": video_konum[0],
            "Video_Y": video_konum[1],
            "Fikstur_X": fikstur_konum[0],
            "Fikstur_Y": fikstur_konum[1]
        })

        if kare_no == 209:
            ornek_kare = kare.copy()
            ornek_skorlar = (
                video_skor, video_konum,
                fikstur_skor, fikstur_konum
            )

    kare_no += 1

    if kare_no % 100 == 0:
        print("Islenen kare:", kare_no)

video.release()


# Dokuz esigin sonuclarini dogrula
satirlar = []

for esik in esikler:

    d = durumlar[esik]

    kontrol = gecisDogrula(
        d["gecisler"],
        gercek_gecisler
    )

    satirlar.append({
        "Esik": esik,
        "Toplam_Sayim": d["sayac"],
        **kontrol
    })

    # Her esigin gecislerini ayri kaydet
    pd.DataFrame(
        d["gecisler"],
        columns=[
            "kare", "saniye", "takip_id",
            "merkez_x", "merkez_y"
        ]
    ).to_csv(
        sonuc / f"gecisler_{esik:.2f}.csv",
        index=False
    )


tablo = pd.DataFrame(satirlar)

tablo["Yanlis_Toplam"] = (
    tablo["Kare_Pul_Yanlis"]
    + tablo["Somun_Yanlis"]
    + tablo["Eslesmeyen_Fazla"]
)

tablo.to_csv(
    sonuc / "esik_analizi.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(sablon_testleri).to_csv(
    sonuc / "sablon_video_testleri.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nESIK ANALIZI")
print(tablo.to_string(index=False))


# Esik grafigi
plt.figure(figsize=(12, 6))

plt.plot(
    tablo["Esik"],
    tablo["Hedef_Dogru"],
    "o-",
    label="Dogru bulunan hedef"
)

plt.plot(
    tablo["Esik"],
    tablo["Hedef_Kacirilan"],
    "o-",
    label="Kacirilan hedef"
)

plt.plot(
    tablo["Esik"],
    tablo["Kare_Pul_Yanlis"],
    "o-",
    label="Yanlis sayilan kare pul"
)

plt.plot(
    tablo["Esik"],
    tablo["Somun_Yanlis"],
    "o-",
    label="Yanlis sayilan somun"
)

plt.axhline(
    cevap["cizgiyi_gecen_hedef_parca"],
    linestyle="--",
    linewidth=1,
    label="Gercek hedef sayisi"
)

plt.xlabel("Esik degeri")
plt.ylabel("Parca sayisi")
plt.title("Konveyor Zor - Esik Analizi")
plt.xticks(esikler, rotation=45)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    sonuc / "esik_analizi_grafigi.png",
    dpi=150
)

plt.show()


# Hangi esikte hedef kacirmaya basliyoruz?
kacirilan = tablo[
    tablo["Hedef_Kacirilan"] > 0
]

if not kacirilan.empty:
    ilk_esik = float(kacirilan["Esik"].min())

    print(
        "\nHedeflerin kacirildigi ilk test esigi:",
        f"{ilk_esik:.2f}"
    )
else:
    print("\nBu aralikta hedef kacirilmadi.")


# Yanlis eslesmelerin goruldugu en yuksek esik
for sutun, ad in [
    ("Kare_Pul_Yanlis", "Kare pul"),
    ("Somun_Yanlis", "Somun")
]:

    yanlis = tablo[tablo[sutun] > 0]

    if not yanlis.empty:
        esik = float(yanlis["Esik"].max())
        print(
            f"{ad} icin yanlis sayimin goruldugu "
            f"en yuksek test esigi: {esik:.2f}"
        )
    else:
        print(
            f"{ad}: 0.50-0.90 arasinda yanlis sayim yok."
        )


# Video sablonu ve fikstur sablonu karsilastirmasi
if ornek_kare is not None:

    vs, vp, fs, fp = ornek_skorlar

    video_isaretli = ornek_kare.copy()
    fikstur_isaretli = ornek_kare.copy()

    vh, vw = sablon_video.shape
    fh, fw = sablon_fikstur.shape

    cv2.rectangle(
        video_isaretli,
        vp,
        (vp[0] + vw, vp[1] + vh),
        (0, 255, 0),
        3
    )

    cv2.rectangle(
        fikstur_isaretli,
        fp,
        (fp[0] + fw, fp[1] + fh),
        (0, 0, 255),
        3
    )

    fig, axs = plt.subplots(2, 2, figsize=(13, 9))

    axs[0, 0].imshow(
        sablon_video, cmap="gray"
    )
    axs[0, 0].set_title("Konveyor Sablonu")

    axs[0, 1].imshow(
        sablon_fikstur, cmap="gray"
    )
    axs[0, 1].set_title("Fikstur Sablonu")

    axs[1, 0].imshow(
        cv2.cvtColor(video_isaretli, cv2.COLOR_BGR2RGB)
    )
    axs[1, 0].set_title(
        f"Konveyor Sablonu - Skor: {vs:.3f}"
    )

    axs[1, 1].imshow(
        cv2.cvtColor(fikstur_isaretli, cv2.COLOR_BGR2RGB)
    )
    axs[1, 1].set_title(
        f"Fikstur Sablonu - Skor: {fs:.3f}"
    )

    for ax in axs.flat:
        ax.axis("off")

    plt.tight_layout()

    plt.savefig(
        sonuc / "sablon_karsilastirmasi.png",
        dpi=150
    )

    plt.show()

print("\nTum analiz dosyalari kaydedildi.")
