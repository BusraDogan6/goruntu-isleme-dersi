
#include <iostream>
#include <opencv2/opencv.hpp>
#include <climits>
#include <cmath>

using namespace std;
using namespace cv;


// --------------------------------------------------
// SAD: Sum of Absolute Differences
// --------------------------------------------------

int blokSAD(
    const Mat& sol,
    const Mat& sag,
    int y,
    int xSol,
    int xSag,
    int yari
)
{
    int sad = 0;

    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            int solDeger =
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                );

            int sagDeger =
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                );

            sad += abs(
                solDeger - sagDeger
            );
        }
    }

    return sad;
}


// --------------------------------------------------
// KENDI BLOCK MATCHING FONKSIYONUMUZ
// --------------------------------------------------

Mat blokEslestirme(
    const Mat& sol,
    const Mat& sag,
    int blokBoyutu,
    int maxDisparity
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
            int enKucukSAD =
                INT_MAX;

            int enIyiDisparity =
                0;


            // Sag goruntude farkli yatay
            // kaymalari tek tek dene
            for (int d = 0;
                 d < maxDisparity;
                 d++)
            {
                int xSag =
                    x - d;


                int sad =
                    blokSAD(
                        sol,
                        sag,
                        y,
                        x,
                        xSag,
                        yari
                    );


                if (sad < enKucukSAD)
                {
                    enKucukSAD =
                        sad;

                    enIyiDisparity =
                        d;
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


// --------------------------------------------------
// MAIN
// --------------------------------------------------

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-10/02-Manual-Block-Matching/";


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
        cout << "HATA: Sol ve sag goruntu ayni boyutta olmali!"
             << endl;

        return 1;
    }


    cout << "Goruntu boyutu: "
         << sol.cols
         << " x "
         << sol.rows
         << endl;


    // Kucuk blok = daha ham ve gurultulu sonuc
    int blokBoyutu = 3;

    // Aranacak maksimum yatay kayma
    int maxDisparity = 64;


    cout << "Manuel block matching basladi..."
         << endl;


    TickMeter zaman;

    zaman.start();


    Mat disparity =
        blokEslestirme(
            sol,
            sag,
            blokBoyutu,
            maxDisparity
        );


    zaman.stop();


    cout << "Block matching tamamlandi."
         << endl;


    // Ham disparity
    imwrite(
        klasor +
        "manual_disparity_gray.png",
        disparity
    );


    // Disparity degerlerini
    // goruntulemek icin 0-255'e yay
    Mat disparityNormal;

    disparity.convertTo(
        disparityNormal,
        CV_8U,
        255.0 / (maxDisparity - 1)
    );


    // JET renk haritasi
    Mat disparityRenkli;

    applyColorMap(
        disparityNormal,
        disparityRenkli,
        COLORMAP_JET
    );


    // Hesaplanmayan sol bolgeyi siyah yap
    disparityRenkli(
        Rect(
            0,
            0,
            maxDisparity + blokBoyutu / 2,
            disparityRenkli.rows
        )
    ).setTo(
        Scalar(0, 0, 0)
    );


    imwrite(
        klasor +
        "manual_disparity_color.png",
        disparityRenkli
    );


    cout << endl;

    cout << "Blok boyutu: "
         << blokBoyutu
         << "x"
         << blokBoyutu
         << endl;


    cout << "Maksimum disparity: "
         << maxDisparity
         << endl;


    cout << "Islem suresi: "
         << zaman.getTimeMilli()
         << " ms"
         << endl;


    cout << endl;

    cout << "StereoBM kullanilmadi."
         << endl;

    cout << "Disparity kendi SAD block matching fonksiyonumuzla hesaplandi."
         << endl;


    return 0;
}
