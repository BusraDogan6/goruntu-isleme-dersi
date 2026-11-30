
#include <iostream>
#include <fstream>
#include <vector>
#include <opencv2/opencv.hpp>
#include <opencv2/features2d.hpp>

using namespace std;
using namespace cv;

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/Hafta-11/05-ORB/";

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

    // ORB nesnesini olustur
    // En fazla 800 oznitelik istiyoruz
    Ptr<ORB> orb = ORB::create(800);

    // Anahtar noktalar
    vector<KeyPoint> noktalar;

    // ORB oznitelik matrisi
    Mat oznitelikler;

    // Islem suresini olc
    TickMeter zaman;

    zaman.start();

    // Anahtar noktalari ve oznitelikleri hesapla
    orb->detectAndCompute(
        gri,
        noArray(),
        noktalar,
        oznitelikler
    );

    zaman.stop();

    // 1. Anahtar noktalari normal goster
    Mat normalSonuc;

    drawKeypoints(
        resim,
        noktalar,
        normalSonuc,
        Scalar(0, 255, 0),
        DrawMatchesFlags::DEFAULT
    );

    // 2. Olcek ve yon bilgileriyle goster
    Mat detayliSonuc;

    drawKeypoints(
        resim,
        noktalar,
        detayliSonuc,
        Scalar(0, 255, 0),
        DrawMatchesFlags::DRAW_RICH_KEYPOINTS
    );

    // Goruntuleri kaydet
    bool kayit1 = imwrite(
        klasor + "01_gri.png",
        gri
    );

    bool kayit2 = imwrite(
        klasor + "02_orb_noktalar.png",
        normalSonuc
    );

    bool kayit3 = imwrite(
        klasor + "03_orb_detayli.png",
        detayliSonuc
    );

    // Oznitelikleri CSV dosyasina kaydet
    ofstream dosya(
        klasor + "orb_oznitellikleri.csv"
    );

    dosya << "x,y,boyut,aci";

    for (int j = 0; j < 32; j++)
    {
        dosya << ",bayt_" << j;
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
            // ORB oznitelikleri uchar tipindedir
            int deger = (int)oznitelikler.at<uchar>(i, j);

            dosya << "," << deger;
        }

        dosya << endl;
    }

    dosya.close();

    cout << "ORB islemi tamamlandi." << endl;

    cout << "Goruntu boyutu: "
         << resim.cols << " x "
         << resim.rows << endl;

    cout << "Bulunan anahtar nokta sayisi: "
         << noktalar.size() << endl;

    cout << "Oznitelik matrisi: "
         << oznitelikler.rows << " x "
         << oznitelikler.cols << endl;

    cout << "ORB hesaplama suresi: "
         << zaman.getTimeMilli()
         << " ms" << endl;

    cout << "Goruntuler kaydedildi: "
         << (kayit1 && kayit2 && kayit3)
         << endl;

    return (kayit1 && kayit2 && kayit3) ? 0 : 1;
}
