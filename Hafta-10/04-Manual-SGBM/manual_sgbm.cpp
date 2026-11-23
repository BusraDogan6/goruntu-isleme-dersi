
#include <iostream>
#include <opencv2/opencv.hpp>
#include <vector>
#include <algorithm>
#include <climits>

using namespace std;
using namespace cv;


// --------------------------------------------------
// INDEX
// Cost volume icinde (y,x,d) konumunu bulur
// --------------------------------------------------

int index3D(
    int y,
    int x,
    int d,
    int genislik,
    int D
)
{
    return (y * genislik + x) * D + d;
}


// --------------------------------------------------
// 3x3 SAD ESLESME MALIYETI
// --------------------------------------------------

int SAD(
    const Mat& sol,
    const Mat& sag,
    int y,
    int xSol,
    int xSag,
    int yari
)
{
    int toplam = 0;

    for (int ky = -yari; ky <= yari; ky++)
    {
        for (int kx = -yari; kx <= yari; kx++)
        {
            int a =
                sol.at<uchar>(
                    y + ky,
                    xSol + kx
                );

            int b =
                sag.at<uchar>(
                    y + ky,
                    xSag + kx
                );

            toplam += abs(a - b);
        }
    }

    return toplam;
}


// --------------------------------------------------
// COST VOLUME OLUSTUR
// Her piksel + her disparity icin SAD hesapla
// --------------------------------------------------

vector<int> costVolumeOlustur(
    const Mat& sol,
    const Mat& sag,
    int maxDisparity,
    int blokBoyutu
)
{
    int H = sol.rows;
    int W = sol.cols;
    int D = maxDisparity;

    int yari = blokBoyutu / 2;

    const int BUYUK = 1000000;


    vector<int> cost(
        H * W * D,
        BUYUK
    );


    for (int y = yari;
         y < H - yari;
         y++)
    {
        for (int x = yari;
             x < W - yari;
             x++)
        {
            for (int d = 0;
                 d < D;
                 d++)
            {
                int xSag =
                    x - d;


                if (xSag - yari < 0)
                    continue;


                cost[
                    index3D(
                        y,
                        x,
                        d,
                        W,
                        D
                    )
                ] =
                    SAD(
                        sol,
                        sag,
                        y,
                        x,
                        xSag,
                        yari
                    );
            }
        }
    }


    return cost;
}


// --------------------------------------------------
// SOLDAN SAGA MALIYET TOPLAMA
// --------------------------------------------------

void soldanSaga(
    const vector<int>& C,
    vector<int>& S,
    int H,
    int W,
    int D,
    int P1,
    int P2
)
{
    const int BUYUK = 100000000;

    vector<int> onceki(D);
    vector<int> simdiki(D);


    for (int y = 0; y < H; y++)
    {
        // Ilk sutun
        for (int d = 0; d < D; d++)
        {
            onceki[d] =
                C[index3D(y, 0, d, W, D)];

            S[index3D(y, 0, d, W, D)] +=
                onceki[d];
        }


        for (int x = 1; x < W; x++)
        {
            int minOnceki =
                *min_element(
                    onceki.begin(),
                    onceki.end()
                );


            for (int d = 0; d < D; d++)
            {
                int ayni =
                    onceki[d];


                int eksiBir =
                    d > 0
                    ? onceki[d - 1] + P1
                    : BUYUK;


                int artiBir =
                    d < D - 1
                    ? onceki[d + 1] + P1
                    : BUYUK;


                int buyukDegisim =
                    minOnceki + P2;


                int enIyi =
                    min(
                        min(ayni, eksiBir),
                        min(artiBir, buyukDegisim)
                    );


                simdiki[d] =
                    C[index3D(y, x, d, W, D)]
                    + enIyi
                    - minOnceki;


                S[index3D(y, x, d, W, D)] +=
                    simdiki[d];
            }


            onceki.swap(
                simdiki
            );
        }
    }
}


// --------------------------------------------------
// SAGDAN SOLA
// --------------------------------------------------

