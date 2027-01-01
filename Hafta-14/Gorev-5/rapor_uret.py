"""Hafta 14 Gorev 5: kayitli test tahminlerinden tum rapor ve gorselleri yeniden uret.
Gorev 3 ve Gorev 4 gercek tahmin CSV'leri kullanilir. Model yeniden egitilmez.
Calistirma: python /content/Hafta-14/Gorev-5/rapor_uret.py
Gorsel ornekler icin /content/Hafta-14/Gorev-1/test/<sinif>/<dosya> gereklidir.
"""
from pathlib import Path
import csv
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cv2

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CLASSES=["airplanes","Motorbikes","watch","bonsai","butterfly"]
OUT=HERE/"karmasiklik_gorselleri"
OUT.mkdir(parents=True,exist_ok=True)

g3=pd.read_csv(BASE/"Gorev-3"/"tahminler.csv")
g4=pd.read_csv(BASE/"Gorev-4"/"tahminler.csv")
files=pd.read_csv(BASE/"Gorev-4"/"test_resimleri.csv")
feat=pd.read_csv(HERE/"oznitellik_tahminleri.csv")
if len(g3)!=147 or len(g4)!=147 or len(files)!=147:
    raise ValueError("Beklenen test boyutu 147 degil!")
if not (g3.test_indeksi.to_numpy()==np.arange(147)).all():
    raise ValueError("Gorev-3 test indeksleri sirali degil!")
if not (g4.test_indeksi.to_numpy()==np.arange(147)).all():
    raise ValueError("Gorev-4 test indeksleri sirali degil!")
if not (files.test_indeksi.to_numpy()==np.arange(147)).all():
    raise ValueError("test_resimleri.csv test indeksleri sirali degil!")
actual=g4.gercek_etiket.to_numpy(dtype=int)
if not np.array_equal(actual,g3.gercek_etiket.to_numpy(dtype=int)):
    raise ValueError("Gorev 3/4 test etiketleri uyusmuyor.")
if not np.array_equal(actual,files.sinif.map({s:i for i,s in enumerate(CLASSES)}).to_numpy(dtype=int)):
    raise ValueError("Test CSV siniflari/etiketleri uyusmuyor.")
pred={}
mapping={"Kendi_Oklid":"kendi_oklid","Kendi_Kosinus":"kendi_kosinus",
         "Kendi_Manhattan":"kendi_manhattan"}
for name,fragment in mapping.items():
    for k in (1,3,5):
        pred[f"{name}_k{k}"]=g3[f"k{k}_{fragment}"].to_numpy(dtype=int)
for k in (1,3,5):
    pred[f"OpenCV_KNearest_k{k}"]=g3[f"k{k}_opencv"].to_numpy(dtype=int)
for name,col in [("SVM_Linear","svm_linear"),("SVM_RBF","svm_rbf"),
                 ("Random_Trees","random_trees")]:
    pred[name]=g4[col].to_numpy(dtype=int)

all_rows=[]
conf_rows=[]
for name,est in pred.items():
    if len(est)!=147 or np.any((est<0)|(est>=5)):
        raise ValueError(f"Gecersiz sinif tahmini: {name}")
    cm=np.zeros((5,5),dtype=int)
    for gt,pr in zip(actual,est):cm[gt,pr]+=1
    if cm.sum()!=147:
        raise AssertionError("Karmasiklik matrisinde kayip ornek")
    correct=int(np.trace(cm))
    all_rows.append([name,correct,147,correct/147*100])
    for i,row in enumerate(cm):
        conf_rows.append([name,CLASSES[i],*row.tolist()])
    fig,ax=plt.subplots(figsize=(6.7,5.7))
    img=ax.imshow(cm,cmap="Blues")
    for row in range(5):
        for col in range(5):
            ax.text(col,row,str(cm[row,col]),ha="center",va="center",
                    color="white" if cm[row,col]>(cm.max()/2) else "black")
    ax.set_xticks(range(5),CLASSES,rotation=40,ha="right")
    ax.set_yticks(range(5),CLASSES)
    ax.set_xlabel("Tahmin");ax.set_ylabel("Gercek")
    ax.set_title(f"{name} | {correct}/147 (%{correct/147*100:.2f})")
    fig.colorbar(img,ax=ax)
    fig.tight_layout()
    fig.savefig(OUT/f"{name}.png",dpi=140)
    plt.close(fig)

pd.DataFrame(all_rows,columns=["model","dogru","toplam","dogruluk_yuzde"]).to_csv(
    HERE/"tum_model_sonuclari.csv",index=False)
pd.DataFrame(conf_rows,columns=["model","gercek_sinif",*CLASSES]).to_csv(
    HERE/"karmasiklik_matrisleri.csv",index=False)
r=pd.DataFrame(all_rows,columns=["model","dogru","toplam","dogruluk_yuzde"])
r=r.sort_values("dogruluk_yuzde",ascending=False)
fig,ax=plt.subplots(figsize=(13,7))
ax.barh(r.model[::-1],r.dogruluk_yuzde[::-1],color="steelblue")
ax.set_xlim(0,100);ax.set_xlabel("Test dogrulugu (%)")
ax.set_title("Tum modeller: 147 test ornegi")
fig.tight_layout();fig.savefig(HERE/"tum_modeller_dogruluk.png",dpi=150)
plt.close(fig)

