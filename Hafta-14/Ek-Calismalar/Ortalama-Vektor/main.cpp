#include <opencv2/opencv.hpp>
#include <iostream>
#include <fstream>
#include <vector>
#include <array>
#include <cmath>
#include <iomanip>
#include <limits>
#include <stdexcept>
#include <filesystem>

using namespace std;
using namespace cv;
namespace fs = std::filesystem;

const int SINIF = 5;

const array<string, 5> adlar = {
    "airplanes", "Motorbikes", "watch",
    "bonsai", "butterfly"
};

int main() {
    try {
        fs::path kok = "/content/Hafta-14";
        fs::path kaynak = kok / "Gorev-2";
        fs::path hedef =
            kok / "Gorev-3" / "Deneme-Ortalama-Vektor";

        Mat X, y, T, z;

        {
            FileStorage f(
                (kaynak / "egitim.yml.gz").string(),
                FileStorage::READ
            );
            if (!f.isOpened())
                throw runtime_error("Egitim verisi yok!");

            f["features"] >> X;
            f["labels"] >> y;
        }

        {
            FileStorage f(
                (kaynak / "test.yml.gz").string(),
                FileStorage::READ
            );
            if (!f.isOpened())
                throw runtime_error("Test verisi yok!");

            f["features"] >> T;
            f["labels"] >> z;
        }

        if (X.type() != CV_32F ||
            T.type() != CV_32F ||
            y.type() != CV_32S ||
            z.type() != CV_32S ||
            X.size() != Size(8404,344) ||
            T.size() != Size(8404,147) ||
            y.size() != Size(1,344) ||
            z.size() != Size(1,147))
            throw runtime_error(
                "Matris dogrulamasi basarisiz!"
            );

        if (!checkRange(X) || !checkRange(T))
            throw runtime_error("Gecersiz oznitelik!");

        cout << "ORTALAMA VEKTOR SINIFLANDIRMA\n\n";

        // 1. Her sinifin vektorlerini topla
        // Yuksek duyarlilik icin CV_64F kullan
        Mat ortalama = Mat::zeros(
            SINIF, X.cols, CV_64F
        );

        array<int, SINIF> adet = {};

        for (int i = 0; i < X.rows; i++) {
            int etiket = y.at<int>(i,0);

            if (etiket < 0 || etiket >= SINIF)
                throw runtime_error(
                    "Gecersiz egitim etiketi!"
                );

            adet[etiket]++;

            const float* oz = X.ptr<float>(i);
            double* merkez = ortalama.ptr<double>(etiket);

            for (int j = 0; j < X.cols; j++)
                merkez[j] += oz[j];
        }

        // 2. Her sinifin ortalamasini hesapla
        for (int s = 0; s < SINIF; s++) {
            if (adet[s] == 0)
                throw runtime_error("Bos sinif!");

            double* merkez = ortalama.ptr<double>(s);

            for (int j = 0; j < X.cols; j++)
                merkez[j] /= adet[s];

            cout << adlar[s] << ": "
                 << adet[s] << " egitim goruntusu\n";
        }

        cout << "\n5 ortalama vektor olusturuldu.\n";
        cout << "Her vektorun boyutu: "
             << X.cols << "\n\n";

        // Ortalama vektorleri dosyaya kaydet
        Mat merkezler32;
        ortalama.convertTo(merkezler32, CV_32F);

        {
            FileStorage f(
                (hedef / "ortalama_vektorler.yml.gz").string(),
                FileStorage::WRITE | FileStorage::BASE64
            );
            f << "ortalamalar" << merkezler32;
        }

        // 3. Test goruntulerini siniflandir
        array<Mat,2> karmasiklik = {
            Mat::zeros(5,5,CV_32S),
            Mat::zeros(5,5,CV_32S)
        };

        array<int,2> dogru = {};

        ofstream tahmin(
            hedef / "tahminler.csv"
        );

        if (!tahmin)
            throw runtime_error("CSV yazilamadi!");

        tahmin <<
            "test_indeksi,gercek_etiket,"
            "ortalama_oklid,ortalama_kosinus\n";

        for (int i = 0; i < T.rows; i++) {
            const float* test = T.ptr<float>(i);

            int gercek = z.at<int>(i,0);

            if (gercek < 0 || gercek >= SINIF)
                throw runtime_error(
                    "Gecersiz test etiketi!"
                );

            int tahminOklid = -1;
            int tahminKosinus = -1;

            double minOklid =
                numeric_limits<double>::infinity();

            double minKosinus =
                numeric_limits<double>::infinity();

            double testNorm2 = 0;

            for (int d = 0; d < T.cols; d++)
                testNorm2 += (double)test[d] * test[d];

            // 4. Yalnizca 5 sinif ortalamasi
            // ile karsilastirma yap
            for (int s = 0; s < SINIF; s++) {
                const double* merkez =
                    ortalama.ptr<double>(s);

                double uzaklik2 = 0;
                double noktasal = 0;
                double merkezNorm2 = 0;

                for (int d = 0; d < T.cols; d++) {
                    double fark = test[d] - merkez[d];

                    uzaklik2 += fark * fark;
                    noktasal += test[d] * merkez[d];
                    merkezNorm2 += merkez[d] * merkez[d];
                }

                double bolen =
                    sqrt(testNorm2 * merkezNorm2);

                double kosinus =
                    bolen > 0
                    ? 1.0 - noktasal / bolen
                    : 1.0;

                if (uzaklik2 < minOklid) {
                    minOklid = uzaklik2;
                    tahminOklid = s;
                }

                if (kosinus < minKosinus) {
                    minKosinus = kosinus;
                    tahminKosinus = s;
                }
            }

            if (tahminOklid < 0 ||
                tahminKosinus < 0)
                throw runtime_error(
                    "Tahmin olusturulamadi!"
                );

            if (tahminOklid == gercek)
                dogru[0]++;

            if (tahminKosinus == gercek)
                dogru[1]++;

            karmasiklik[0].at<int>(
                gercek, tahminOklid
            )++;

            karmasiklik[1].at<int>(
                gercek, tahminKosinus
            )++;

            tahmin << i << "," << gercek
                   << "," << tahminOklid
                   << "," << tahminKosinus
                   << "\n";
        }

        tahmin.close();

        // 5. Sonuclari yaz
        ofstream rapor(
            hedef / "sonuclar.csv"
        );

        rapor <<
            "model,dogru,toplam,dogruluk_yuzde\n";

        array<string,2> yontemler = {
            "Ortalama_Oklid",
            "Ortalama_Kosinus"
        };

        for (int m = 0; m < 2; m++) {
            double oran =
                100.0 * dogru[m] / T.rows;

            cout << yontemler[m] << ": "
                 << dogru[m] << "/"
                 << T.rows << " -> %"
                 << fixed << setprecision(2)
                 << oran << "\n";

            rapor << yontemler[m] << ","
                  << dogru[m] << ","
                  << T.rows << ","
                  << fixed << setprecision(4)
                  << oran << "\n";
        }

        rapor.close();

        // 6. Karmasiklik matrislerini kaydet
        ofstream matrisCSV(
            hedef / "karmasiklik_matrisleri.csv"
        );

        matrisCSV <<
            "model,gercek_sinif,"
            "airplanes,Motorbikes,watch,bonsai,butterfly\n";

        for (int m = 0; m < 2; m++) {
            for (int i = 0; i < SINIF; i++) {
                matrisCSV << yontemler[m]
                          << "," << adlar[i];

                for (int j = 0; j < SINIF; j++)
                    matrisCSV << ","
                        << karmasiklik[m].at<int>(i,j);

                matrisCSV << "\n";
            }
        }

        matrisCSV.close();

        cout << "\nTEST VERISI EGITIMDE KULLANILMADI.";
        cout << "\nORTALAMA VEKTOR DENEYI TAMAMLANDI!\n";

        return 0;
    }
    catch (const exception& e) {
        cerr << "HATA: " << e.what() << "\n";
        return 1;
    }
}