void sagdanSola(
    const vector<int>& C,
    vector<int>& S,
    int H,
    int W,
    int D,
    int P1,
    int P2
)
{
    const int BUYUK = 100000000;

    vector<int> onceki(D);
    vector<int> simdiki(D);


    for (int y = 0; y < H; y++)
    {
        for (int d = 0; d < D; d++)
        {
            onceki[d] =
                C[index3D(y, W - 1, d, W, D)];

            S[index3D(y, W - 1, d, W, D)] +=
                onceki[d];
        }


        for (int x = W - 2; x >= 0; x--)
        {
            int minOnceki =
                *min_element(
                    onceki.begin(),
                    onceki.end()
                );


            for (int d = 0; d < D; d++)
            {
                int ayni =
                    onceki[d];

                int eksiBir =
                    d > 0
                    ? onceki[d - 1] + P1
                    : BUYUK;

                int artiBir =
                    d < D - 1
                    ? onceki[d + 1] + P1
                    : BUYUK;

                int buyukDegisim =
                    minOnceki + P2;


                int enIyi =
                    min(
                        min(ayni, eksiBir),
                        min(artiBir, buyukDegisim)
                    );


                simdiki[d] =
                    C[index3D(y, x, d, W, D)]
                    + enIyi
                    - minOnceki;


                S[index3D(y, x, d, W, D)] +=
                    simdiki[d];
            }


            onceki.swap(
                simdiki
            );
        }
    }
}


// --------------------------------------------------
// YUKARIDAN ASAGI
// --------------------------------------------------

void yukaridanAsagi(
    const vector<int>& C,
    vector<int>& S,
    int H,
    int W,
    int D,
    int P1,
    int P2
)
{
    const int BUYUK = 100000000;

    vector<int> onceki(D);
    vector<int> simdiki(D);


    for (int x = 0; x < W; x++)
    {
        for (int d = 0; d < D; d++)
        {
            onceki[d] =
                C[index3D(0, x, d, W, D)];

            S[index3D(0, x, d, W, D)] +=
                onceki[d];
        }


        for (int y = 1; y < H; y++)
        {
            int minOnceki =
                *min_element(
                    onceki.begin(),
                    onceki.end()
                );


            for (int d = 0; d < D; d++)
            {
                int ayni =
                    onceki[d];

                int eksiBir =
                    d > 0
                    ? onceki[d - 1] + P1
                    : BUYUK;

                int artiBir =
                    d < D - 1
                    ? onceki[d + 1] + P1
                    : BUYUK;

                int buyukDegisim =
                    minOnceki + P2;


                int enIyi =
                    min(
                        min(ayni, eksiBir),
                        min(artiBir, buyukDegisim)
                    );


                simdiki[d] =
                    C[index3D(y, x, d, W, D)]
                    + enIyi
                    - minOnceki;


                S[index3D(y, x, d, W, D)] +=
                    simdiki[d];
            }


            onceki.swap(
                simdiki
            );
        }
    }
}


// --------------------------------------------------
// ASAGIDAN YUKARI
// --------------------------------------------------

void asagidanYukari(
    const vector<int>& C,
    vector<int>& S,
    int H,
    int W,
    int D,
    int P1,
    int P2
)
{
    const int BUYUK = 100000000;

    vector<int> onceki(D);
    vector<int> simdiki(D);


    for (int x = 0; x < W; x++)
    {
        for (int d = 0; d < D; d++)
        {
            onceki[d] =
                C[index3D(
                    H - 1,
                    x,
                    d,
                    W,
                    D
                )];

            S[index3D(
                H - 1,
                x,
                d,
                W,
                D
            )] += onceki[d];
        }


        for (int y = H - 2; y >= 0; y--)
        {
            int minOnceki =
                *min_element(
                    onceki.begin(),
                    onceki.end()
                );


            for (int d = 0; d < D; d++)
            {
                int ayni =
                    onceki[d];

                int eksiBir =
                    d > 0
                    ? onceki[d - 1] + P1
                    : BUYUK;

                int artiBir =
                    d < D - 1
                    ? onceki[d + 1] + P1
                    : BUYUK;

                int buyukDegisim =
                    minOnceki + P2;


                int enIyi =
                    min(
                        min(ayni, eksiBir),
                        min(artiBir, buyukDegisim)
                    );


                simdiki[d] =
                    C[index3D(y, x, d, W, D)]
                    + enIyi
                    - minOnceki;


                S[index3D(y, x, d, W, D)] +=
                    simdiki[d];
            }


            onceki.swap(
                simdiki
            );
        }
    }
}


