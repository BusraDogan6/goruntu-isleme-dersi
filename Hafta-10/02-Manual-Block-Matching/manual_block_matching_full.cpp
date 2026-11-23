
#include <iostream>
#include <opencv2/opencv.hpp>
#include <climits>
#include <cmath>

using namespace std;
using namespace cv;


// Manuel SAD Block Matching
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


            for (int d = 0;
                 d < maxDisparity;
                 d++)
            {
                int sad = 0;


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
        cout << "HATA: Goruntuler okunamadi!" << endl;
        return 1;
    }


    if (sol.size() != sag.size())
    {
        cout << "HATA: Sol ve sag goruntu ayni boyutta degil!"
             << endl;

        return 1;
    }


    cout << "Orijinal cozunurluk: "
         << sol.cols
         << " x "
         << sol.rows
         << endl;


    // RESIZE YOK
    int blokBoyutu = 7;
    int maxDisparity = 48;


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


    // Ham disparity
    imwrite(
        klasor +
        "manual_disparity_full_gray.png",
        disparity
    );


    // 0-255 araligina getir
    Mat normal;

    disparity.convertTo(
        normal,
        CV_8U,
        255.0 / (maxDisparity - 1)
    );


    // Renkli gosterim
    Mat renkli;

    applyColorMap(
        normal,
        renkli,
        COLORMAP_JET
    );


    imwrite(
        klasor +
        "manual_disparity_full_color.png",
        renkli
    );


    cout << "Blok boyutu: "
         << blokBoyutu
         << "x"
         << blokBoyutu
         << endl;


    cout << "Maksimum disparity: "
         << maxDisparity
         << endl;


    cout << "Islem suresi: "
         << sure.getTimeMilli()
         << " ms"
         << endl;


    cout << "Sonuclar kaydedildi."
         << endl;


    return 0;
}
