
#include <iostream>
#include <opencv2/opencv.hpp>

using namespace std;
using namespace cv;


// Manuel LBP fonksiyonumuz
Mat lbpHesapla(const Mat& gri)
{
    Mat sonuc(
        gri.rows,
        gri.cols,
        CV_8UC1,
        Scalar(0)
    );

    // Sol ustten baslayip saat yonunde
    // 8 komsunun konumlari
    int dy[8] = {-1, -1, -1, 0, 1, 1, 1, 0};
    int dx[8] = {-1,  0,  1, 1, 1, 0,-1,-1};


    // Sinir piksellerini atliyoruz
    for (int y = 1; y < gri.rows - 1; y++)
    {
        for (int x = 1; x < gri.cols - 1; x++)
        {
            int merkez = gri.at<uchar>(y, x);

            int lbp = 0;

            // 8 komsuyu tek tek kontrol et
            for (int i = 0; i < 8; i++)
            {
                int komsu = gri.at<uchar>(
                    y + dy[i],
                    x + dx[i]
                );

                // Komsu merkezden buyuk veya esitse 1
                if (komsu >= merkez)
                {
                    lbp += (1 << i);
                }
            }

            sonuc.at<uchar>(y, x) = lbp;
        }
    }

    return sonuc;
}


int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-11/02-LBP/";

    Mat resim = imread(
        klasor + "input/girdi.png",
        IMREAD_COLOR
    );

    if (resim.empty())
    {
        cout << "HATA: Resim okunamadi!" << endl;
        return 1;
    }

    // Gri tona cevir
    Mat gri;

    cvtColor(
        resim,
        gri,
        COLOR_BGR2GRAY
    );

    // Sadece LBP hesaplama suresini olc
    TickMeter zaman;

    zaman.start();

    Mat lbp = lbpHesapla(gri);

    zaman.stop();


    // Goruntuleri kaydet
    bool kayit1 = imwrite(
        klasor + "01_gri.png",
        gri
    );

    bool kayit2 = imwrite(
        klasor + "02_lbp_oznitellik.png",
        lbp
    );


    cout << "LBP islemi tamamlandi." << endl;

    cout << "Goruntu boyutu: "
         << gri.cols << " x " << gri.rows << endl;

    cout << "Komsuluk boyutu: 3x3" << endl;

    cout << "Komsu piksel sayisi: 8" << endl;

    cout << "LBP deger araligi: 0-255" << endl;

    cout << "LBP hesaplama suresi: "
         << zaman.getTimeMilli() << " ms" << endl;

    cout << "Dosyalar kaydedildi: "
         << (kayit1 && kayit2) << endl;

    return (kayit1 && kayit2) ? 0 : 1;
}
