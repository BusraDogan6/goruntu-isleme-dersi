# Hafta 10 — Görev 1: StereoBM ve StereoSGBM

## Amaç
Rektifiye stereo görüntü çiftinden OpenCV StereoBM ve StereoSGBM algoritmalarıyla disparity haritası oluşturmak, hesaplama sürelerini karşılaştırmak ve derinlik yorumunu açıklamak.

## Uygulama
- `stereo_bm.py`: StereoBM uygulaması.
- `stereo_bm_sgbm_karsilastirma.py`: StereoBM ve StereoSGBM yöntemlerinin karşılaştırılması.

```bash
pip install opencv-python numpy matplotlib
python Hafta-10/01-Stereo-Matching/stereo_bm_sgbm_karsilastirma.py
```

Girdiler: `input/sol.png` ve `input/sag.png`. Stereo çift Middlebury Tsukuba örneklerinden alınmıştır.

## Çıktılar
`StereoBM_disparity.png`, `StereoSGBM_disparity.png`, `stereo_bm_sgbm_karsilastirma.png`, `bm_sgbm_olcum.csv`, `derinlik_yorumu.txt` ve ham disparity matrisleri.

İki yöntemde aynı 0–96 piksel disparity renk skalası kullanılır. Haritadaki renkler yatay piksel kaymasını gösterir; metre cinsinden derinlik değildir.

## Derinlik yorumu
Kalibre edilmiş kameralarda `Z = f × B / d` bağıntısı geçerlidir. `f`: piksel cinsinden odak uzaklığı; `B`: kamera merkezleri arası mesafe; `d`: disparity. Metrik derinlik için kamera kalibrasyonu ve uygun referans koordinatları gerekir. Düşük dokulu alanlarda ve örtülü bölgelerde stereo eşleştirme hataları görülebilir.
