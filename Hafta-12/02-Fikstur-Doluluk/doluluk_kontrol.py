import cv2
import json
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/02-Fikstur-Doluluk"
)

girdi = klasor / "input"
cikti = klasor / "sonuc"
cikti.mkdir(exist_ok=True)

# Sablonu gri oku
sablon = cv2.imread(
    str(girdi / "sablon_parca.png"),
    cv2.IMREAD_GRAYSCALE
)

if sablon is None:
    raise FileNotFoundError("Sablon bulunamadi.")

sh, sw = sablon.shape


# Metinleri karsilastirmak icin Turkce karakterleri sadelestir
def sade(metin):
    metin = str(metin).lower()
    for a, b in [
        ("ı", "i"), ("ğ", "g"), ("ü", "u"),
        ("ş", "s"), ("ö", "o"), ("ç", "c")
    ]:
        metin = metin.replace(a, b)
    return metin


# Hocanin JSON etiketini dort siniftan birine donustur
def gercekSinif(cep):
    durum = sade(cep.get("durum", ""))

    if "bos" in durum:
        return "bos"

    kusur = cep.get("kusur", cep.get("kusur_tipi", None))
    kusur_var = (
        cep.get("kusurlu", False) is True
        or (
            kusur is not None
            and sade(kusur) not in [
                "", "yok", "none", "false", "0", "normal"
            ]
        )
    )

    if "kusur" in durum or "bozuk" in durum or kusur_var:
        return "kusurlu"

    aci = cep.get("aci_derece", cep.get("aci", 0))
    try:
        donus = abs(float(aci)) % 360
    except (TypeError, ValueError):
        donus = 0

    if (
        "ters" in durum or "egik" in durum
        or "donuk" in durum or "donuk" in sade(cep.get("yon", ""))
        or donus != 0
        or cep.get("dogru_yonlu") is False
    ):
        return "ters/egik"

    if "dolu" in durum or "dogru" in durum:
        return "dogru"

    return "bilinmiyor"


# TM_CCOEFF_NORMED + esik + NMSBoxes
def parcaBul(gri, esik):
    harita = cv2.matchTemplate(
        gri, sablon, cv2.TM_CCOEFF_NORMED
    )

    # Yerel maksimumlari sec
    genisletilmis = cv2.dilate(
        harita, np.ones((9, 9), dtype=np.uint8)
    )

    maske = (
        (harita >= esik)
        & (harita >= genisletilmis - 0.000001)
    )

    ys, xs = np.where(maske)

    adaylar = [
        (int(x), int(y), float(harita[y, x]))
        for y, x in zip(ys, xs)
    ]

    adaylar.sort(key=lambda a: a[2], reverse=True)
    adaylar = adaylar[:3000]

    if not adaylar:
        return [], harita

    kutular = []
    skorlar = []

    for x, y, skor in adaylar:
        kutular.append([x, y, sw, sh])
        skorlar.append(skor)

    # Ust uste gelen eslesmeleri ele
    indeksler = cv2.dnn.NMSBoxes(
        kutular,
        skorlar,
        score_threshold=float(esik) - 0.000001,
        nms_threshold=0.30
    )

    bulunan = []

    for i in np.asarray(indeksler).reshape(-1):
        x, y, w, h = kutular[int(i)]

        bulunan.append({
            "x": x,
            "y": y,
            "merkez_x": x + w / 2,
            "merkez_y": y + h / 2,
            "skor": skorlar[int(i)]
        })

    return bulunan, harita


# Bir eslesme bu cebin merkezine yakin mi?
def cepEslesmesi(cep, bulunan, tolerans=20):
    cx, cy = cep["merkez_xy"]

    yakinlar = [
        b for b in bulunan
        if math.hypot(
            b["merkez_x"] - cx,
            b["merkez_y"] - cy
        ) <= tolerans
    ]

    if not yakinlar:
        return None

    return max(yakinlar, key=lambda b: b["skor"])


# Sablonu belirli bir acida dondur
def sablonDondur(aci):
    matris = cv2.getRotationMatrix2D(
        (sw / 2, sh / 2), aci, 1
    )

    return cv2.warpAffine(
        sablon,
        matris,
        (sw, sh),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE
    )


# 15 derecelik kaba taramaya ek olarak, kucuk egilmeler de tespit edilsin.
# Ozellikle 4-12 derece arasindaki egimler eski 15 derece adimi ile kacabiliyordu.
# Yerel skor, sadece goruntuden hesaplanir; JSON cevap etiketleri kullanilmaz.
test_acilari = sorted(set(
    list(range(15, 360, 15))
    + [2, 4, 6, 8, 10, 12, 348, 350, 352, 354, 356, 358]
))
aci_sablonlari = [(aci, sablonDondur(aci)) for aci in test_acilari]


