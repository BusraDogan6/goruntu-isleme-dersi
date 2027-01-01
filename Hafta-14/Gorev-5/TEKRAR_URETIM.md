# Hafta 14 — Görev 5: Sonuçların Üretilmesi

## Amaç
Test tahminlerinden doğruluk, karmaşıklık matrisi, model karşılaştırması, öznitelik karşılaştırması ve yanlış sınıflandırılan görüntülerin analizini oluşturmak.

## Uygulama
`main.cpp` renk, LBP, HOG ve birleşik öznitelikleri Linear SVM ile değerlendirir. `rapor_uret.py`, sınıflandırıcıların kayıtlı test tahminlerinden değerlendirme tabloları ve grafikleri üretir.

```bash
pip install opencv-python numpy pandas matplotlib
python Hafta-14/Gorev-5/rapor_uret.py
```

## Girdiler
- `Gorev-3/tahminler.csv`: KNN ve OpenCV tahminleri.
- `Gorev-4/tahminler.csv`: SVM ve Random Trees tahminleri.
- `Gorev-4/test_resimleri.csv`: Test görüntüsü eşleştirmesi.
- `Gorev-5/oznitellik_tahminleri.csv`: Dört öznitelik grubunun tahminleri.
- `Gorev-1/test/<sinif>/<dosya>`: Görsel raporlar için test fotoğrafları.

## Çıktılar
15 modelin sınıflandırma doğruluğu ve karmaşıklık matrisleri, toplu değerlendirme grafiği, dört öznitelik grubunun analizi, yanlış tahminlere ilişkin CSV ve beş gerçek test görüntüsünün analizi.

Raporlamada tahminler test etiketleriyle karşılaştırılır; model eğitimi ve test ayrımı ilgili görevlerin kaynak kodlarında yürütülür.
