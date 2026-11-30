
#include <iostream>
#include <fstream>
#include <vector>
#include <cmath>
#include <algorithm>
#include <opencv2/opencv.hpp>

using namespace std;
using namespace cv;

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/Hafta-11/03-HOG/";

    Mat gri = imread(
        klasor + "input/girdi.png",
        IMREAD_GRAYSCALE
    );

    if (gri.empty())
    {
        cout << "Resim okunamadi!" << endl;
        return 1;
    }

    // Buyuk resimlerde islem ve gosterim kolayligi
    // Goruntu orani korunur
    if (gri.cols > 512)
    {
        double oran = 512.0 / gri.cols;

        resize(
            gri,
            gri,
            Size(512, round(gri.rows * oran)),
            0, 0,
            INTER_AREA
        );
    }

    int hucreBoyutu = 8;
    int yonSayisi = 9;

    // Boyutlari 8'in katina getir
    int W = (gri.cols / 8) * 8;
    int H = (gri.rows / 8) * 8;

    if (W < 16 || H < 16)
    {
        cout << "Resim cok kucuk!" << endl;
        return 1;
    }

    gri = gri(Rect(0, 0, W, H)).clone();

    // Yatay ve dikey gradyanlar
    Mat gx, gy;

    Sobel(gri, gx, CV_32F, 1, 0, 3);
    Sobel(gri, gy, CV_32F, 0, 1, 3);

    int hucreX = W / hucreBoyutu;
    int hucreY = H / hucreBoyutu;

    // Her hucre icin 9 yonlu histogram
    vector<vector<float>> histogramlar(
        hucreX * hucreY,
        vector<float>(yonSayisi, 0)
    );

    TickMeter zaman;
    zaman.start();

    // Her pikselin gradyan buyuklugu ve yonu
    for (int y = 0; y < H; y++)
    {
        for (int x = 0; x < W; x++)
        {
            float dx = gx.at<float>(y, x);
            float dy = gy.at<float>(y, x);

            float buyukluk = sqrt(dx * dx + dy * dy);

            float aci = atan2(dy, dx) * 180.0f / CV_PI;

            // HOG icin 0-180 derece
            if (aci < 0)
                aci += 180;

            if (aci >= 180)
                aci -= 180;

            // Her sele 20 derece
            float konum = aci / 20.0f;

            int sele1 = (int)konum;
            int sele2 = (sele1 + 1) % 9;

            float oran = konum - sele1;

            int hx = x / hucreBoyutu;
            int hy = y / hucreBoyutu;

            int indeks = hy * hucreX + hx;

            // Iki yakin yone agirlik dagit
            histogramlar[indeks][sele1] +=
                buyukluk * (1 - oran);

            histogramlar[indeks][sele2] +=
                buyukluk * oran;
        }
    }

    // 2x2 hucrelik bloklarla L2 normalizasyon
    vector<float> ozellikler;

    for (int hy = 0; hy < hucreY - 1; hy++)
    {
        for (int hx = 0; hx < hucreX - 1; hx++)
        {
            vector<float> blok;

            for (int by = 0; by < 2; by++)
            {
                for (int bx = 0; bx < 2; bx++)
                {
                    int indeks =
                        (hy + by) * hucreX + (hx + bx);

                    for (int i = 0; i < 9; i++)
                    {
                        blok.push_back(
                            histogramlar[indeks][i]
                        );
                    }
                }
            }

            float kareToplam = 0;

            for (float deger : blok)
                kareToplam += deger * deger;

            float norm = sqrt(kareToplam + 0.000001f);

            for (float deger : blok)
                ozellikler.push_back(deger / norm);
        }
    }

    zaman.stop();

    // HOG yonlerini cizgilerle gorsellestir
    Mat hogResim(
        H, W,
        CV_8UC3,
        Scalar(0, 0, 0)
    );

    for (int hy = 0; hy < hucreY; hy++)
    {
        for (int hx = 0; hx < hucreX; hx++)
        {
            int indeks = hy * hucreX + hx;

            float enBuyuk = 0;

            for (int i = 0; i < 9; i++)
                enBuyuk = max(enBuyuk, histogramlar[indeks][i]);

            if (enBuyuk < 120)
                continue;

            int cx = hx * 8 + 4;
            int cy = hy * 8 + 4;

            for (int i = 0; i < 9; i++)
            {
                float oran =
                    histogramlar[indeks][i] / enBuyuk;

                if (oran < 0.1f)
                    continue;

                float aci = i * 20.0f * CV_PI / 180.0f;
                float uzunluk = 3.5f * oran;

                int dx = round(cos(aci) * uzunluk);
                int dy = round(sin(aci) * uzunluk);

                int parlaklik = round(255 * oran);

                line(
                    hogResim,
                    Point(cx - dx, cy - dy),
                    Point(cx + dx, cy + dy),
                    Scalar(parlaklik, parlaklik, parlaklik),
                    1,
                    LINE_AA
                );
            }
        }
    }

    // Resmin ustune HOG cizgilerini ekle
    Mat griRenkli;
    cvtColor(gri, griRenkli, COLOR_GRAY2BGR);

    Mat ustUste;
    addWeighted(
        griRenkli, 0.35,
        hogResim, 1.0,
        0,
        ustUste
    );

    // HOG ozellik vektorunu metin olarak kaydet
    ofstream dosya(klasor + "hog_ozellikleri.txt");

    for (size_t i = 0; i < ozellikler.size(); i++)
    {
        dosya << ozellikler[i] << " ";

        if ((i + 1) % 36 == 0)
            dosya << endl;
    }

    dosya.close();

    // Goruntuleri kaydet
    bool k1 = imwrite(klasor + "01_gri.png", gri);
    bool k2 = imwrite(klasor + "02_hog.png", hogResim);
    bool k3 = imwrite(klasor + "03_hog_ustuste.png", ustUste);

    cout << "HOG islemi tamamlandi." << endl;
    cout << "Goruntu boyutu: " << W << "x" << H << endl;
    cout << "Hucre boyutu: 8x8" << endl;
    cout << "Yon sayisi: 9" << endl;
    cout << "Blok boyutu: 2x2 hucre" << endl;
    cout << "HOG ozellik sayisi: " << ozellikler.size() << endl;
    cout << "Hesaplama suresi: "
         << zaman.getTimeMilli() << " ms" << endl;
    cout << "Dosyalar kaydedildi: " << (k1 && k2 && k3) << endl;

    return (k1 && k2 && k3) ? 0 : 1;
}
