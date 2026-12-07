
#include <iostream>
#include <fstream>
#include <iomanip>
#include <algorithm>
#include <opencv2/opencv.hpp>

using namespace std;
using namespace cv;

int main()
{
    string klasor =
        "/content/goruntu-isleme-dersi/"
        "Hafta-12/01-Template-Matching/";

    // Ana goruntuyu ve sablonu oku
    Mat resim = imread(klasor + "input/girdi.png");
    Mat sablon = imread(klasor + "input/sablon.png");

    if (resim.empty() || sablon.empty())
    {
        cout << "Resim veya sablon bulunamadi!" << endl;
        return 1;
    }

    if (sablon.cols > resim.cols || sablon.rows > resim.rows)
    {
        cout << "Sablon ana goruntuden buyuk olamaz!" << endl;
        return 1;
    }

    // Gri tona cevir
    Mat griResim, griSablon;

    cvtColor(resim, griResim, COLOR_BGR2GRAY);
    cvtColor(sablon, griSablon, COLOR_BGR2GRAY);

    // Eslesme sonuclarinin tutulacagi matris
    Mat eslesme;

    TickMeter zaman;
    zaman.start();

    // OpenCV sablon eslestirme
    matchTemplate(
        griResim,
        griSablon,
        eslesme,
        TM_CCOEFF_NORMED
    );

    // Esik degerimiz
    double esik = 0.88;

    // Gorsellestirme icin kopya
    Mat sonuc = resim.clone();

    // Eslesme matrisinin kopyasi
    Mat kalan = eslesme.clone();

    int bulunan = 0;

    ofstream dosya(klasor + "sonuc/eslesmeler.txt");

    dosya << "Esik: " << esik << endl;

    // Yalnizca bir eslesme degil, tum uygun eslesmeler
    for (int i = 0; i < 50; i++)
    {
        double enYuksek;
        Point konum;

        minMaxLoc(
            kalan,
            nullptr,
            &enYuksek,
            nullptr,
            &konum
        );

        // Benzerlik esigin altindaysa dur
        if (enYuksek < esik)
            break;

        bulunan++;

        // Bulunan nesnenin dikdortgeni
        Rect kutu(
            konum.x,
            konum.y,
            sablon.cols,
            sablon.rows
        );

        rectangle(
            sonuc,
            kutu,
            Scalar(0, 255, 0),
            3
        );

        // Nesne numarasini yaz
        putText(
            sonuc,
            to_string(bulunan),
            Point(konum.x, max(20, konum.y - 8)),
            FONT_HERSHEY_SIMPLEX,
            0.7,
            Scalar(0, 150, 0),
            2
        );

        cout << "Eslesme " << bulunan
             << " - x: " << konum.x
             << ", y: " << konum.y
             << ", skor: " << fixed
             << setprecision(3) << enYuksek
             << endl;

        dosya << "Eslesme " << bulunan
              << " - x: " << konum.x
              << ", y: " << konum.y
              << ", skor: " << enYuksek
              << endl;

        // Ayni nesneyi tekrar saymamak icin
        // eslesme haritasindaki yakin bolgeyi bastir
        int x0 = max(0, konum.x - sablon.cols / 2);
        int y0 = max(0, konum.y - sablon.rows / 2);

        int x1 = min(
            kalan.cols,
            konum.x + sablon.cols / 2 + 1
        );

        int y1 = min(
            kalan.rows,
            konum.y + sablon.rows / 2 + 1
        );

        Rect bastirma(
            x0, y0,
            x1 - x0,
            y1 - y0
        );

        kalan(bastirma).setTo(-1.0f);
    }

    zaman.stop();
    dosya << "Toplam eslesme: " << bulunan << endl;
    dosya.close();

    // Eslesme skorlarini isi haritasina donustur
    Mat skor8, isiHaritasi;

    normalize(
        eslesme, skor8,
        0, 255,
        NORM_MINMAX,
        CV_8U
    );

    applyColorMap(
        skor8,
        isiHaritasi,
        COLORMAP_JET
    );

    // Sonuclari kaydet
    bool kayit1 = imwrite(
        klasor + "sonuc/bulunan_nesneler.png",
        sonuc
    );

    bool kayit2 = imwrite(
        klasor + "sonuc/eslesme_haritasi.png",
        isiHaritasi
    );

    cout << endl;
    cout << "Sablon eslestirme tamamlandi." << endl;
    cout << "Yontem: TM_CCOEFF_NORMED" << endl;
    cout << "Benzerlik esigi: " << esik << endl;
    cout << "Bulunan nesne sayisi: " << bulunan << endl;
    cout << "Islem suresi: "
         << zaman.getTimeMilli() << " ms" << endl;
    cout << "Goruntuler kaydedildi: "
         << (kayit1 && kayit2) << endl;

    return (kayit1 && kayit2) ? 0 : 1;
}