// --------------------------------------------------
// KENDI SGBM FONKSIYONUMUZ
// --------------------------------------------------

Mat kendiSGBM(
    const Mat& sol,
    const Mat& sag,
    int blokBoyutu,
    int maxDisparity,
    int P1,
    int P2
)
{
    int H = sol.rows;
    int W = sol.cols;
    int D = maxDisparity;


    cout << "Cost volume hesaplaniyor..."
         << endl;


    vector<int> C =
        costVolumeOlustur(
            sol,
            sag,
            D,
            blokBoyutu
        );


    vector<int> S(
        H * W * D,
        0
    );


    cout << "4 yonde maliyet toplaniyor..."
         << endl;


    soldanSaga(
        C, S,
        H, W, D,
        P1, P2
    );


    sagdanSola(
        C, S,
        H, W, D,
        P1, P2
    );


    yukaridanAsagi(
        C, S,
        H, W, D,
        P1, P2
    );


    asagidanYukari(
        C, S,
        H, W, D,
        P1, P2
    );


    Mat disparity(
        H,
        W,
        CV_8UC1,
        Scalar(0)
    );


    // Her piksel icin
    // en dusuk toplam maliyeti sec
    for (int y = 0; y < H; y++)
    {
        for (int x = 0; x < W; x++)
        {
            int enIyiD = 0;

            int enKucuk =
                INT_MAX;


            for (int d = 0; d < D; d++)
            {
                int deger =
                    S[index3D(
                        y,
                        x,
                        d,
                        W,
                        D
                    )];


                if (deger < enKucuk)
                {
                    enKucuk =
                        deger;

                    enIyiD =
                        d;
                }
            }


            disparity.at<uchar>(
                y,
                x
            ) = enIyiD;
        }
    }


    return disparity;
}


// --------------------------------------------------
// RENKLI KAYDET
// --------------------------------------------------

void kaydet(
    Mat disparity,
    string yol,
    int maxD
)
{
    Mat normal;

    disparity.convertTo(
        normal,
        CV_8U,
        255.0 / (maxD - 1)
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


// --------------------------------------------------
// MAIN
// --------------------------------------------------

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-10/04-Manual-SGBM/";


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
        cout << "Resimler okunamadi!"
             << endl;

        return 1;
    }


    if (sol.size() != sag.size())
    {
        cout << "Boyutlar ayni degil!"
             << endl;

        return 1;
    }


    int blokBoyutu = 3;
    int maxD = 64;


    // ----------------------------------------------
    // 3 FARKLI SMOOTHNESS
    // ----------------------------------------------

    cout << endl;
    cout << "DUSUK SMOOTHNESS" << endl;

    Mat dusuk =
        kendiSGBM(
            sol,
            sag,
            blokBoyutu,
            maxD,
            20,     // P1
            80      // P2
        );


    kaydet(
        dusuk,
        klasor + "01_smoothness_dusuk.png",
        maxD
    );


    cout << endl;
    cout << "ORTA SMOOTHNESS" << endl;

    Mat orta =
        kendiSGBM(
            sol,
            sag,
            blokBoyutu,
            maxD,
            100,    // P1
            400     // P2
        );


    kaydet(
        orta,
        klasor + "02_smoothness_orta.png",
        maxD
    );


    cout << endl;
    cout << "YUKSEK SMOOTHNESS" << endl;

    Mat yuksek =
        kendiSGBM(
            sol,
            sag,
            blokBoyutu,
            maxD,
            300,    // P1
            1200    // P2
        );


    kaydet(
        yuksek,
        klasor + "03_smoothness_yuksek.png",
        maxD
    );


    cout << endl;

    cout << "Tum SGBM sonuclari olusturuldu."
         << endl;


    return 0;
}
