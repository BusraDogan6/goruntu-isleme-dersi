#include <opencv2/opencv.hpp>
#include <opencv2/ml.hpp>
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <algorithm>
#include <cmath>
#include <array>
#include <filesystem>
#include <stdexcept>
#include <iomanip>

using namespace std;
using namespace cv;
namespace fs = std::filesystem;

struct Komsu {
    double uzaklik;
    int indeks;
};

// Kendi K-NN uygulamamız
vector<int> kendimKNN(
    const Mat& X, const Mat& y,
    const Mat& T, int k, string metrik
) {
    vector<int> tahmin;

    for (int i = 0; i < T.rows; i++) {
        vector<Komsu> komsular;
        const float* a = T.ptr<float>(i);

        for (int j = 0; j < X.rows; j++) {
            const float* b = X.ptr<float>(j);

            double uzak = 0;
            double ab = 0, aa = 0, bb = 0;

            for (int d = 0; d < X.cols; d++) {
                double fark = (double)a[d] - b[d];

                if (metrik == "Oklid")
                    uzak += fark * fark;
                else if (metrik == "Manhattan")
                    uzak += abs(fark);
                else {
                    ab += (double)a[d] * b[d];
                    aa += (double)a[d] * a[d];
                    bb += (double)b[d] * b[d];
                }
            }

            if (metrik == "Kosinus")
                uzak = (aa > 0 && bb > 0)
                    ? 1 - ab / sqrt(aa * bb)
                    : 1.0;

            komsular.push_back({uzak, j});
        }

        partial_sort(
            komsular.begin(),
            komsular.begin() + k,
            komsular.end(),
            [](const Komsu& a, const Komsu& b) {
                if (a.uzaklik != b.uzaklik)
                    return a.uzaklik < b.uzaklik;
                return a.indeks < b.indeks;
            }
        );

        array<int, 5> oy = {};
        array<double, 5> toplam = {};

        for (int n = 0; n < k; n++) {
            int label = y.at<int>(
                komsular[n].indeks, 0
            );
            oy[label]++;
            toplam[label] += komsular[n].uzaklik;
        }

        int secim = -1;

        for (int c = 0; c < 5; c++) {
            if (!oy[c]) continue;

            if (secim < 0 ||
                oy[c] > oy[secim] ||
                (oy[c] == oy[secim] &&
                 toplam[c] < toplam[secim]) ||
                (oy[c] == oy[secim] &&
                 toplam[c] == toplam[secim] &&
                 c < secim)) {
                secim = c;
            }
        }

        tahmin.push_back(secim);
    }

    return tahmin;
}

vector<int> siniflandir(
    const string& model,
    const Mat& X,
    const Mat& y,
    const Mat& T,
    const fs::path& g4
) {
    vector<int> p;

    // Kendi K-NN
    if (model.rfind("Kendi_", 0) == 0) {
        size_t konum = model.rfind("_k");

        if (konum == string::npos)
            throw runtime_error("k bulunamadi");

        int k = stoi(model.substr(konum + 2));
        string metrik = model.substr(
            6, konum - 6
        );

        return kendimKNN(X, y, T, k, metrik);
    }

    // OpenCV KNearest
    if (model.rfind("OpenCV_KNearest_k", 0) == 0) {
        int k = stoi(
            model.substr(
                string("OpenCV_KNearest_k").size()
            )
        );

        auto knn = ml::KNearest::create();

        knn->setIsClassifier(true);
        knn->setAlgorithmType(
            ml::KNearest::BRUTE_FORCE
        );

        if (!knn->train(X, ml::ROW_SAMPLE, y))
            throw runtime_error("KNearest egitilemedi");

        Mat sonuc;
        knn->findNearest(T, k, sonuc);

        for (int i = 0; i < T.rows; i++)
            p.push_back(
                cvRound(sonuc.at<float>(i, 0))
            );

        return p;
    }

    // SVM Linear veya RBF
    if (model == "SVM_Linear" ||
        model == "SVM_RBF") {

        string dosya = model == "SVM_Linear"
            ? "svm_linear.yml"
            : "svm_rbf.yml";

        auto eski = ml::SVM::load(
            (g4 / "modeller" / dosya).string()
        );

        if (eski.empty() || !eski->isTrained())
            throw runtime_error(
                "SVM modeli yuklenemedi"
            );

        auto svm = ml::SVM::create();

        svm->setType(ml::SVM::C_SVC);
        svm->setKernel(eski->getKernelType());
        svm->setC(eski->getC());

        if (model == "SVM_RBF")
            svm->setGamma(eski->getGamma());

        svm->setTermCriteria(
            eski->getTermCriteria()
        );

        if (!svm->train(X, ml::ROW_SAMPLE, y))
            throw runtime_error(
                "SVM yeniden egitilemedi"
            );

        for (int i = 0; i < T.rows; i++)
            p.push_back(
                cvRound(svm->predict(T.row(i)))
            );

        return p;
    }

    // Random Trees
    if (model == "Random_Trees") {
        auto eski = ml::RTrees::load(
            (g4 / "modeller" /
             "random_trees.yml").string()
        );

        if (eski.empty() || !eski->isTrained())
            throw runtime_error(
                "RTrees modeli yuklenemedi"
            );

        auto r = ml::RTrees::create();

        r->setMaxDepth(eski->getMaxDepth());
        r->setMinSampleCount(
            eski->getMinSampleCount()
        );
        r->setMaxCategories(
            eski->getMaxCategories()
        );
        r->setActiveVarCount(
            eski->getActiveVarCount()
        );
        r->setCalculateVarImportance(false);
        r->setTermCriteria(
            eski->getTermCriteria()
        );

        if (!r->train(X, ml::ROW_SAMPLE, y))
            throw runtime_error(
                "RTrees yeniden egitilemedi"
            );

        for (int i = 0; i < T.rows; i++)
            p.push_back(
                cvRound(r->predict(T.row(i)))
            );

        return p;
    }

    throw runtime_error(
        "Bilinmeyen model: " + model
    );
}

