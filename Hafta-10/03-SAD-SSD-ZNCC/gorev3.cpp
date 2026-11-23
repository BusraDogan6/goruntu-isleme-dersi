
#include <iostream>
#include <opencv2/opencv.hpp>
#include <cmath>
#include <cfloat>
#include <fstream>

using namespace std;
using namespace cv;


// ==================================================
// FUNCTION POINTER TIPI
// Tum benzerlik fonksiyonlari ayni parametreleri alir
// ==================================================

typedef double (*BenzerlikFonksiyonu)(
    const Mat&,
    const Mat&,
    int,
    int,
    int,
    int
);


// ==================================================
// 1. SAD
// Sum of Absolute Differences
// Kucuk deger daha iyi eslesme
// ==================================================

double SAD(
    const Mat& sol,
    const Mat& sag,
    int y,
    int xSol,
    int xSag,
    int yari
)
{
    double toplam = 0.0;

    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            double a =
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                );

            double b =
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                );

            toplam += abs(a - b);
        }
    }

    return toplam;
}


// ==================================================
// 2. SSD
// Sum of Squared Differences
// Kucuk deger daha iyi eslesme
// ==================================================

double SSD(
    const Mat& sol,
    const Mat& sag,
    int y,
    int xSol,
    int xSag,
    int yari
)
{
    double toplam = 0.0;

    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            double a =
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                );

            double b =
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                );

            double fark = a - b;

            toplam += fark * fark;
        }
    }

    return toplam;
}


// ==================================================
// 3. ZNCC
// Zero Mean Normalized Cross Correlation
// Buyuk deger daha iyi
// 1'e yaklastikca benzerlik artar
// ==================================================

double ZNCC(
    const Mat& sol,
    const Mat& sag,
    int y,
    int xSol,
    int xSag,
    int yari
)
{
    double ortSol = 0.0;
    double ortSag = 0.0;

    int adet = 0;


    // Ortalama hesapla
    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            ortSol +=
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                );

            ortSag +=
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                );

            adet++;
        }
    }


    ortSol /= adet;
    ortSag /= adet;


    double pay = 0.0;

    double solKare = 0.0;
    double sagKare = 0.0;


    // Normalize edilmis korelasyon
    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            double a =
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                ) - ortSol;

            double b =
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                ) - ortSag;


            pay += a * b;

            solKare += a * a;

            sagKare += b * b;
        }
    }


    double payda =
        sqrt(solKare * sagKare);


    if (payda < 0.000001)
    {
        return -1.0;
    }


    return pay / payda;
}


// ==================================================
// ORTAK BLOCK MATCHING
//
// SAD, SSD veya ZNCC function pointer olarak geliyor.
// ==================================================

Mat blokEslestirme(
    const Mat& sol,
    const Mat& sag,
    int blokBoyutu,
    int maxDisparity,
    BenzerlikFonksiyonu fonksiyon,
    bool buyukDegerIyi
)
{
    Mat disparity(
        sol.rows,
        sol.cols,
        CV_8UC1,
        Scalar(0)
    );


    int yari =
        blokBoyutu / 2;


    for (int y = yari;
         y < sol.rows - yari;
         y++)
    {
        for (int x = maxDisparity + yari;
             x < sol.cols - yari;
             x++)
        {
            int enIyiDisparity = 0;


            double enIyiDeger;

            if (buyukDegerIyi)
                enIyiDeger = -DBL_MAX;
            else
                enIyiDeger = DBL_MAX;


            for (int d = 0;
                 d < maxDisparity;
                 d++)
            {
                int xSag =
                    x - d;


                double deger =
                    fonksiyon(
                        sol,
                        sag,
                        y,
                        x,
                        xSag,
                        yari
                    );


                // ZNCC
                if (buyukDegerIyi)
                {
                    if (deger > enIyiDeger)
                    {
                        enIyiDeger =
                            deger;

                        enIyiDisparity =
                            d;
                    }
                }

                // SAD ve SSD
                else
                {
                    if (deger < enIyiDeger)
                    {
                        enIyiDeger =
                            deger;

                        enIyiDisparity =
                            d;
                    }
                }
            }


            disparity.at<uchar>(
                y,
                x
            ) = enIyiDisparity;
        }
    }


    return disparity;
}


