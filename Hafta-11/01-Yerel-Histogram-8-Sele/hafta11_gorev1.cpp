
#include <iostream>
#include <opencv2/opencv.hpp>
#include <algorithm>

using namespace std;
using namespace cv;


// Her pikselin n x n komsulugunda
// 8 seleli histogram olustur
Mat yerelHistogram(const Mat& gri, int n)
{
    Mat seleID(
        gri.rows,
        gri.cols,
        CV_8UC1,
        Scalar(0)
    );

    int yari = n / 2;

    // Goruntudeki tum pikseller
    for (int y = 0; y < gri.rows; y++)
    {
        for (int x = 0; x < gri.cols; x++)
        {
            // 8 seleli histogram
            int histogram[8] = {0};

            // n x n komsulugu gez
            for (int ky = -yari; ky <= yari; ky++)
            {
                for (int kx = -yari; kx <= yari; kx++)
                {
                    int yy = y + ky;
                    int xx = x + kx;

                    // Sinir disina cikmayalim
                    yy = max(0, min(yy, gri.rows - 1));
                    xx = max(0, min(xx, gri.cols - 1));

                    int parlaklik =
                        gri.at<uchar>(yy, xx);

                    // 0-255 araligini 8 seleye ayir
                    int sele = parlaklik / 32;

                    histogram[sele]++;
                }
            }

            // En cok piksel olan seleyi bul
            int enYuksek = histogram[0];
            int enIyiSele = 0;

            for (int i = 1; i < 8; i++)
            {
                if (histogram[i] > enYuksek)
                {
                    enYuksek = histogram[i];
                    enIyiSele = i;
                }
            }

            // Piksele sele ID'sini yaz
            seleID.at<uchar>(y, x) = enIyiSele;
        }
    }

    return seleID;
}


int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-11/01-Yerel-Histogram-8-Sele/";

    Mat resim = imread(
        klasor + "input/girdi.png",
        IMREAD_COLOR
    );

    if (resim.empty())
    {
        cout << "Resim okunamadi!" << endl;
        return -1;
    }

    // Gri tona cevir
    Mat gri;

    cvtColor(
        resim,
        gri,
        COLOR_BGR2GRAY
    );

    // Komsuluk boyutu
    int n = 7;

    cout << "Goruntu boyutu: "
         << gri.cols << " x " << gri.rows << endl;

    cout << "Komsuluk: "
         << n << "x" << n << endl;

    cout << "Histogram sele sayisi: 8" << endl;


    // Sadece yerel histogram isleminin suresi
    TickMeter zaman;
    zaman.start();

    Mat seleID = yerelHistogram(gri, n);

    zaman.stop();


    // Sele ID degerleri 0-7 arasinda
    // Parlakligi 32 ile carp
    Mat sonuc = seleID * 32;


    // Sonuclari kaydet
    bool kayit1 = imwrite(
        klasor + "01_gri.png",
        gri
    );

    bool kayit2 = imwrite(
        klasor + "02_sele_id.png",
        seleID
    );

    bool kayit3 = imwrite(
        klasor + "03_histogram_sonuc.png",
        sonuc
    );


    cout << endl;

    cout << "Histogram islemi tamamlandi." << endl;

    cout << "Islem suresi: "
         << zaman.getTimeMilli() << " ms" << endl;

    cout << "Cikti parlakliklari: 0, 32, 64, 96, "
         << "128, 160, 192, 224" << endl;

    cout << "Dosyalar kaydedildi: "
         << (kayit1 && kayit2 && kayit3)
         << endl;

    return (kayit1 && kayit2 && kayit3) ? 0 : 1;
}
