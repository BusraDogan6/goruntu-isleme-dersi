#include <opencv2/opencv.hpp>
#include <opencv2/ml.hpp>
#include <iostream>
#include <fstream>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <filesystem>
#include <stdexcept>
#include <sstream>

using namespace std;
using namespace cv;
namespace fs = std::filesystem;

const int SINIF_SAYISI = 5;
const array<int, 3> KLER = {1, 3, 5};

const array<string, 5> SINIFLAR = {
    "airplanes", "Motorbikes", "watch",
    "bonsai", "butterfly"
};

struct Komsu {
    double uzaklik;
    int indeks;
};

bool dahaYakin(const Komsu& a, const Komsu& b) {
    if (a.uzaklik != b.uzaklik)
        return a.uzaklik < b.uzaklik;
    return a.indeks < b.indeks;
}

// Kendi yazdigimiz K-NN oylama fonksiyonu
int sinifTahminEt(
    const vector<Komsu>& komsular,
    const Mat& etiketler,
    int k
) {
    array<int, SINIF_SAYISI> oylar = {};
    array<double, SINIF_SAYISI> toplamUzaklik = {};

    for (int i = 0; i < k; i++) {
        int sinif = etiketler.at<int>(
            komsular[i].indeks, 0
        );

        oylar[sinif]++;
        toplamUzaklik[sinif] +=
            komsular[i].uzaklik;
    }

    int enIyi = -1;

    for (int s = 0; s < SINIF_SAYISI; s++) {
        if (oylar[s] == 0) continue;

        if (enIyi == -1 ||
            oylar[s] > oylar[enIyi] ||
            (oylar[s] == oylar[enIyi] &&
             toplamUzaklik[s] <
             toplamUzaklik[enIyi]) ||
            (oylar[s] == oylar[enIyi] &&
             toplamUzaklik[s] ==
             toplamUzaklik[enIyi] &&
             s < enIyi)) {
            enIyi = s;
        }
    }

    return enIyi;
}

int dogruSayisi(
    const vector<int>& tahmin,
    const Mat& gercek
) {
    int dogru = 0;

    for (int i = 0; i < gercek.rows; i++)
        if (tahmin[i] == gercek.at<int>(i, 0))
            dogru++;

    return dogru;
}