// ==================================================
// DISPARITY RENKLENDIRME
// ==================================================

void renkliKaydet(
    const Mat& disparity,
    string yol,
    int maxDisparity
)
{
    Mat normal;

    disparity.convertTo(
        normal,
        CV_8U,
        255.0 / (maxDisparity - 1)
    );


    Mat renkli;

    applyColorMap(
        normal,
        renkli,
        COLORMAP_JET
    );


    imwrite(
        yol,
        renkli
    );
}


// ==================================================
// MAIN
// ==================================================

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-10/03-SAD-SSD-ZNCC/";


    Mat sol =
        imread(
            klasor + "input/sol.png",
            IMREAD_GRAYSCALE
        );


    Mat sag =
        imread(
            klasor + "input/sag.png",
            IMREAD_GRAYSCALE
        );


    if (sol.empty() || sag.empty())
    {
        cout << "HATA: Goruntuler okunamadi!"
             << endl;

        return 1;
    }


    if (sol.size() != sag.size())
    {
        cout << "HATA: Goruntuler ayni boyutta olmali!"
             << endl;

        return 1;
    }


    cout << "Goruntu: "
         << sol.cols
         << " x "
         << sol.rows
         << endl;


    // Gorev 2 ile ayni sartlar
    int blokBoyutu = 3;

    int maxDisparity = 64;


    // ==================================================
    // FUNCTION POINTER'LAR
    // ==================================================

    BenzerlikFonksiyonu sadPtr =
        SAD;

    BenzerlikFonksiyonu ssdPtr =
        SSD;

    BenzerlikFonksiyonu znccPtr =
        ZNCC;


    TickMeter zaman;


    // ==================================================
    // SAD
    // ==================================================

    cout << endl;
    cout << "SAD basladi..." << endl;


    zaman.reset();
    zaman.start();


    Mat sadDisparity =
        blokEslestirme(
            sol,
            sag,
            blokBoyutu,
            maxDisparity,
            sadPtr,
            false
        );


    zaman.stop();


    double sadSure =
        zaman.getTimeMilli();


    cout << "SAD sure: "
         << sadSure
         << " ms"
         << endl;


    // ==================================================
    // SSD
    // ==================================================

    cout << "SSD basladi..." << endl;


    zaman.reset();
    zaman.start();


    Mat ssdDisparity =
        blokEslestirme(
            sol,
            sag,
            blokBoyutu,
            maxDisparity,
            ssdPtr,
            false
        );


    zaman.stop();


    double ssdSure =
        zaman.getTimeMilli();


    cout << "SSD sure: "
         << ssdSure
         << " ms"
         << endl;


    // ==================================================
    // ZNCC
    // ==================================================

    cout << "ZNCC basladi..." << endl;


    zaman.reset();
    zaman.start();


    Mat znccDisparity =
        blokEslestirme(
            sol,
            sag,
            blokBoyutu,
            maxDisparity,
            znccPtr,
            true
        );


    zaman.stop();


    double znccSure =
        zaman.getTimeMilli();


    cout << "ZNCC sure: "
         << znccSure
         << " ms"
         << endl;


    // ==================================================
    // KAYDET
    // ==================================================

    renkliKaydet(
        sadDisparity,
        klasor + "01_SAD.png",
        maxDisparity
    );


    renkliKaydet(
        ssdDisparity,
        klasor + "02_SSD.png",
        maxDisparity
    );


    renkliKaydet(
        znccDisparity,
        klasor + "03_ZNCC.png",
        maxDisparity
    );


    // Sureleri txt dosyasina yaz
    ofstream dosya(
        klasor + "sureler.txt"
    );


    dosya
        << "SAD: "
        << sadSure
        << " ms"
        << endl;


    dosya
        << "SSD: "
        << ssdSure
        << " ms"
        << endl;


    dosya
        << "ZNCC: "
        << znccSure
        << " ms"
        << endl;


    dosya.close();


    cout << endl;

    cout << "Tum sonuclar kaydedildi."
         << endl;


    return 0;
}