# Bir cebin yakin cevresinde en iyi eslesme skoru
def yerelSkor(gri, merkez, kalip):
    cx, cy = merkez
    y0 = max(0, round(cy - sh / 2) - 8)
    x0 = max(0, round(cx - sw / 2) - 8)

    y1 = min(gri.shape[0], y0 + sh + 16)
    x1 = min(gri.shape[1], x0 + sw + 16)

    bolge = gri[y0:y1, x0:x1]

    if bolge.shape[0] < sh or bolge.shape[1] < sw:
        return -1.0

    sonuc = cv2.matchTemplate(
        bolge, kalip, cv2.TM_CCOEFF_NORMED
    )

    return float(sonuc.max())


# Cep merkezinin ortalama parlakligi
def merkezParlaklik(gri, merkez):
    cx, cy = map(int, merkez)

    bolge = gri[
        max(0, cy - 18):cy + 18,
        max(0, cx - 18):cx + 18
    ]

    return float(bolge.mean())


# Her fikstur icin otomatik siniflandirma
def cepleriSiniflandir(gri, cepler, bulunan08):
    parlakliklar = np.array(
        [
            merkezParlaklik(gri, c["merkez_xy"])
            for c in cepler
        ],
        dtype=np.float32
    )

    # Bos cepler genellikle daha koyu
    # Ortalama parlakliklari iki gruba ayir
    veriler = parlakliklar.reshape(-1, 1)

    _, etiketler, merkezler = cv2.kmeans(
        veriler,
        2,
        None,
        (
            cv2.TERM_CRITERIA_EPS
            + cv2.TERM_CRITERIA_MAX_ITER,
            30,
            0.1
        ),
        10,
        cv2.KMEANS_PP_CENTERS
    )

    koyu_grup = int(np.argmin(merkezler.flatten()))
    grup_farki = float(np.ptp(merkezler.flatten()))

    sonuc = []

    for i, cep in enumerate(cepler):
        merkez = cep["merkez_xy"]

        normal_skor = yerelSkor(
            gri, merkez, sablon
        )

        en_iyi_aci = 0
        donuk_skor = -1.0

        for aci, donuk_sablon in aci_sablonlari:
            skor = yerelSkor(
                gri, merkez, donuk_sablon
            )

            if skor > donuk_skor:
                donuk_skor = skor
                en_iyi_aci = aci

        # Koyu gorunen cepleri ayir
        koyu = (
            grup_farki >= 15
            and int(etiketler[i, 0]) == koyu_grup
        )

        nms_eslesmesi = cepEslesmesi(
            cep, bulunan08
        )

        # Dort durum icin ilk tahminler
        if (
            koyu
            and normal_skor < 0.80
            and donuk_skor < 0.86
        ):
            tahmin = "bos"

        elif (
            # 6 derece gibi kucuk donmelerde 0.07 skorluk iyilesme
            # gerektirmek fazla kati olabilir. Rotasyonun gercekten
            # daha iyi aciklamasi icin minimum skor ve marj korundu.
            donuk_skor >= 0.84
            and donuk_skor > normal_skor + 0.025
            and min(en_iyi_aci, 360 - en_iyi_aci) >= 4
        ):
            tahmin = "ters/egik"

        elif (
            nms_eslesmesi is not None
            or normal_skor >= 0.84
        ):
            tahmin = "dogru"

        else:
            tahmin = "kusurlu"

        sonuc.append({
            "Satir": cep["satir"],
            "Sutun": cep["sutun"],
            "Merkez_X": merkez[0],
            "Merkez_Y": merkez[1],
            "Tahmin": tahmin,
            "Normal_Skor": round(normal_skor, 4),
            "Donuk_Skor": round(donuk_skor, 4),
            "En_Iyi_Aci": en_iyi_aci,
            "Parlaklik": round(float(parlakliklar[i]), 1)
        })

    return pd.DataFrame(sonuc)


# Fikstur uzerine NMS kutularini ciz
def tespitGorseli(resim, bulunan):
    sonuc = resim.copy()

    for b in bulunan:
        x = int(b["x"])
        y = int(b["y"])

        cv2.rectangle(
            sonuc,
            (x, y),
            (x + sw, y + sh),
            (0, 255, 0), 2
        )

    return sonuc