int main() {
    try {
        fs::path kaynak =
            "/content/Hafta-14/Gorev-2";
        fs::path hedef =
            "/content/Hafta-14/Gorev-3";

        // Gorev 2 matrislerini oku
        FileStorage egitim(
            (kaynak / "egitim.yml.gz").string(),
            FileStorage::READ
        );
        FileStorage test(
            (kaynak / "test.yml.gz").string(),
            FileStorage::READ
        );

        if (!egitim.isOpened() || !test.isOpened())
            throw runtime_error(
                "Oznitelik dosyalari acilamadi!"
            );

        Mat Xegitim, yegitim, Xtest, ytest;

        egitim["features"] >> Xegitim;
        egitim["labels"] >> yegitim;

        test["features"] >> Xtest;
        test["labels"] >> ytest;

        egitim.release();
        test.release();

        if (Xegitim.type() != CV_32F ||
            Xtest.type() != CV_32F ||
            yegitim.type() != CV_32S ||
            ytest.type() != CV_32S)
            throw runtime_error("Veri turleri hatali!");

        if (Xegitim.rows != 344 ||
            Xtest.rows != 147 ||
            Xegitim.cols != 8404 ||
            Xtest.cols != 8404)
            throw runtime_error("Matris boyutlari hatali!");

        for (int i = 0; i < yegitim.rows; i++)
            if (yegitim.at<int>(i,0) < 0 ||
                yegitim.at<int>(i,0) >= SINIF_SAYISI)
                throw runtime_error("Egitim etiketi hatali!");

        for (int i = 0; i < ytest.rows; i++)
            if (ytest.at<int>(i,0) < 0 ||
                ytest.at<int>(i,0) >= SINIF_SAYISI)
                throw runtime_error("Test etiketi hatali!");

        cout << "GOREV 3 - K-NN SINIFLANDIRMA\n\n";
        cout << "Egitim: " << Xegitim.rows << endl;
        cout << "Test: " << Xtest.rows << endl;
        cout << "Oznitelik: " << Xegitim.cols << endl;

        int nTest = Xtest.rows;
        int nTrain = Xegitim.rows;
        int boyut = Xegitim.cols;

        // Her test goruntusu icin tahminler
        array<vector<vector<int>>, 3> kendi;

        // 0: Oklid, 1: Kosinus, 2: Manhattan
        for (int m = 0; m < 3; m++) {
            kendi[m].resize(3);
            for (int ki = 0; ki < 3; ki++)
                kendi[m][ki].resize(nTest);
        }

        // Kosinus icin vektor normlari
        vector<double> normEgitim(nTrain);
        vector<double> normTest(nTest);

        for (int j = 0; j < nTrain; j++) {
            const float* a = Xegitim.ptr<float>(j);
            double kare = 0;

            for (int d = 0; d < boyut; d++)
                kare += (double)a[d] * a[d];

            normEgitim[j] = sqrt(kare);
        }

        for (int i = 0; i < nTest; i++) {
            const float* a = Xtest.ptr<float>(i);
            double kare = 0;

            for (int d = 0; d < boyut; d++)
                kare += (double)a[d] * a[d];

            normTest[i] = sqrt(kare);
        }

        cout << "\nKendi K-NN algoritmamiz calisiyor...\n";

        // Her test goruntusunu egitimle karsilastir
        for (int i = 0; i < nTest; i++) {
            array<vector<Komsu>, 3> komsular;

            for (auto& liste : komsular)
                liste.reserve(nTrain);

            const float* a = Xtest.ptr<float>(i);

            for (int j = 0; j < nTrain; j++) {
                const float* b = Xegitim.ptr<float>(j);

                double oklidKare = 0;
                double manhattan = 0;
                double noktasalCarpim = 0;

                // Uzakliklari kendimiz hesapliyoruz
                for (int d = 0; d < boyut; d++) {
                    double fark =
                        (double)a[d] - b[d];

                    oklidKare += fark * fark;
                    manhattan += abs(fark);
                    noktasalCarpim +=
                        (double)a[d] * b[d];
                }

                double bolen =
                    normTest[i] * normEgitim[j];

                double kosinusUzakligi =
                    bolen > 0
                    ? 1.0 - noktasalCarpim / bolen
                    : 1.0;

                komsular[0].push_back({
                    oklidKare, j
                });
                komsular[1].push_back({
                    kosinusUzakligi, j
                });
                komsular[2].push_back({
                    manhattan, j
                });
            }

            // En yakin 5 komsuyu bul
            for (int m = 0; m < 3; m++) {
                partial_sort(
                    komsular[m].begin(),
                    komsular[m].begin() + 5,
                    komsular[m].end(),
                    dahaYakin
                );

                for (int ki = 0; ki < 3; ki++) {
                    kendi[m][ki][i] = sinifTahminEt(
                        komsular[m],
                        yegitim,
                        KLER[ki]
                    );
                }
            }
        }

        cout << "Kendi K-NN tamamlandi.\n";

        // OpenCV KNearest
        cout << "\nOpenCV KNearest calisiyor...\n";

        Ptr<ml::KNearest> knn =
            ml::KNearest::create();

        knn->setIsClassifier(true);
        knn->setAlgorithmType(
            ml::KNearest::BRUTE_FORCE
        );
        knn->setDefaultK(5);

        if (!knn->train(
                Xegitim, ml::ROW_SAMPLE, yegitim))
            throw runtime_error(
                "OpenCV KNearest egitilemedi!"
            );

        array<vector<int>, 3> opencvTahmin;

        for (int ki = 0; ki < 3; ki++) {
            Mat sonuc;

            knn->findNearest(
                Xtest, KLER[ki], sonuc
            );

            opencvTahmin[ki].resize(nTest);

            for (int i = 0; i < nTest; i++)
                opencvTahmin[ki][i] =
                    cvRound(sonuc.at<float>(i,0));
        }

        // Sonuclari CSV'ye yaz
        ofstream rapor(
            hedef / "sonuclar.csv"
        );

        if (!rapor)
            throw runtime_error("Rapor yazilamadi!");

        rapor << "algoritma,k,dogru,toplam,"
                 "dogruluk_yuzde\n";

        const array<string, 3> metrikler = {
            "Kendi_Oklid",
            "Kendi_Kosinus",
            "Kendi_Manhattan"
        };

        cout << "\n";
        cout << left << setw(22) << "ALGORITMA"
             << setw(6) << "K"
             << setw(11) << "DOGRU"
             << "DOGRULUK (%)\n";

        cout << string(55, '-') << "\n";

        auto sonucuYaz = [&](const string& ad,
                              int k,
                              const vector<int>& tahmin) {
            int dogru = dogruSayisi(
                tahmin, ytest
            );

            double oran =
                100.0 * dogru / nTest;

            cout << left << setw(22) << ad
                 << setw(6) << k
                 << setw(11) << dogru
                 << fixed << setprecision(2)
                 << oran << "\n";

            rapor << ad << "," << k << ","
                  << dogru << "," << nTest << ","
                  << fixed << setprecision(4)
                  << oran << "\n";
        };

        for (int ki = 0; ki < 3; ki++) {
            for (int m = 0; m < 3; m++)
                sonucuYaz(
                    metrikler[m],
                    KLER[ki],
                    kendi[m][ki]
                );

            sonucuYaz(
                "OpenCV_KNearest",
                KLER[ki],
                opencvTahmin[ki]
            );
        }

        rapor.close();

        // Her resim icin ayrintili tahminleri sakla
        ofstream tahminDosyasi(
            hedef / "tahminler.csv"
        );

        tahminDosyasi
            << "test_indeksi,gercek_etiket,"
               "k1_kendi_oklid,k3_kendi_oklid,"
               "k5_kendi_oklid,"
               "k1_opencv,k3_opencv,k5_opencv,"
               "k1_kendi_kosinus,k3_kendi_kosinus,"
               "k5_kendi_kosinus,"
               "k1_kendi_manhattan,k3_kendi_manhattan,"
               "k5_kendi_manhattan\n";

        for (int i = 0; i < nTest; i++) {
            tahminDosyasi
                << i << ","
                << ytest.at<int>(i,0);

            for (int ki = 0; ki < 3; ki++)
                tahminDosyasi << ","
                    << kendi[0][ki][i];

            for (int ki = 0; ki < 3; ki++)
                tahminDosyasi << ","
                    << opencvTahmin[ki][i];

            for (int ki = 0; ki < 3; ki++)
                tahminDosyasi << ","
                    << kendi[1][ki][i];

            for (int ki = 0; ki < 3; ki++)
                tahminDosyasi << ","
                    << kendi[2][ki][i];

            tahminDosyasi << "\n";
        }

        tahminDosyasi.close();

        cout << "\nKENDI OKLID / OPENCV UYUMU:\n";

        for (int ki = 0; ki < 3; ki++) {
            int ayni = 0;

            for (int i = 0; i < nTest; i++)
                if (kendi[0][ki][i] ==
                    opencvTahmin[ki][i])
                    ayni++;

            cout << "k=" << KLER[ki]
                 << ": " << ayni
                 << "/" << nTest << " ayni tahmin\n";
        }

        cout << "\nGOREV 3 BASARIYLA TAMAMLANDI!\n";
        return 0;

    } catch (const exception& e) {
        cerr << "HATA: " << e.what() << "\n";
        return 1;
    }
}
