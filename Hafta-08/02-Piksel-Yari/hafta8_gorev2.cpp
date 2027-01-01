#include <opencv2/opencv.hpp>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
using namespace cv;
using namespace std;
using namespace std::chrono;
namespace fs = std::filesystem;

int main(int argc, char** argv) {
    const fs::path klasorYolu = argc > 1 ? fs::path(argv[1]) : fs::absolute(fs::path(__FILE__)).parent_path();
    const string klasor = klasorYolu.string() + "/";
    const string giris = klasor + "input/girdi.png";
    const string orijinal8k = klasor + "input/girdi_8k.bmp";
    const string cikti = klasor + "yarim_piksel_degerleri_8k.bmp";
    const string rapor = klasor + "sure_8k.txt";
    const Size UHD_8K(7680, 4320);

    Mat kaynak = imread(giris, IMREAD_COLOR);
    if (kaynak.empty()) { cerr << "Girdi okunamadi: " << giris << "\n"; return 1; }

    // Hocanin 8K / 3 kanal / BMP girdi istegi: once 8K bitmap olusturup kaydediyoruz.
    Mat sekizK;
    resize(kaynak, sekizK, UHD_8K, 0, 0, INTER_LINEAR);
    if (sekizK.size() != UHD_8K || sekizK.type() != CV_8UC3) return 2;
    if (!imwrite(orijinal8k, sekizK)) return 3;

    // BMP dosyasini OpenCV ile tekrar ac. Acma suresi kronometreye dahil DEGIL.
    sekizK.release();
    Mat resim = imread(orijinal8k, IMREAD_COLOR);
    if (resim.empty() || resim.size() != UHD_8K || resim.channels() != 3) return 4;
    Mat sonuc = resim.clone();

    // Zaman olcumu yalnizca piksel duzenleme dongulerini kapsar.
    auto baslangic = steady_clock::now();
    for (int y = 0; y < sonuc.rows; ++y) {
        Vec3b* satir = sonuc.ptr<Vec3b>(y);
        for (int x = 0; x < sonuc.cols; ++x) {
            satir[x][0] = static_cast<uchar>(satir[x][0] / 2);
            satir[x][1] = static_cast<uchar>(satir[x][1] / 2);
            satir[x][2] = static_cast<uchar>(satir[x][2] / 2);
        }
    }
    auto bitis = steady_clock::now();
    const double sureMs = duration<double, milli>(bitis - baslangic).count();

    if (!imwrite(cikti, sonuc)) return 5; // Kaydetme suresi de haric.
    // Dogruluk: 3 kanalin her biri tam sayi bolmesiyle ikiye indirilmeli.
    for (int y : {0, resim.rows / 2, resim.rows - 1}) {
        for (int x : {0, resim.cols / 2, resim.cols - 1}) {
            const Vec3b a = resim.at<Vec3b>(y, x);
            const Vec3b b = sonuc.at<Vec3b>(y, x);
            for (int c = 0; c < 3; ++c) if (b[c] != a[c] / 2) return 6;
        }
    }

    // GitHub'a 100 MB'lik BMP'yi yuklemek yerine ufak bir onizleme saklanabilir.
    Mat onizleme;
    resize(sonuc, onizleme, Size(960, 540), 0, 0, INTER_AREA);
    imwrite(klasor + "8k_sonuc_onizleme.png", onizleme);

    ofstream f(rapor);
    f << fixed << setprecision(3);
    f << "Girdi: 7680x4320, 3 kanal, BMP (8K UHD)\n";
    f << "Girdi dosyasi (byte): " << fs::file_size(orijinal8k) << "\n";
    f << "Cikti dosyasi (byte): " << fs::file_size(cikti) << "\n";
    f << "Yalnizca piksel duzenleme suresi (ms): " << sureMs << "\n";
    f << "Acma, olusturma, kaydetme sureye dahil degildir.\n";
    f << "Kontrol: ornek piksel degerleri 2'ye bolundu.\n";
    cout << "8K 7680x4320 / 3 kanal BMP tamamlandi. Sure: "
         << fixed << setprecision(3) << sureMs << " ms\n";
    return 0;
}
