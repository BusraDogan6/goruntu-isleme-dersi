import cv2
import numpy as np
import math
import csv
import json
import shutil
import subprocess
from pathlib import Path

klasor = Path(
    "/content/goruntu-isleme-dersi/Hafta-12/04-Konveyor-Sayim"
)

girdi = klasor / "input"
sonuc = klasor / "sonuc"
sonuc.mkdir(exist_ok=True)

CIZGI_X = 480

# Ilk deneme esikleri
ESIKLER = {
    "kolay": 0.72,
    "zor": 0.62
}


# 1. Her karede sablona benzeyen parcalari bul
def parcalariBul(gri, sablon, esik):

    sh, sw = sablon.shape

    skor = cv2.matchTemplate(
        gri, sablon,
        cv2.TM_CCOEFF_NORMED
    )

    # Yakin maksimumlari bul
    genislemis = cv2.dilate(
        skor,
        np.ones((11, 11), dtype=np.uint8)
    )

    ys, xs = np.where(
        (skor >= esik)
        & (skor >= genislemis - 0.0000001)
    )

    adaylar = []

    for y, x in zip(ys, xs):
        adaylar.append(
            (int(x), int(y), float(skor[y, x]))
        )

    # Yuksek skorlu adaylar once
    adaylar.sort(key=lambda a: a[2], reverse=True)
    adaylar = adaylar[:600]

    if not adaylar:
        return []

    kutular = []
    skorlar = []

    for x, y, s in adaylar:
        kutular.append([x, y, sw, sh])
        skorlar.append(s)

    # Ayni parcaya ait tekrar kutularini ele
    indeksler = cv2.dnn.NMSBoxes(
        kutular,
        skorlar,
        score_threshold=max(0, esik - 0.000001),
        nms_threshold=0.25
    )

    if len(indeksler) == 0:
        return []

    bulunan = []

    for i in np.asarray(indeksler).reshape(-1):

        x, y, s = adaylar[int(i)]

        bulunan.append({
            "x": x + sw / 2,
            "y": y + sh / 2,
            "kutu": (x, y, sw, sh),
            "skor": s
        })

    return bulunan


# 2. Nesneleri kareler arasinda takip et
def takipGuncelle(
    takipler, tespitler, kare_no, fps,
    sayac, sonraki_id, gecisler
):

    eslesmeler = []

    # Eski takiplerle yeni tespitleri karsilastir
    for i, t in enumerate(takipler):

        for j, d in enumerate(tespitler):

            dx = d["x"] - t["x"]
            dy = d["y"] - t["y"]

            # Soldan saga hareket bekliyoruz
            if dx < -18:
                continue

            if abs(dy) > 48 + 5 * t["kayip"]:
                continue

            gecen_kare = t["kayip"] + 1

            tahmini_x = t["x"] + t["vx"] * gecen_kare
            tahmini_y = t["y"] + t["vy"] * gecen_kare

            mesafe = math.hypot(
                d["x"] - tahmini_x,
                1.5 * (d["y"] - tahmini_y)
            )

            if mesafe < 85 + 18 * t["kayip"]:
                eslesmeler.append((mesafe, i, j))

    # En yakin uygun eslesmeleri kullan
    eslesmeler.sort()

    atanmis_takipler = set()
    atanmis_tespitler = set()

    for mesafe, i, j in eslesmeler:

        if i in atanmis_takipler:
            continue

        if j in atanmis_tespitler:
            continue

        atanmis_takipler.add(i)
        atanmis_tespitler.add(j)

        t = takipler[i]
        d = tespitler[j]

        eski_x = t["x"]
        gecen_kare = t["kayip"] + 1

        yeni_vx = (d["x"] - t["x"]) / gecen_kare
        yeni_vy = (d["y"] - t["y"]) / gecen_kare

        t["vx"] = 0.5 * t["vx"] + 0.5 * yeni_vx
        t["vy"] = 0.5 * t["vy"] + 0.5 * yeni_vy

        t["x"] = d["x"]
        t["y"] = d["y"]
        t["kutu"] = d["kutu"]

        t["kayip"] = 0
        t["gorulme"] += 1

        # SOLDAN SAGA CIZGI GECISI
        if (
            not t["sayildi"]
            and t["soldan_girdi"]
            and t["gorulme"] >= 2
            and eski_x < CIZGI_X <= t["x"]
        ):

            sayac += 1
            t["sayildi"] = True

            gecisler.append({
                "kare": kare_no,
                "saniye": round(kare_no / fps, 3),
                "takip_id": t["id"],
                "merkez_x": round(t["x"], 1),
                "merkez_y": round(t["y"], 1)
            })

    # Bulunamayan takiplerin kayip sayisini artir
    for i, t in enumerate(takipler):

        if i not in atanmis_takipler:
            t["kayip"] += 1

    # Uzun suredir gorulmeyenleri cikar
    takipler[:] = [
        t for t in takipler
        if t["kayip"] <= 10
    ]

    # Eslesmeyen yeni nesnelere ID ver
    for j, d in enumerate(tespitler):

        if j not in atanmis_tespitler:

            takipler.append({
                "id": sonraki_id,
                "x": d["x"],
                "y": d["y"],
                "kutu": d["kutu"],
                "vx": 0.0,
                "vy": 0.0,
                "kayip": 0,
                "gorulme": 1,
                "sayildi": False,
                "soldan_girdi": d["x"] < CIZGI_X - 10
            })

            sonraki_id += 1

    return sayac, sonraki_id


