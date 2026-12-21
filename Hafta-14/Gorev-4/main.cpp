#include <opencv2/opencv.hpp>
#include <opencv2/ml.hpp>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <iomanip>
#include <cmath>
#include <filesystem>
#include <stdexcept>

using namespace std;
using namespace cv;
namespace fs = std::filesystem;

const int SEED = 42;
const int SINIF_SAYISI = 5;

// Dosyadan yeniden yüklenen modelin
// orijinal modelle aynı tahminleri
// verdiğini kontrol et.
template <typename Model>
vector<int> tahminleriKontrolEt(
    const Ptr<Model>& orijinal,
    const Ptr<Model>& yuklenen,
    const Mat& X
) {
    if (yuklenen.empty() || !yuklenen->isTrained())
        throw runtime_error("Model yuklenemedi!");

    vector<int> tahminler;

    for (int i = 0; i < X.rows; i++) {
        int a = cvRound(
            orijinal->predict(X.row(i))
        );

        int b = cvRound(
            yuklenen->predict(X.row(i))
        );

        if (a != b)
            throw runtime_error(
                "Kaydedilen modelin tahmini farkli!"
            );

        if (b < 0 || b >= SINIF_SAYISI)
            throw runtime_error("Gecersiz sinif tahmini!");

        tahminler.push_back(b);
    }

    return tahminler;
}

int dogruSayisi(
    const vector<int>& tahminler,
    const Mat& etiketler
) {
    int dogru = 0;

    for (int i = 0; i < etiketler.rows; i++) {
        if (tahminler[i] == etiketler.at<int>(i,0))
            dogru++;
    }

    return dogru;
}

