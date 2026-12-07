import cv2
import numpy as np
import pandas as pd
import math
import subprocess
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/04-Konveyor-Sayim"
)

girdi = klasor / "input"
sonuc = klasor / "sonuc"

CIZGI = 480
PARLAKLIK_ESIGI = 125
SABLON_ESIGI = 0.62

sablon = cv2.imread(
    str(girdi / "sablon_konveyor.png"),
    cv2.IMREAD_GRAYSCALE
)

if sablon is None:
    raise FileNotFoundError("Sablon bulunamadi!")

sh, sw = sablon.shape


# Tum parcalari parlak bolge ve sablon yardimiyla bul
def parcalariBul(kare):

    gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
    H, W = gri.shape

    # Konveyor bandinin orta bolgesini incele
    ust = int(H * 0.34)
    alt = int(H * 0.68)

    bolge = gri[ust:alt, :]

    yumusak = cv2.GaussianBlur(bolge, (3, 3), 0)

    _, maske = cv2.threshold(
        yumusak,
        PARLAKLIK_ESIGI,
        255,
        cv2.THRESH_BINARY
    )

    maske = cv2.morphologyEx(
        maske,
        cv2.MORPH_CLOSE,
        np.ones((5, 5), np.uint8)
    )

    konturlar, _ = cv2.findContours(
        maske,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # Hocanin istedigi sablon eslestirme
    skor_haritasi = cv2.matchTemplate(
        gri,
        sablon,
        cv2.TM_CCOEFF_NORMED
    )

    parcalar = []

    for kontur in konturlar:

        alan = cv2.contourArea(kontur)
        x, y, w, h = cv2.boundingRect(kontur)
        y += ust

        if alan < 180:
            continue

        if not (22 <= w <= 110 and 22 <= h <= 110):
            continue

        if not (0.55 <= w / h <= 1.5):
            continue

        cx = x + w / 2
        cy = y + h / 2

        # Bu parcanin yakinindaki en iyi sablon skoru
        tx = round(cx - sw / 2)
        ty = round(cy - sh / 2)

        x0 = max(0, tx - 12)
        y0 = max(0, ty - 12)
        x1 = min(skor_haritasi.shape[1], tx + 13)
        y1 = min(skor_haritasi.shape[0], ty + 13)

        skor = -1.0

        if x1 > x0 and y1 > y0:
            skor = float(
                skor_haritasi[y0:y1, x0:x1].max()
            )

        # Seklin dis sinirini incele
        cevre = cv2.arcLength(kontur, True)

        kose_sayisi = len(
            cv2.approxPolyDP(
                kontur,
                0.035 * cevre,
                True
            )
        ) if cevre > 0 else 0

        # Deneysel siniflandirma
        if kose_sayisi >= 8 and skor >= 0.65:
            tur = "hedef"
        elif kose_sayisi <= 7:
            tur = "diger"
        elif skor >= 0.82:
            tur = "hedef"
        else:
            tur = "diger"

        parcalar.append({
            "x": float(cx),
            "y": float(cy),
            "kutu": (x, y, w, h),
            "tur": tur,
            "skor": skor,
            "kose": kose_sayisi
        })

    return parcalar


# Ana video
video = cv2.VideoCapture(
    str(girdi / "konveyor_zor.mp4")
)

if not video.isOpened():
    raise FileNotFoundError("Zor video acilamadi.")

fps = video.get(cv2.CAP_PROP_FPS)
if fps <= 0:
    fps = 30

W = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
H = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

gecici = "/content/konveyor_zor_v2_gecici.mp4"

yazar = cv2.VideoWriter(
    gecici,
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (W, H)
)

if not yazar.isOpened():
    raise RuntimeError("VideoWriter acilamadi.")

takipler = []
gecisler = []
sonraki_id = 1

hedef_sayisi = 0
diger_sayisi = 0
kare_no = 0

while True:

    ok, kare = video.read()
    if not ok:
        break

    bulunan = parcalariBul(kare)

    # Bant hizi yaklasik 6 piksel/kare
    adaylar = []

    for i, takip in enumerate(takipler):
        for j, parca in enumerate(bulunan):

            gecen = takip["kayip"] + 1

            tahmin_x = takip["x"] + 6 * gecen

            dx = abs(parca["x"] - tahmin_x)
            dy = abs(parca["y"] - takip["y"])

            if dx <= 30 + 5 * takip["kayip"] and dy <= 40:
                adaylar.append((dx + dy, i, j))

    adaylar.sort()

    kullanilan_takip = set()
    kullanilan_parca = set()

    for _, i, j in adaylar:

        if i in kullanilan_takip or j in kullanilan_parca:
            continue

        kullanilan_takip.add(i)
        kullanilan_parca.add(j)

        takip = takipler[i]
        parca = bulunan[j]

        eski_x = takip["x"]

        takip["x"] = parca["x"]
        takip["y"] = parca["y"]
        takip["kutu"] = parca["kutu"]
        takip["kayip"] = 0

        takip["oylar"].append(parca["tur"])

        # Soldan saga tek gecis
        if (
            not takip["sayildi"]
            and takip["soldan_girdi"]
            and eski_x < CIZGI <= takip["x"]
        ):

            tur = max(
                set(takip["oylar"]),
                key=takip["oylar"].count
            )

            if tur == "hedef":
                hedef_sayisi += 1
            else:
                diger_sayisi += 1

            takip["sayildi"] = True
            takip["son_tur"] = tur

            gecisler.append({
                "kare": kare_no,
                "takip_id": takip["id"],
                "tur": tur,
                "x": round(takip["x"], 1),
                "y": round(takip["y"], 1)
            })

    for i, takip in enumerate(takipler):
        if i not in kullanilan_takip:
            takip["kayip"] += 1

    takipler = [
        t for t in takipler
        if t["kayip"] <= 8
    ]

    # Yeni parcalara takip numarasi ver
    for j, parca in enumerate(bulunan):

        if j in kullanilan_parca:
            continue

        takipler.append({
            "id": sonraki_id,
            "x": parca["x"],
            "y": parca["y"],
            "kutu": parca["kutu"],
            "kayip": 0,
            "soldan_girdi": parca["x"] < CIZGI - 15,
            "sayildi": False,
            "son_tur": parca["tur"],
            "oylar": [parca["tur"]]
        })

        sonraki_id += 1

    # Cizgi
    cv2.line(
        kare,
        (CIZGI, 0),
        (CIZGI, H),
        (0, 0, 255),
        2
    )

    # Takip kutulari
    for t in takipler:

        if t["kayip"] != 0:
            continue

        x, y, w, h = t["kutu"]

        renk = (
            (0, 255, 0)
            if t["sayildi"]
            else (0, 255, 255)
        )

        cv2.rectangle(
            kare,
            (x, y),
            (x + w, y + h),
            renk, 2
        )

        cv2.putText(
            kare,
            f"ID {t['id']}",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5, renk, 2
        )

    toplam = hedef_sayisi + diger_sayisi

    cv2.rectangle(
        kare,
        (5, 5), (530, 50),
        (25, 25, 25), -1
    )

    cv2.putText(
        kare,
        f"HEDEF: {hedef_sayisi}  DIGER: {diger_sayisi}  TOPLAM: {toplam}",
        (12, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.68,
        (255, 255, 255), 2
    )

    yazar.write(kare)
    kare_no += 1

    if kare_no % 100 == 0:
        print("Kare:", kare_no, "Toplam:", toplam)

video.release()
yazar.release()

# Colab'da oynatilabilir MP4
cikti_video = sonuc / "konveyor_zor_sayimli_v2.mp4"

islem = subprocess.run(
    [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", gecici,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "27",
        "-pix_fmt", "yuv420p",
        str(cikti_video)
    ],
    capture_output=True,
    text=True
)

if islem.returncode != 0:
    raise RuntimeError(islem.stderr)

pd.DataFrame(
    gecisler,
    columns=["kare", "takip_id", "tur", "x", "y"]
).to_csv(
    sonuc / "konveyor_zor_gecisler_v2.csv",
    index=False
)

print("\nYENI SONUC")
print("Hedef:", hedef_sayisi)
print("Diger:", diger_sayisi)
print("Toplam:", hedef_sayisi + diger_sayisi)
print("Video:", cikti_video)