# Dort sinifin renkli gorseli
def sinifGorseli(resim, tablo):
    sonuc = resim.copy()

    renkler = {
        "dogru": (0, 180, 0),
        "bos": (255, 0, 0),
        "ters/egik": (0, 170, 255),
        "kusurlu": (0, 0, 255)
    }

    kisaltmalar = {
        "dogru": "D",
        "bos": "B",
        "ters/egik": "T",
        "kusurlu": "K"
    }

    for _, satir in tablo.iterrows():
        x = int(satir["Merkez_X"])
        y = int(satir["Merkez_Y"])
        sinif = satir["Tahmin"]

        renk = renkler[sinif]

        cv2.rectangle(
            sonuc,
            (x - sw // 2, y - sh // 2),
            (x + sw // 2, y + sh // 2),
            renk, 2
        )

        cv2.putText(
            sonuc,
            kisaltmalar[sinif],
            (x - 10, y - sh // 2 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55, renk, 2
        )

    return sonuc


# Basarimi hesapla ve iki esigi karsilastir
def esikDegerlendir(cepler, bulunan):
    dogru_bulunan = 0
    diger_bulunan = 0
    kacirilan = 0

    for cep in cepler:
        gercek = gercekSinif(cep)
        var_mi = cepEslesmesi(cep, bulunan) is not None

        if gercek == "dogru":
            if var_mi:
                dogru_bulunan += 1
            else:
                kacirilan += 1
        elif var_mi:
            diger_bulunan += 1

    return {
        "NMS_Kutu": len(bulunan),
        "Dogru_Parca_Tespiti": dogru_bulunan,
        "Dogru_Parca_Kacirildi": kacirilan,
        "Diger_Duruma_Eslesme": diger_bulunan
    }


ozet = []
tum_tablolar = []

for ad in ["A", "B"]:

    # Ana resim ve dogru cevap
    resim = cv2.imread(
        str(girdi / f"fikstur_{ad}.png")
    )

    gri = cv2.cvtColor(
        resim, cv2.COLOR_BGR2GRAY
    )

    with open(
        girdi / f"fikstur_{ad}_dogru_cevap.json",
        encoding="utf-8-sig"
    ) as f:
        cevap = json.load(f)

    cepler = cevap["cepler"]

    bulunan08 = None

    # Her iki esik degeriyle NMS
    for esik in [0.6, 0.8]:
        bulunan, skor_haritasi = parcaBul(
            gri, esik
        )

        if esik == 0.8:
            bulunan08 = bulunan

        gorsel = tespitGorseli(
            resim, bulunan
        )

        cv2.imwrite(
            str(cikti / f"fikstur_{ad}_NMS_{esik:.1f}.png"),
            gorsel
        )

        olcum = esikDegerlendir(
            cepler, bulunan
        )

        ozet.append({
            "Fikstur": ad,
            "Esik": esik,
            **olcum
        })

        print(
            f"Fikstur {ad}, esik {esik}: "
            f"{len(bulunan)} NMS kutusu"
        )

    # Dort sinifli tahmin
    tablo = cepleriSiniflandir(
        gri, cepler, bulunan08
    )

    # JSON gercek durumlariyla karsilastir
    gercekler = [
        gercekSinif(c)
        for c in cepler
    ]

    tablo["Gercek"] = gercekler

    tablo["Basarili"] = (
        tablo["Tahmin"] == tablo["Gercek"]
    )

    tablo.to_csv(
        cikti / f"fikstur_{ad}_cep_raporu.csv",
        index=False,
        encoding="utf-8-sig"
    )

    tum_tablolar.append(
        tablo.assign(Fikstur=ad)
    )

    gorsel = sinifGorseli(
        resim, tablo
    )

    cv2.imwrite(
        str(cikti / f"fikstur_{ad}_siniflandirma.png"),
        gorsel
    )

    dogru = int(tablo["Basarili"].sum())

    print(
        f"Fikstur {ad}: "
        f"{dogru}/{len(tablo)} cep dogru siniflandirildi."
    )


# NMS esik karsilastirma tablosu
esik_tablosu = pd.DataFrame(ozet)

esik_tablosu.to_csv(
    cikti / "esik_karsilastirma.csv",
    index=False,
    encoding="utf-8-sig"
)

# Iki fiksturun birlesik raporu
genel = pd.concat(
    tum_tablolar,
    ignore_index=True
)

genel.to_csv(
    cikti / "tum_cepler_raporu.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nESIK KARSILASTIRMASI:")
print(esik_tablosu.to_string(index=False))

print("\nSINIFLANDIRMA BASARISI:")
print(
    genel.groupby("Fikstur")["Basarili"]
    .agg(["sum", "count"])
)

print("\nTum dosyalar kaydedildi.")