# Her model icin yukaridaki matrislerden toplu panel.
fig,axes=plt.subplots(3,5,figsize=(20,11))
for a,(name,est) in zip(axes.flat,pred.items()):
    cm=np.zeros((5,5),dtype=int)
    for gt,pr in zip(actual,est):cm[gt,pr]+=1
    a.imshow(cm,cmap="Blues",vmin=0,vmax=30)
    a.set_title(name,fontsize=9)
    a.set_xticks(range(5));a.set_yticks(range(5))
    for row in range(5):
        for col in range(5):
            a.text(col,row,str(cm[row,col]),ha="center",va="center",fontsize=8)
fig.tight_layout();fig.savefig(HERE/"tum_karmasiklik_matrisleri.png",dpi=155)
plt.close(fig)

best=str(r.iloc[0]["model"])
best_pred=pred[best]
# En iyi modelin matris goruntusunu tekrarlayabilir sekilde kopyala.
import shutil
shutil.copy2(OUT/f"{best}.png",HERE/"en_iyi_model_karmasiklik.png")

# Aynı veri/etiketleri kullanan dort oznitelik kombinasyonunu dogrula.
needed={"Renk":48,"LBP":256,"HOG":8100,"Hepsi":8404}
feature_rows=[]
if not set(needed).issubset(set(feat.oznitellik)):
    raise ValueError("Renk/LBP/HOG/Hepsi tahminleri eksik.")
for label,dim in needed.items():
    selection=feat.loc[feat.oznitellik==label].sort_values("test_indeksi")
    if len(selection)!=147 or not np.array_equal(selection.test_indeksi.to_numpy(),np.arange(147)):
        raise ValueError(f"{label}: Eksik/tekrarlanan test indeksi")
    gt=selection.gercek_etiket.to_numpy(dtype=int)
    if not np.array_equal(gt,actual):
        raise ValueError(f"{label} gercek etiketleri degisti")
    prediction=selection.tahmin_etiketi.to_numpy(dtype=int)
    correct=int(np.sum(prediction==actual))
    feature_rows.append(["SVM_Linear",label,dim,correct,147,correct/147*100])
df=pd.DataFrame(feature_rows,columns=["model","oznitellik","boyut","dogru","toplam","dogruluk_yuzde"])
df.to_csv(HERE/"oznitellik_karsilastirma.csv",index=False)
fig,ax=plt.subplots(figsize=(8,5))
ax.bar(df.oznitellik,df.dogruluk_yuzde,color="steelblue")
ax.set_ylim(0,100);ax.set_ylabel("Test dogrulugu (%)")
ax.set_title("Renk / LBP / HOG / Hepsi")
for i,value in enumerate(df.dogruluk_yuzde):
    ax.text(i,value+1,f"%{value:.2f}",ha="center")
fig.tight_layout();fig.savefig(HERE/"oznitellik_dogruluk.png",dpi=150)
plt.close(fig)

wrong=np.where(best_pred!=actual)[0]
all_errors=pd.DataFrame([{"test_indeksi":i,"gercek":CLASSES[actual[i]],
                         "tahmin":CLASSES[best_pred[i]],"dosya":str(files.iloc[i].dosya)}
                         for i in wrong])
all_errors.to_csv(HERE/"tum_hatalar.csv",index=False)
if len(wrong)<5:
    raise ValueError("5 hata ornegi bulunamadi; rapor uyarlanmali.")

explanations={
    "Motorbikes":"Goruntu pozisyonu, arka plan ve temsil yetersizligi incelenmeli.",
    "watch":"Kucuk nesne, yansima veya siniflar arasi kenar benzerligi incelenmeli.",
    "butterfly":"Kanat deseni, arka plan ve gorus acisi incelenmeli.",
    "airplanes":"Goruntu olcegi ve arka plan incelenmeli.",
    "bonsai":"Yaprak dokusu ve arka plan karisimi incelenmeli."
}
# Farkli siniflardan ornekler: ilk dort hata ve varsa butterfly ornegi.
ilk_dort=all_errors.head(4)
butterfly=all_errors.loc[all_errors.gercek=="butterfly"].head(1)
selected=pd.concat([ilk_dort,butterfly],ignore_index=True)
if len(selected)<5:
    selected=all_errors.head(5).copy()
selected["olasi_neden"]=selected.gercek.map(explanations)
selected.to_csv(HERE/"yanlis_ornek_analizi.csv",index=False)
# Sayisal analiz veri CSV dosyalarindan tamamen yeniden uretilebilir.
# Ornek fotograflar varsa gorsel rapor da yeniden olusturulur.
# Fotograflar GitHub'da tutulmadiginda depodaki mevcut gorsel korunur.
paths=[BASE/"Gorev-1"/"test"/rec.gercek/rec.dosya
       for _,rec in selected.iterrows()]
if all(p.is_file() for p in paths):
    fig,axes=plt.subplots(1,5,figsize=(17,4))
    for ax,(_,rec),path in zip(axes,selected.iterrows(),paths):
        bgr=cv2.imread(str(path))
        if bgr is None: raise ValueError(f"Okunamayan gorsel: {path}")
        ax.imshow(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
        ax.set_title(f"{rec.dosya}\nGercek: {rec.gercek}\nTahmin: {rec.tahmin}",fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(HERE/"yanlis_siniflandirilan_5_ornek.png",dpi=160)
    plt.close(fig)
else:
    print("Test fotograflari bulunamadi; sayisal raporlar olusturuldu.")
    print("Fotografli analiz icin Gorev-1/test altindaki resimler gereklidir.")
print(f"15 modelin confusion matrix ve grafikleri olusturuldu. En iyi: {best}")
print(f"Yanlis ornek: {len(wrong)}; kayitli test tahminleri kullanildi.")
