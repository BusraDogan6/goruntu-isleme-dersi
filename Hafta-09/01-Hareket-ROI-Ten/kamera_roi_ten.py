"""Hafta 09 / Gorev 1 - Canli kamerada hareketli ROI + ten tespiti.
Calistirma: python kamera_roi_ten.py --camera 0
Kamera acildiktan sonra Q: cikis, S: o anki ara ciktilari kaydet.
Not: Kayitli fotograflar canli kamera dogrulamasi yerine gecmez.
"""
import argparse
from pathlib import Path
import cv2
import numpy as np

def ten_maskesi(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    ycrcb = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    r, g, b = cv2.split(rgb)
    # Yalnizca tek bir renk uzayina bagimli olmayan uzlasim.
    rgb_ten = (r > 95) & (g > 40) & (b > 20) & (r > g) & (r > b) & ((np.maximum.reduce([r,g,b]).astype(int) - np.minimum.reduce([r,g,b]).astype(int)) > 15)
    hsv_ten = cv2.inRange(hsv, (0, 30, 50), (25, 180, 255)) > 0
    y_ten = cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127)) > 0
    return (np.uint8((rgb_ten.astype(int)+hsv_ten.astype(int)+y_ten.astype(int))>=2)*255)

def calistir(kamera, kayit_klasoru):
    kayit_klasoru.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(kamera)
    if not cap.isOpened():
        raise RuntimeError("Web kamera acilamadi. --camera 0 veya 1 deneyin.")
    bg = cv2.createBackgroundSubtractorMOG2(history=180, varThreshold=36, detectShadows=True)
    kernel = np.ones((5, 5), np.uint8)
    kayit_no = 0
    try:
        while True:
            ok, kare = cap.read()
            if not ok:
                break
            hareket = bg.apply(kare)
            _, hareket = cv2.threshold(hareket, 200, 255, cv2.THRESH_BINARY)
            hareket = cv2.morphologyEx(hareket, cv2.MORPH_OPEN, kernel)
            hareket = cv2.morphologyEx(hareket, cv2.MORPH_CLOSE, kernel)
            contours, _ = cv2.findContours(hareket, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            sonuc = kare.copy()
            roi_goruntu = kare.copy()
            en_buyuk = max(contours, key=cv2.contourArea) if contours else None
            if en_buyuk is not None and cv2.contourArea(en_buyuk) >= 1300:
                x, y, w, h = cv2.boundingRect(en_buyuk)
                x, y = max(0,x), max(0,y)
                roi = kare[y:y+h, x:x+w]
                maske = ten_maskesi(roi)
                maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
                roi_sonuc = roi.copy()
                roi_sonuc[maske == 0] = (0,0,255)
                sonuc[y:y+h, x:x+w] = roi_sonuc
                cv2.rectangle(sonuc, (x,y),(x+w,y+h),(0,255,0),2)
                cv2.putText(sonuc, "HAREKETLI ROI + TEN", (x,max(y-8,18)),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,255,0),2)
                roi_goruntu = roi_sonuc
            cv2.imshow("Kamera - hareketli ROI ve ten tespiti | S: kaydet Q: cik", sonuc)
            tus = cv2.waitKey(1) & 255
            if tus in (ord("q"),27):
                break
            if tus == ord("s"):
                kayit_no += 1
                cv2.imwrite(str(kayit_klasoru/f"{kayit_no:02d}_orijinal.jpg"),kare)
                cv2.imwrite(str(kayit_klasoru/f"{kayit_no:02d}_hareket_maskesi.jpg"),hareket)
                cv2.imwrite(str(kayit_klasoru/f"{kayit_no:02d}_roi_ten_sonuc.jpg"),sonuc)
                print("Uc cikti kaydedildi:", kayit_no)
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera",type=int,default=0)
    ap.add_argument("--output",type=Path,default=Path(__file__).resolve().parent/"kamera_ciktilari")
    args=ap.parse_args()
    calistir(args.camera,args.output)
