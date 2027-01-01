"""Hafta 09 / Gorev 2 - RGB/HSV/Lab + Hough Circle ile kirmizi cember.
Calistirma: python trafik_isareti_tespit.py --input input --output sonuc
Germany / UK / USA klasorlerine gore ust klasor altindaki resimler taranabilir.
"""
from pathlib import Path
import argparse
import csv
import cv2
import numpy as np

def adaylari_bul(bgr):
    rgb = cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(bgr,cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(bgr,cv2.COLOR_BGR2LAB)
    r,g,b=cv2.split(rgb)
    # Kirmizi kanal, renk hizi ve kromatiklik temelinde uc ayri oylama.
    rgb_m = ((r.astype(np.int16)>g.astype(np.int16)+35)&(r.astype(np.int16)>b.astype(np.int16)+35)&(r>90)).astype(np.uint8)
    hsv_m = ((cv2.inRange(hsv,(0,80,55),(11,255,255))>0)|(cv2.inRange(hsv,(170,80,55),(179,255,255))>0)).astype(np.uint8)
    # Lab a-kanali kirmizi/yesil ekseni: a>150 ve L>35.
    lab_m = ((lab[:,:,1]>150)&(lab[:,:,0]>35)).astype(np.uint8)
    ortak=((rgb_m+hsv_m+lab_m)>=2).astype(np.uint8)*255
    ortak=cv2.morphologyEx(ortak,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    ortak=cv2.morphologyEx(ortak,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    gri=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
    gri=cv2.GaussianBlur(gri,(7,7),1.5)
    min_r=max(7,round(min(bgr.shape[:2])*0.025))
    circles=cv2.HoughCircles(gri,cv2.HOUGH_GRADIENT,dp=1.2,minDist=max(20,min_r*2),
                             param1=120,param2=24,minRadius=min_r,maxRadius=round(min(bgr.shape[:2])*0.46))
    sonuc=bgr.copy()
    bulundu=[]
    if circles is not None:
        for cx,cy,rr in np.round(circles[0]).astype(int):
            # Halka uzerinde kirmizi pikselleri olc; dairenin ici kirmizi olmak zorunda degil.
            yy,xx=np.ogrid[:ortak.shape[0],:ortak.shape[1]]
            r2=(xx-cx)**2+(yy-cy)**2
            halka=(r2 >= (0.77*rr)**2)&(r2<=(1.12*rr)**2)
            oran=float(np.count_nonzero(ortak[halka]))/max(1,np.count_nonzero(halka))
            if oran<0.19:
                continue
            bulundu.append((cx,cy,rr,oran))
            cv2.circle(sonuc,(cx,cy),rr,(0,255,0),2)
            cv2.putText(sonuc,f"{oran:.2f}",(cx-20,max(15,cy-rr-6)),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,0),1)
    return ortak,sonuc,bulundu,(rgb_m*255,hsv_m*255,lab_m*255)

def main(giris,cikis):
    cikis.mkdir(parents=True,exist_ok=True)
    uzantilar={".png",".jpg",".jpeg",".bmp"}
    resimler=[p for p in sorted(giris.rglob("*")) if p.is_file() and p.suffix.lower() in uzantilar]
    if not resimler:
        raise FileNotFoundError(f"Girdi resmi bulunamadi: {giris}")
    satirlar=[]
    for i,p in enumerate(resimler,1):
        g=cv2.imread(str(p))
        if g is None:
            continue
        maske,sonuc,bulunan,ayri_maskeler=adaylari_bul(g)
        ad=f"{i:04d}_{p.stem}"
        cv2.imwrite(str(cikis/(ad+"_maske.png")),maske)
        cv2.imwrite(str(cikis/(ad+"_tespit.png")),sonuc)
        # Uc renk uzayinin maskeleri ve ortak sonucun yan yana incelenmesi.
        rgb_mask,hsv_mask,lab_mask=ayri_maskeler
        for isim,m in zip(("RGB","HSV","Lab"),ayri_maskeler):
            cv2.imwrite(str(cikis/(ad+"_"+isim+"_maske.png")),m)
        h,w=g.shape[:2]
        def baslikli(resim,yazi):
            if resim.ndim==2:
                resim=cv2.cvtColor(resim,cv2.COLOR_GRAY2BGR)
            resim=resim.copy()
            cv2.rectangle(resim,(0,0),(w-1,30),(32,32,32),-1)
            cv2.putText(resim,yazi,(8,21),cv2.FONT_HERSHEY_SIMPLEX,
                        min(0.65,max(0.35,w/900)),(255,255,255),1)
            return resim
        ust=cv2.hconcat([baslikli(g,"Orijinal"),baslikli(rgb_mask,"RGB kirmizi"),baslikli(hsv_mask,"HSV kirmizi")])
        alt=cv2.hconcat([baslikli(lab_mask,"Lab kirmizi"),baslikli(maske,"2/3 oy"),baslikli(sonuc,"Hough + halka")])
        cv2.imwrite(str(cikis/(ad+"_renk_uzaylari_hough_karsilastirma.png")),cv2.vconcat([ust,alt]))
        satirlar.append([str(p.relative_to(giris)),len(bulunan),
                         ";".join(f"({x},{y},r={r},kirmizi={o:.3f})" for x,y,r,o in bulunan)])
        print(p.name,":",len(bulunan),"kirmizi cember")
    with (cikis/"tespit_raporu.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f);w.writerow(["dosya","kirmizi_cember_sayisi","cemberler"]);w.writerows(satirlar)
    print("Goruntu:",len(satirlar),"| Toplam tespit:",sum(row[1] for row in satirlar))
    print("NOT: Kesin dogruluk icin etiketli veri ile precision/recall olculmelidir.")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,default=Path(__file__).resolve().parent/"input")
    ap.add_argument("--output",type=Path,default=Path(__file__).resolve().parent/"sonuc")
    a=ap.parse_args()
    main(a.input,a.output)