# 3. Bir videoyu bastan sona isle
def videoIsle(ad, esik):

    video_yolu = girdi / f"konveyor_{ad}.mp4"

    video = cv2.VideoCapture(str(video_yolu))

    if not video.isOpened():
        raise FileNotFoundError(video_yolu)

    fps = video.get(cv2.CAP_PROP_FPS)

    if fps < 1 or fps > 240:
        fps = 25

    genislik = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
    yukseklik = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if genislik <= CIZGI_X:
        raise ValueError("x=480 cizgisi video disinda!")

    sablon = cv2.imread(
        str(girdi / "sablon_konveyor.png"),
        cv2.IMREAD_GRAYSCALE
    )

    if sablon is None:
        raise FileNotFoundError("Sablon bulunamadi!")

    if (
        sablon.shape[0] > yukseklik
        or sablon.shape[1] > genislik
    ):
        raise ValueError("Sablon video karesinden buyuk!")

    if np.std(sablon) < 1:
        raise ValueError("Sablon yeterli doku icermiyor!")

    # Ilk olarak gecici MP4 olustur
    gecici_video = Path(
        f"/content/konveyor_{ad}_gecici.mp4"
    )

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    yazar = cv2.VideoWriter(
        str(gecici_video),
        fourcc,
        fps,
        (genislik, yukseklik)
    )

    if not yazar.isOpened():
        raise RuntimeError("Video kayit dosyasi acilamadi!")

    takipler = []
    gecisler = []

    sayac = 0
    sonraki_id = 1
    kare_no = 0

    print(f"\n{ad.upper()} VIDEO ISLENIYOR")

    while True:

        ok, kare = video.read()

        if not ok:
            break

        gri = cv2.cvtColor(
            kare,
            cv2.COLOR_BGR2GRAY
        )

        tespitler = parcalariBul(
            gri, sablon, esik
        )

        sayac, sonraki_id = takipGuncelle(
            takipler,
            tespitler,
            kare_no,
            fps,
            sayac,
            sonraki_id,
            gecisler
        )

        # Kirmizi sayim cizgisi
        cv2.line(
            kare,
            (CIZGI_X, 0),
            (CIZGI_X, yukseklik - 1),
            (0, 0, 255),
            2
        )

        # Takip edilen parcalari isaretle
        for t in takipler:

            if t["kayip"] != 0:
                continue

            x, y, w, h = t["kutu"]

            # Sayilan parca yesil
            # Henuz sayilmayan parca sari
            renk = (
                (0, 255, 0)
                if t["sayildi"]
                else (0, 255, 255)
            )

            cv2.rectangle(
                kare,
                (x, y),
                (x + w, y + h),
                renk,
                2
            )

            cv2.putText(
                kare,
                f"ID {t['id']}",
                (x, max(15, y - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                renk,
                2
            )

        # Sayaci video uzerinde goster
        cv2.rectangle(
            kare, (5, 5), (310, 48),
            (25, 25, 25), -1
        )

        cv2.putText(
            kare,
            f"SAYAC: {sayac}  ESIK: {esik:.2f}",
            (12, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 255),
            2
        )

        yazar.write(kare)

        kare_no += 1

        if kare_no % 100 == 0:
            print(
                f"Kare: {kare_no} | Sayac: {sayac}"
            )

    video.release()
    yazar.release()

    # Chrome/Colab icin H264 MP4'e donustur
    cikti_video = sonuc / f"konveyor_{ad}_sayimli.mp4"

    if shutil.which("ffmpeg"):

        komut = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(gecici_video),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "27",
            "-pix_fmt", "yuv420p",
            str(cikti_video)
        ]

        islem = subprocess.run(
            komut, capture_output=True, text=True
        )

        if islem.returncode != 0:
            print("H264 cevrimi yapilamadi:", islem.stderr)
            shutil.copy2(gecici_video, cikti_video)

    else:
        shutil.copy2(gecici_video, cikti_video)

    gecici_video.unlink(missing_ok=True)

    # Cizgi gecislerini CSV'ye kaydet
    with open(
        sonuc / f"konveyor_{ad}_gecisler.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as dosya:

        alanlar = [
            "kare", "saniye", "takip_id",
            "merkez_x", "merkez_y"
        ]

        yazici = csv.DictWriter(
            dosya,
            fieldnames=alanlar
        )

        yazici.writeheader()
        yazici.writerows(gecisler)

    print(f"\n{ad.upper()} TAMAMLANDI")
    print("Sayilan parca:", sayac)
    print("Islenen kare:", kare_no)
    print("Video:", cikti_video)

    return {
        "Video": ad,
        "Esik": esik,
        "Kare_Sayisi": kare_no,
        "Tahmin": sayac,
        "Video_Dosyasi": cikti_video.name
    }


# 4. Her iki videoyu isle
if __name__ == "__main__":

    import pandas as pd

    kayitlar = []

    for ad in ["kolay", "zor"]:
        kayitlar.append(
            videoIsle(ad, ESIKLER[ad])
        )

    tablo = pd.DataFrame(kayitlar)

    tablo.to_csv(
        sonuc / "sayim_sonuclari.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nGENEL SONUC:")
    print(tablo.to_string(index=False))
