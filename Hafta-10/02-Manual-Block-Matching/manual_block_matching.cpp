
#include <iostream>
#include <opencv2/opencv.hpp>
#include <climits>
#include <cmath>

using namespace std;
using namespace cv;


// SAD ile manuel block matching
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

    int yarim = blokBoyutu / 2;


    for (int y = yarim;
         y < sol.rows - yarim;
         y++)
    {
        for (int x = maxDisparity + yarim;
             x < sol.cols - yarim;
             x++)
        {
            int enIyiDisparity = 0;
            int enKucukSAD = INT_MAX;


            // Olası disparity degerlerini dene
            for (int d = 0;
                 d < maxDisparity;
                 d++)
            {
                int sad = 0;


                // Bloklari karsilastir
                for (int ky = -yarim;
                     ky <= yarim;
                     ky++)
                {
                    for (int kx = -yarim;
                         kx <= yarim;
                         kx++)
                    {
                        int solDeger =
                            sol.at<uchar>(
                                y + ky,
                                x + kx
                            );

                        int sagDeger =
                            sag.at<uchar>(
                                y + ky,
                                x - d + kx
                            );

                        sad += abs(
                            solDeger - sagDeger
                        );
                    }
                }


                // En dusuk SAD = en iyi eslesme
                if (sad < enKucukSAD)
                {
                    enKucukSAD = sad;
                    enIyiDisparity = d;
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


int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-10/02-Manual-Block-Matching/";


    Mat sol = imread(
        klasor + "input/sol.png",
        IMREAD_GRAYSCALE
    );

    Mat sag = imread(
        klasor + "input/sag.png",
        IMREAD_GRAYSCALE
    );


    if (sol.empty() || sag.empty())
    {
        cout << "HATA: Resimler okunamadi!" << endl;
        return 1;
    }


    cout << "Sol goruntu: "
         << sol.cols << "x" << sol.rows
         << endl;

    cout << "Sag goruntu: "
         << sag.cols << "x" << sag.rows
         << endl;


    // Hesaplama cok uzun surmesin
    resize(
        sol,
        sol,
        Size(320, 240)
    );

    resize(
        sag,
        sag,
        Size(320, 240)
    );


    int blokBoyutu = 7;
    int maxDisparity = 16;


    cout << "Manuel block matching basladi..."
         << endl;


    TickMeter sure;

    sure.start();


    Mat disparity = blokEslestirme(
        sol,
        sag,
        blokBoyutu,
        maxDisparity
    );


    sure.stop();


    cout << "Block matching tamamlandi."
         << endl;


    // Ham disparity kaydet
    bool kayit1 = imwrite(
        klasor + "manual_disparity_gray.png",
        disparity
    );


    // 0-255 araligina getir
    Mat normalizeDisparity;

    disparity.convertTo(
        normalizeDisparity,
        CV_8U,
        255.0 / (maxDisparity - 1)
    );


    // Renkli disparity
    Mat renkli;

    applyColorMap(
        normalizeDisparity,
        renkli,
        COLORMAP_JET
    );


    bool kayit2 = imwrite(
        klasor + "manual_disparity_color.png",
        renkli
    );


    cout << "Blok boyutu: "
         << blokBoyutu << "x"
         << blokBoyutu << endl;

    cout << "Maksimum disparity: "
         << maxDisparity << endl;

    cout << "Dongu suresi: "
         << sure.getTimeMilli()
         << " ms" << endl;

    cout << "Gray kayit: "
         << kayit1 << endl;

    cout << "Color kayit: "
         << kayit2 << endl;


    return 0;
}
