
#include <iostream>
#include <fstream>
#include <opencv2/opencv.hpp>
#include <opencv2/features2d.hpp>

using namespace std;
using namespace cv;

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/Hafta-11/04-SIFT/";

    // Resmi oku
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

    // SIFT olustur
    // En fazla 800 guclu oznitelik noktasi
    Ptr<SIFT> sift = SIFT::create(800);

    // Anahtar noktalar
    vector<KeyPoint> noktalar;

    // Her noktanin 128 boyutlu ozniteligi
    Mat oznitelikler;

    // Sadece SIFT hesaplama suresi
    TickMeter zaman;
    zaman.start();

    sift->detectAndCompute(
        gri,
        noArray(),
        noktalar,
        oznitelikler
    );

    zaman.stop();

    // Anahtar noktalari resimde goster
    Mat sonuc;

    drawKeypoints(
        resim,
        noktalar,
        sonuc,
        Scalar(0, 255, 0),
        DrawMatchesFlags::DRAW_RICH_KEYPOINTS
    );

    // Goruntuleri kaydet
    bool kayit1 = imwrite(
        klasor + "01_gri.png",
        gri
    );

    bool kayit2 = imwrite(
        klasor + "02_sift_noktalar.png",
        sonuc
    );

    // Oznitelikleri CSV dosyasina kaydet
    ofstream dosya(
        klasor + "sift_oznitellikleri.csv"
    );

    dosya << "x,y,boyut,aci";

    for (int j = 0; j < 128; j++)
    {
        dosya << ",ozellik_" << j;
    }

    dosya << endl;

    for (int i = 0; i < (int)noktalar.size(); i++)
    {
        dosya
            << noktalar[i].pt.x << ","
            << noktalar[i].pt.y << ","
            << noktalar[i].size << ","
            << noktalar[i].angle;

        for (int j = 0; j < oznitelikler.cols; j++)
        {
            dosya << ","
                  << oznitelikler.at<float>(i, j);
        }

        dosya << endl;
    }

    dosya.close();

    cout << "SIFT tamamlandi." << endl;

    cout << "Resim boyutu: "
         << resim.cols << " x " << resim.rows
         << endl;

    cout << "Bulunan anahtar nokta: "
         << noktalar.size()
         << endl;

    cout << "Oznitelik matrisi: "
         << oznitelikler.rows
         << " x "
         << oznitelikler.cols
         << endl;

    cout << "SIFT hesaplama suresi: "
         << zaman.getTimeMilli()
         << " ms"
         << endl;

    cout << "Goruntuler kaydedildi: "
         << (kayit1 && kayit2)
         << endl;

    return (kayit1 && kayit2) ? 0 : 1;
}
