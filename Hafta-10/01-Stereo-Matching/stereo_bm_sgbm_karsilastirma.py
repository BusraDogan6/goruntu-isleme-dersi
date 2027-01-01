"""Hafta 10 / Görev 1: OpenCV StereoBM ve StereoSGBM karşılaştırması.
Middlebury Tsukuba'nın rektifiye edilmiş 1 ve 3 görüntüleri (sol.png, sag.png).
Çalıştırma: python stereo_bm_sgbm_karsilastirma.py
"""
from pathlib import Path
from time import perf_counter
import csv
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK=Path(__file__).resolve().parent
sol=cv2.imread(str(KOK/"input/sol.png"),cv2.IMREAD_GRAYSCALE)
sag=cv2.imread(str(KOK/"input/sag.png"),cv2.IMREAD_GRAYSCALE)
if sol is None or sag is None:
    raise FileNotFoundError("input/sol.png ve input/sag.png bulunmalidir.")
if sol.shape!=sag.shape:
    raise ValueError("Rektifiye stereo goruntuler ayni boyutta olmali; rastgele resize yapilmaz.")
if sol.shape[1] < 112 or sol.shape[0] < 32:
    raise ValueError("Goruntuler 96 disparity araligi icin cok kucuk.")
num_disp=96
bm=cv2.StereoBM_create(numDisparities=num_disp,blockSize=15)
sgbm=cv2.StereoSGBM_create(
    minDisparity=0,numDisparities=num_disp,blockSize=5,
    P1=8*1*5*5,P2=32*1*5*5,
    disp12MaxDiff=1,uniquenessRatio=10,
    speckleWindowSize=100,speckleRange=2,
    mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

def olc(algoritma):
    # OpenCV disparity 16 kat olcekli, CV_16S sonuc verir.
    a=perf_counter()
    ham=algoritma.compute(sol,sag)
    ms=(perf_counter()-a)*1000
    disparity=ham.astype(np.float32)/16.0
    gecerli=np.isfinite(disparity)&(disparity>0)
    return disparity,gecerli,ms

def renklendir(d,g):
    c=np.zeros(d.shape,np.uint8)
    # Iki gorselde ortak olcek: d=0..96, boylece renkler karsilastirilabilir.
    c[g]=np.clip(d[g]*255/num_disp,0,255).astype(np.uint8)
    renk=cv2.applyColorMap(c,cv2.COLORMAP_JET)
    renk[~g]=0
    return renk

tablolar=[]
haritalar={}
for ad,alg in (("StereoBM",bm),("StereoSGBM",sgbm)):
    disparity,gecerli,sure=olc(alg)
    haritalar[ad]=(disparity,gecerli)
    renk=renklendir(disparity,gecerli)
    cv2.imwrite(str(KOK/f"{ad}_disparity.png"),renk)
    np.save(KOK/f"{ad}_disparity.npy",disparity)
    medyan=float(np.median(disparity[gecerli])) if np.any(gecerli) else float("nan")
    tablolar.append([ad,round(sure,4),round(100*gecerli.mean(),2),round(medyan,3)])
    print(f"{ad}: {sure:.3f} ms | gecerli: %{100*gecerli.mean():.2f} | medyan disparity: {medyan:.2f}")

with (KOK/"bm_sgbm_olcum.csv").open("w",newline="",encoding="utf-8-sig") as f:
    y=csv.writer(f)
    y.writerow(["yontem","calisma_ms","gecerli_piksel_yuzde","medyan_disparity_piksel"])
    y.writerows(tablolar)

fig,ax=plt.subplots(1,3,figsize=(15,5))
ax[0].imshow(sol,cmap="gray")
ax[0].set_title("Sol (rektifiye)")
for i,ad in enumerate(("StereoBM","StereoSGBM"),1):
    d,g=haritalar[ad]
    ax[i].imshow(cv2.cvtColor(renklendir(d,g),cv2.COLOR_BGR2RGB))
    ax[i].set_title(f"{ad} | {next(row[1] for row in tablolar if row[0]==ad):.1f} ms")
for a in ax:a.axis("off")
fig.suptitle("Sabit renk olcegi: sicak renk = daha buyuk pozitif disparity; siyah = gecersiz")
fig.tight_layout()
fig.savefig(KOK/"stereo_bm_sgbm_karsilastirma.png",dpi=160)
plt.close(fig)
with (KOK/"derinlik_yorumu.txt").open("w",encoding="utf-8") as f:
    f.write(
        "Stereo BM ve SGBM rektifiye sol/sag goruntulerin yatay piksel kaymasini (disparity) verir.\n"
        "Bu raporda sifira yakin gecerli kayma daha uzak; buyuk pozitif kayma daha yakin kabul edilir.\n"
        "Renkler fiziksel metre degeri DEGILDIR: her iki yonteme de ayni 0..96 kayma olcegi uygulanmistir.\n"
        "Kameralar kalibre edilmis ve odak f (piksel) ile iki kamera arasi B (metre) biliniyorsa Z=f*B/d kullanilir.\n"
        "Kalibrasyon, gercek odak/merkezler ve distorsiyon bilgisi olmadan gercek metrik derinlik bulunamaz.\n"
        "Yanlis eslesme, gorunmeyen bolge, dusuk doku ve kenarlar hatali disparity uretir.\n"
        "Bu kod sureyi algoritmanin compute cagrisi cevresinde olcer; diske kaydetme dahil degildir.\n"
    )
print("Sonuclar olusturuldu. Not: Calisma suresi ve piksel olcumleri cihazda yeniden uretilmelidir.")