int main(int argc, char** argv) {
    try {
        if (argc != 2)
            throw runtime_error("Model adi gerekli");

        string model = argv[1];
        fs::path kok = "/content/Hafta-14";

        Mat X, y, T, z;

        {
            FileStorage fs(
                (kok / "Gorev-2" /
                 "egitim.yml.gz").string(),
                FileStorage::READ
            );

            if (!fs.isOpened())
                throw runtime_error("Egitim okunamadi");

            fs["features"] >> X;
            fs["labels"] >> y;
        }

        {
            FileStorage fs(
                (kok / "Gorev-2" /
                 "test.yml.gz").string(),
                FileStorage::READ
            );

            if (!fs.isOpened())
                throw runtime_error("Test okunamadi");

            fs["features"] >> T;
            fs["labels"] >> z;
        }

        if (X.type() != CV_32F ||
            T.type() != CV_32F ||
            y.type() != CV_32S ||
            z.type() != CV_32S ||
            X.rows != 344 ||
            T.rows != 147 ||
            X.cols != 8404 ||
            T.cols != 8404)
            throw runtime_error(
                "Matris dogrulamasi basarisiz"
            );

        vector<string> gruplar = {
            "Renk", "LBP", "HOG", "Hepsi"
        };

        vector<pair<int,int>> dilimler = {
            {0, 48},
            {48, 304},
            {304, 8404},
            {0, 8404}
        };

        fs::path hedef = kok / "Gorev-5";

        ofstream rapor(
            hedef / "oznitellik_karsilastirma.csv"
        );

        ofstream detay(
            hedef / "oznitellik_tahminleri.csv"
        );

        if (!rapor || !detay)
            throw runtime_error(
                "CSV dosyalari yazilamadi"
            );

        rapor <<
            "model,oznitellik,boyut,dogru,"
            "toplam,dogruluk_yuzde\n";

        detay <<
            "oznitellik,test_indeksi,"
            "gercek_etiket,tahmin_etiketi\n";

        cout << "YENIDEN EGITILEN MODEL: "
             << model << "\n";

        for (int grup = 0; grup < 4; grup++) {
            Mat x = X.colRange(
                dilimler[grup].first,
                dilimler[grup].second
            ).clone();

            Mat t = T.colRange(
                dilimler[grup].first,
                dilimler[grup].second
            ).clone();

            // Tekil öznitelikleri L2 normalize et
            if (grup < 3) {
                for (int i = 0; i < x.rows; i++) {
                    Mat satir = x.row(i);
                    normalize(
                        satir, satir,
                        1.0, 0.0, NORM_L2
                    );
                }

                for (int i = 0; i < t.rows; i++) {
                    Mat satir = t.row(i);
                    normalize(
                        satir, satir,
                        1.0, 0.0, NORM_L2
                    );
                }
            }

            setRNGSeed(42);

            auto sonuc = siniflandir(
                model, x, y, t,
                kok / "Gorev-4"
            );

            if ((int)sonuc.size() != z.rows)
                throw runtime_error(
                    "Tahmin sayisi hatali"
                );

            int dogru = 0;

            for (int i = 0; i < z.rows; i++) {
                int gercek = z.at<int>(i, 0);

                if (sonuc[i] < 0 || sonuc[i] > 4)
                    throw runtime_error(
                        "Tahmin etiketi hatali"
                    );

                if (sonuc[i] == gercek)
                    dogru++;

                detay << gruplar[grup]
                      << "," << i
                      << "," << gercek
                      << "," << sonuc[i] << "\n";
            }

            double oran =
                100.0 * dogru / z.rows;

            rapor << model << ","
                  << gruplar[grup] << ","
                  << x.cols << ","
                  << dogru << ","
                  << z.rows << ","
                  << fixed << setprecision(4)
                  << oran << "\n";

            cout << gruplar[grup]
                 << ": " << dogru
                 << "/" << z.rows
                 << " (%" << fixed
                 << setprecision(2)
                 << oran << ")\n" << flush;
        }

        cout <<
            "GOREV 5 OZNITELLIK "
            "KARSILASTIRMASI TAMAMLANDI!\n";

        return 0;

    } catch (const exception& e) {
        cerr << "HATA: " << e.what() << "\n";
        return 1;
    }
}