int main() {
    try {
        setRNGSeed(SEED);
        setNumThreads(2);

        fs::path kaynak =
            "/content/Hafta-14/Gorev-2";

        fs::path hedef =
            "/content/Hafta-14/Gorev-4";

        fs::path modeller = hedef / "modeller";
        fs::create_directories(modeller);

        Mat Xegitim, yegitim, Xtest, ytest;

        // Eğitim verilerini oku
        {
            FileStorage f(
                (kaynak / "egitim.yml.gz").string(),
                FileStorage::READ
            );

            if (!f.isOpened())
                throw runtime_error(
                    "Egitim dosyasi acilamadi!"
                );

            f["features"] >> Xegitim;
            f["labels"] >> yegitim;
        }

        // Test verilerini oku
        {
            FileStorage f(
                (kaynak / "test.yml.gz").string(),
                FileStorage::READ
            );

            if (!f.isOpened())
                throw runtime_error(
                    "Test dosyasi acilamadi!"
                );

            f["features"] >> Xtest;
            f["labels"] >> ytest;
        }

        if (Xegitim.type() != CV_32F ||
            Xtest.type() != CV_32F ||
            yegitim.type() != CV_32S ||
            ytest.type() != CV_32S)
            throw runtime_error("Veri turu hatali!");

        if (Xegitim.size() != Size(8404,344) ||
            Xtest.size() != Size(8404,147) ||
            yegitim.size() != Size(1,344) ||
            ytest.size() != Size(1,147))
            throw runtime_error("Matris boyutu hatali!");

        if (!checkRange(Xegitim) ||
            !checkRange(Xtest))
            throw runtime_error("Gecersiz oznitelik!");

        for (const Mat& etiketler : {yegitim, ytest}) {
            for (int i = 0; i < etiketler.rows; i++) {
                int y = etiketler.at<int>(i,0);
                if (y < 0 || y >= SINIF_SAYISI)
                    throw runtime_error(
                        "Gecersiz sinif etiketi!"
                    );
            }
        }

        cout << "GOREV 4 - SVM VE RANDOM TREES\n";
        cout << "Egitim: " << Xegitim.rows << endl;
        cout << "Test: " << Xtest.rows << endl;
        cout << "Oznitelik: " << Xegitim.cols << endl;
        cout << "Seed: " << SEED << endl;
        cout << "SVM CV Fold: 3\n" << flush;

        // C adaylari: 0.1, 1, 10
        Ptr<ml::ParamGrid> cGrid =
            ml::ParamGrid::create(0.1, 11.0, 10.0);

        // Gamma adaylari: 0.1, 1, 10
        Ptr<ml::ParamGrid> gammaGrid =
            ml::ParamGrid::create(0.1, 11.0, 10.0);

        // Linear SVM icin gamma sabit
        Ptr<ml::ParamGrid> sabitGamma =
            ml::ParamGrid::create(1.0, 1.0, 1.0);

        // =================================
        // MODEL 1: LINEAR SVM
        // =================================
        cout << "\n[1/3] Linear SVM egitiliyor...\n"
             << flush;

        Ptr<ml::SVM> linear = ml::SVM::create();

        linear->setType(ml::SVM::C_SVC);
        linear->setKernel(ml::SVM::LINEAR);

        linear->setTermCriteria(
            TermCriteria(
                TermCriteria::MAX_ITER +
                TermCriteria::EPS,
                1000,
                1e-6
            )
        );

        bool basarili = linear->trainAuto(
            Xegitim,
            ml::ROW_SAMPLE,
            yegitim,
            3,
            cGrid,
            sabitGamma
        );

        if (!basarili || !linear->isTrained())
            throw runtime_error("Linear SVM egitilemedi!");

        string linearYol =
            (modeller / "svm_linear.yml").string();

        linear->save(linearYol);

        Ptr<ml::SVM> linearYuklenen =
            ml::SVM::load(linearYol);

        vector<int> tahminLinear = tahminleriKontrolEt(
            linear, linearYuklenen, Xtest
        );

        double linearC = linearYuklenen->getC();

        cout << "Linear SVM kaydedildi ve yuklendi.\n";
        cout << "Secilen C: " << linearC << "\n" << flush;

        // =================================
        // MODEL 2: RBF SVM
        // =================================
        cout << "\n[2/3] RBF SVM egitiliyor...\n"
             << flush;

        Ptr<ml::SVM> rbf = ml::SVM::create();

        rbf->setType(ml::SVM::C_SVC);
        rbf->setKernel(ml::SVM::RBF);

        rbf->setTermCriteria(
            TermCriteria(
                TermCriteria::MAX_ITER +
                TermCriteria::EPS,
                1000,
                1e-6
            )
        );

        basarili = rbf->trainAuto(
            Xegitim,
            ml::ROW_SAMPLE,
            yegitim,
            3,
            cGrid,
            gammaGrid
        );

        if (!basarili || !rbf->isTrained())
            throw runtime_error("RBF SVM egitilemedi!");

        string rbfYol =
            (modeller / "svm_rbf.yml").string();

        rbf->save(rbfYol);

        Ptr<ml::SVM> rbfYuklenen =
            ml::SVM::load(rbfYol);

        vector<int> tahminRBF = tahminleriKontrolEt(
            rbf, rbfYuklenen, Xtest
        );

        double rbfC = rbfYuklenen->getC();
        double rbfGamma = rbfYuklenen->getGamma();

        cout << "RBF SVM kaydedildi ve yuklendi.\n";
        cout << "Secilen C: " << rbfC << "\n";
        cout << "Secilen Gamma: " << rbfGamma
             << "\n" << flush;

        // =================================
        // MODEL 3: RANDOM TREES
        // =================================
        cout << "\n[3/3] Random Trees egitiliyor...\n"
             << flush;

        Ptr<ml::RTrees> rtrees =
            ml::RTrees::create();

        rtrees->setMaxDepth(15);
        rtrees->setMinSampleCount(2);
        rtrees->setMaxCategories(5);
        rtrees->setActiveVarCount(0);
        rtrees->setCalculateVarImportance(false);

        rtrees->setTermCriteria(
            TermCriteria(
                TermCriteria::MAX_ITER,
                60,
                0
            )
        );

        basarili = rtrees->train(
            Xegitim,
            ml::ROW_SAMPLE,
            yegitim
        );

        if (!basarili || !rtrees->isTrained())
            throw runtime_error(
                "Random Trees egitilemedi!"
            );

        string rtreesYol =
            (modeller / "random_trees.yml").string();

        rtrees->save(rtreesYol);

        Ptr<ml::RTrees> rtreesYuklenen =
            ml::RTrees::load(rtreesYol);

        vector<int> tahminRT = tahminleriKontrolEt(
            rtrees, rtreesYuklenen, Xtest
        );

        cout << "Random Trees kaydedildi ve yuklendi.\n"
             << flush;

        // =================================
        // TEST SONUCLARI
        // =================================
        ofstream rapor(
            hedef / "model_sonuclari.csv"
        );

        if (!rapor)
            throw runtime_error("Rapor yazilamadi!");

        rapor <<
            "model,dogru,toplam,dogruluk_yuzde,C,gamma\n";

        auto sonucuYaz = [&](
            const string& ad,
            const vector<int>& tahmin,
            double C,
            double gamma
        ) {
            int dogru = dogruSayisi(tahmin, ytest);
            double oran =
                100.0 * dogru / ytest.rows;

            rapor << ad << ","
                  << dogru << ","
                  << ytest.rows << ","
                  << fixed << setprecision(4)
                  << oran << ","
                  << C << ","
                  << gamma << "\n";

            cout << left << setw(17) << ad
                 << ": " << dogru
                 << "/" << ytest.rows
                 << " | %" << fixed
                 << setprecision(2) << oran
                 << "\n";
        };

        cout << "\nTEST SONUCLARI\n";
        cout << "----------------------------------\n";

        sonucuYaz(
            "SVM_Linear", tahminLinear,
            linearC, 0
        );

        sonucuYaz(
            "SVM_RBF", tahminRBF,
            rbfC, rbfGamma
        );

        sonucuYaz(
            "Random_Trees", tahminRT,
            0, 0
        );

        rapor.close();

        // Her test görüntüsünün tahminleri
        ofstream tahminDosyasi(
            hedef / "tahminler.csv"
        );

        tahminDosyasi <<
            "test_indeksi,gercek_etiket,"
            "svm_linear,svm_rbf,random_trees\n";

        for (int i = 0; i < Xtest.rows; i++) {
            tahminDosyasi
                << i << ","
                << ytest.at<int>(i,0) << ","
                << tahminLinear[i] << ","
                << tahminRBF[i] << ","
                << tahminRT[i] << "\n";
        }

        tahminDosyasi.close();

        // Parametre raporu
        ofstream parametre(
            hedef / "parametreler.txt"
        );

        parametre << "Seed: 42\n";
        parametre << "Egitim: 344\n";
        parametre << "Test: 147\n";
        parametre << "Oznitelik: 8404\n";
        parametre << "SVM trainAuto: 3 katli CV\n";
        parametre << "C adaylari: 0.1, 1, 10\n";
        parametre << "Gamma adaylari: 0.1, 1, 10\n";
        parametre << "Linear C: " << linearC << "\n";
        parametre << "RBF C: " << rbfC << "\n";
        parametre << "RBF Gamma: " << rbfGamma << "\n";
        parametre << "RTrees agac siniri: 60\n";
        parametre << "RTrees max derinlik: 15\n";
        parametre << "Test verisi egitimde kullanilmadi.\n";
        parametre << "Tum modeller dosyadan yeniden yuklendi.\n";

        parametre.close();

        cout << "\nMODEL KAYDETME/YUKLEME: BASARILI\n";
        cout << "TEST VERISI EGITIMDE KULLANILMADI\n";
        cout << "\nGOREV 4 BASARIYLA TAMAMLANDI!\n";

        return 0;

    } catch (const exception& e) {
        cerr << "\nHATA: " << e.what() << "\n";
        return 1;
    }
}
