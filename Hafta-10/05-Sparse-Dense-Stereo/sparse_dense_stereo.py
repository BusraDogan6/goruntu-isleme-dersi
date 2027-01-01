"""Hafta 10 / Gorev 5: kenar tabanli sparse stereo ve dense stereo karsilastirma.
Disparity ground-truth yoksa raporlanan agreement mutlak accuracy DEgILDIR.
"""
from pathlib import Path
from time import perf_counter
import csv
import numpy as np
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent
DATA=HERE.parent/"01-Stereo-Matching"/"input"
L=cv2.imread(str(DATA/"sol.png"),cv2.IMREAD_GRAYSCALE)
R=cv2.imread(str(DATA/"sag.png"),cv2.IMREAD_GRAYSCALE)
if L is None or R is None:
    raise FileNotFoundError("Hafta-10/01-Stereo-Matching/input/sol.png ve sag.png bulunmali")
if L.shape!=R.shape: raise ValueError("Rektifiye iki goruntu ayni boyutta olmali")
if L.shape[1]>384:
    w=384; h=round(L.shape[0]*w/L.shape[1])
    L=cv2.resize(L,(w,h),interpolation=cv2.INTER_AREA)
    R=cv2.resize(R,(w,h),interpolation=cv2.INTER_AREA)
H,W=L.shape
D=64; block=7; rad=block//2
if W<=D+block or H<block+2: raise ValueError("Goruntu cok kucuk")
edgesL=cv2.Canny(L,75,150)
edgesR=cv2.Canny(R,75,150)
ys,xs=np.where(edgesL>0)
sparse=np.full((H,W),np.nan,dtype=np.float32)
start=perf_counter()
for y,x in zip(ys,xs):
    if y<rad or y>=H-rad or x<rad+1 or x>=W-rad: continue
    left=L[y-rad:y+rad+1,x-rad:x+rad+1].astype(np.int16)
    best=None
    for d in range(min(D,x-rad+1)):
        xr=x-d
        if edgesR[y,xr]==0: continue
        right=R[y-rad:y+rad+1,xr-rad:xr+rad+1].astype(np.int16)
        cost=int(np.abs(left-right).sum())
        if best is None or cost<best[0]:best=(cost,d)
    if best is not None:sparse[y,x]=float(best[1])
sparse_ms=(perf_counter()-start)*1000
sgbm=cv2.StereoSGBM_create(
    minDisparity=0,numDisparities=D,blockSize=block,
    P1=8*block*block,P2=32*block*block,
    uniquenessRatio=10,speckleWindowSize=50,speckleRange=1,
    disp12MaxDiff=1,mode=cv2.STEREO_SGBM_MODE_SGBM)
start=perf_counter()
dense=sgbm.compute(L,R).astype(np.float32)/16.0
dense_ms=(perf_counter()-start)*1000
dense[dense<=0]=np.nan
common=np.isfinite(sparse)&np.isfinite(dense)
n=int(common.sum())
median=float(np.median(np.abs(sparse[common]-dense[common]))) if n else float("nan")
within2=float(np.mean(np.abs(sparse[common]-dense[common])<=2)*100) if n else float("nan")
with (HERE/"sparse_dense_karsilastirma.csv").open("w",newline="",encoding="utf-8-sig") as f:
    writer=csv.writer(f)
    writer.writerow(["method","runtime_ms","valid_pixels","image_coverage_percent","common_edge_count","median_disparity_difference_px","within_2px_agreement_percent"])
    writer.writerow(["Canny_Sparse_Manual_SAD",round(sparse_ms,3),int(np.isfinite(sparse).sum()),round(np.isfinite(sparse).mean()*100,2),n,round(median,3),round(within2,2)])
    writer.writerow(["Dense_OpenCV_SGBM",round(dense_ms,3),int(np.isfinite(dense).sum()),round(np.isfinite(dense).mean()*100,2),n,"",""])
np.save(HERE/"sparse_disparity.npy",sparse)
np.save(HERE/"dense_disparity.npy",dense)
def colorize(a):
    valid=np.isfinite(a)
    gray=np.zeros(a.shape,np.uint8)
    gray[valid]=np.clip(a[valid]*255/D,0,255).astype(np.uint8)
    bgr=cv2.applyColorMap(gray,cv2.COLORMAP_JET);bgr[~valid]=0
    return cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
fig,axes=plt.subplots(2,2,figsize=(13,9))
axes[0,0].imshow(L,cmap="gray");axes[0,0].set_title("Rectified left")
axes[0,1].imshow(edgesL,cmap="gray");axes[0,1].set_title(f"Canny edges: {len(xs)}")
axes[1,0].imshow(colorize(sparse));axes[1,0].set_title(f"Sparse manual SAD: {sparse_ms:.1f}ms")
axes[1,1].imshow(colorize(dense));axes[1,1].set_title(f"Dense SGBM: {dense_ms:.1f}ms")
for a in axes.flat:a.axis("off")
fig.suptitle("Black: no valid disparity; same 0..64 disparity color range")
fig.tight_layout()
fig.savefig(HERE/"sparse_dense_karsilastirma.png",dpi=160)
plt.close(fig)
(HERE/"karsilastirma_yorumu.txt").write_text(
    "Sparse: Canny kenarlarinda 7x7 SAD ile esit epipolar satirdaki sag kenarlar aranir.\n"
    "Dense: OpenCV StereoSGBM ile goruntunun buyuk bolumunde disparity hesaplanir.\n"
    "Kenar olmayan alanlarda sparse disparity yoktur; dense daha genis alanda sonuc verir.\n"
    "Olcumlerde her iki yontem ayni yeniden olceklendirilmis sol/sag goruntuleri kullaniyor.\n"
    "Mutlak accuracy icin ground-truth disparity gerekli, depoda mevcut degil.\n"
    "Iki yontemin ortak kenarlardaki 2 piksel uyumu mutlak dogruluk olcumu degildir.\n"
    f"Sparse {sparse_ms:.3f} ms, dense {dense_ms:.3f} ms, ortak {n} kenar, medyan fark {median:.3f} px, uyum %{within2:.2f}\n",
    encoding="utf-8")
print("Sparse vs dense tamamlandi:",sparse_ms,dense_ms,"ms",n,"ortak nokta")
