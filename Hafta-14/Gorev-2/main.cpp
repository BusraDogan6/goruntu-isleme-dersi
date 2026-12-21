#include <sstream>

#include <opencv2/opencv.hpp>
#include <iostream>
#include <fstream>
#include <filesystem>
#include <vector>
#include <string>
#include <map>
#include <set>
#include <cmath>
#include <stdexcept>

using namespace std;
using namespace cv;
namespace fs = std::filesystem;

const int BOYUT = 128;
const int RENK_BIN = 16;
const int LBP_BIN = 256;

// 1. Renk histogramı (3 x 16 = 48)
Mat renkHistogrami(const Mat& resim) {
    Mat sonuc = Mat::zeros(1, 48, CV_32F);

    int histSize = RENK_BIN;
    float aralik[] = {0.0f, 256.0f};
    const float* ranges[] = {aralik};

    for (int c = 0; c < 3; c++) {
        int kanal[] = {c};
        Mat hist;

        calcHist(
            &resim, 1, kanal, Mat(),
            hist, 1, &histSize, ranges
        );

        for (int i = 0; i < RENK_BIN; i++) {
            sonuc.at<float>(0, c * RENK_BIN + i) =
                hist.at<float>(i);
        }
    }

    normalize(sonuc, sonuc, 1.0, 0.0, NORM_L2);
    return sonuc;
}

// 2. LBP: 8 komşu, 256 histogram kutusu
Mat lbpHistogrami(const Mat& gri, Mat& lbpGorsel) {
    lbpGorsel = Mat::zeros(gri.size(), CV_8U);
    Mat sonuc = Mat::zeros(1, LBP_BIN, CV_32F);

    for (int y = 1; y < gri.rows - 1; y++) {
        for (int x = 1; x < gri.cols - 1; x++) {
            uchar merkez = gri.at<uchar>(y, x);
            unsigned int kod = 0;

            if (gri.at<uchar>(y-1,x-1) >= merkez) kod |= 1;
            if (gri.at<uchar>(y-1,x  ) >= merkez) kod |= 2;
            if (gri.at<uchar>(y-1,x+1) >= merkez) kod |= 4;
            if (gri.at<uchar>(y  ,x+1) >= merkez) kod |= 8;
            if (gri.at<uchar>(y+1,x+1) >= merkez) kod |= 16;
            if (gri.at<uchar>(y+1,x  ) >= merkez) kod |= 32;
            if (gri.at<uchar>(y+1,x-1) >= merkez) kod |= 64;
            if (gri.at<uchar>(y  ,x-1) >= merkez) kod |= 128;

            lbpGorsel.at<uchar>(y, x) = (uchar)kod;
            sonuc.at<float>(0, (int)kod) += 1.0f;
        }
    }

    normalize(sonuc, sonuc, 1.0, 0.0, NORM_L2);
    return sonuc;
}

// 3. HOG: 8100 öznitelik
Mat hogOzniteligi(const Mat& gri) {
    HOGDescriptor hog(
        Size(128,128),
        Size(16,16),
        Size(8,8),
        Size(8,8),
        9
    );

    vector<float> degerler;
    hog.compute(gri, degerler);

    if (degerler.size() != 8100) {
        throw runtime_error("HOG boyutu hatali!");
    }

    Mat sonuc(1, (int)degerler.size(),
               CV_32F, degerler.data());

    Mat kopya = sonuc.clone();
    normalize(kopya, kopya, 1.0, 0.0, NORM_L2);

    return kopya;
}

// 4. Üç grubu uç uca ekle
Mat oznitelikCikar(
    const Mat& kaynak,
    Mat& roiCiktisi,
    Mat& lbpCiktisi
) {
    if (kaynak.empty()) {
        throw runtime_error("Bos goruntu!");
    }

    // ROI olarak görüntünün tamamı kullanılır
    Rect roi(0, 0, kaynak.cols, kaynak.rows);

    resize(
        kaynak(roi),
        roiCiktisi,
        Size(BOYUT, BOYUT),
        0, 0, INTER_LINEAR
    );

    Mat gri;
    cvtColor(roiCiktisi, gri, COLOR_BGR2GRAY);

    Mat renk = renkHistogrami(roiCiktisi);
    Mat lbp = lbpHistogrami(gri, lbpCiktisi);
    Mat hog = hogOzniteligi(gri);

    vector<Mat> parcalar = {renk, lbp, hog};

    Mat birlesik;
    hconcat(parcalar, birlesik);

    // Birleşik vektörün de L2 normalizasyonu
    normalize(
        birlesik, birlesik, 1.0, 0.0, NORM_L2
    );

    if (birlesik.cols != 8404 ||
        birlesik.type() != CV_32F ||
        !checkRange(birlesik)) {
        throw runtime_error("Oznitelik kontrolu basarisiz!");
    }

    return birlesik;
}

Mat vektorEtiket(const vector<int>& degerler) {
    Mat sonuc((int)degerler.size(), 1, CV_32S);

    for (int i = 0; i < sonuc.rows; i++)
        sonuc.at<int>(i, 0) = degerler[i];

    return sonuc;
}

int main() {
    try {
        fs::path giris =
            "/content/Hafta-14/Gorev-1";
        fs::path cikis =
            "/content/Hafta-14/Gorev-2";

        fs::create_directories(cikis);

        vector<string> siniflar = {
            "airplanes", "Motorbikes", "watch",
            "bonsai", "butterfly"
        };

        map<string,int> etiketler;
        for (int i = 0; i < (int)siniflar.size(); i++)
            etiketler[siniflar[i]] = i;

        ifstream csv(giris / "veri_ayrimi.csv");
        if (!csv)
            throw runtime_error("CSV bulunamadi!");

        string satir;
        getline(csv, satir); // Başlık satırı

        vector<Mat> egitimSatirlari;
        vector<Mat> testSatirlari;
        vector<int> egitimEtiketleri;
        vector<int> testEtiketleri;

        int sayac[5][2] = {};
        set<string> gorulenDosyalar;

        vector<Mat> roiOrnekleri;
        vector<Mat> lbpOrnekleri;
        set<int> ornekSiniflar;

        cout << "GOREV 2 - OZNITELIK CIKARIMI\n";
        cout << "ROI: 128x128\n";
        cout << "Renk: 48, LBP: 256, HOG: 8100\n\n";

        while (getline(csv, satir)) {
            if (satir.empty()) continue;

            stringstream ss(satir);
            string sinif, dosya, grup;

            getline(ss, sinif, ',');
            getline(ss, dosya, ',');
            getline(ss, grup, ',');

            if (!grup.empty() && grup.back() == '\r')
                grup.pop_back();

            if (!etiketler.count(sinif))
                throw runtime_error("Bilinmeyen sinif!");

            if (grup != "egitim" && grup != "test")
                throw runtime_error("Gecersiz grup!");

            string kimlik = sinif + "/" + dosya;

            if (!gorulenDosyalar.insert(kimlik).second)
                throw runtime_error("Tekrarlanan goruntu!");

            fs::path yol = giris / grup / sinif / dosya;

            Mat resim = imread(yol.string(), IMREAD_COLOR);
            if (resim.empty())
                throw runtime_error("Resim okunamadi: " +
                                    yol.string());

            Mat roi, lbp;
            Mat oz = oznitelikCikar(resim, roi, lbp);

            int etiket = etiketler[sinif];

            if (grup == "egitim") {
                egitimSatirlari.push_back(oz);
                egitimEtiketleri.push_back(etiket);
                sayac[etiket][0]++;

                // Her sınıftan yalnızca bir eğitim örneği
                if (!ornekSiniflar.count(etiket)) {
                    roiOrnekleri.push_back(roi.clone());
                    lbpOrnekleri.push_back(lbp.clone());
                    ornekSiniflar.insert(etiket);
                }
            } else {
                testSatirlari.push_back(oz);
                testEtiketleri.push_back(etiket);
                sayac[etiket][1]++;
            }
        }

        if (egitimSatirlari.size() != 344 ||
            testSatirlari.size() != 147) {
            throw runtime_error("Satir sayilari hatali!");
        }

        int beklenenEgitim[] = {70,70,70,70,64};
        int beklenenTest[] = {30,30,30,30,27};

        for (int i = 0; i < 5; i++) {
            if (sayac[i][0] != beklenenEgitim[i] ||
                sayac[i][1] != beklenenTest[i]) {
                throw runtime_error("Sinif dagilimi hatali!");
            }
        }

        // 5. CV_32F matrisleri oluştur
        Mat X_egitim, X_test;
        vconcat(egitimSatirlari, X_egitim);
        vconcat(testSatirlari, X_test);

        // 6. CV_32S etiket vektörleri oluştur
        Mat y_egitim = vektorEtiket(egitimEtiketleri);
        Mat y_test = vektorEtiket(testEtiketleri);

        CV_Assert(X_egitim.type() == CV_32F);
        CV_Assert(X_test.type() == CV_32F);
        CV_Assert(y_egitim.type() == CV_32S);
        CV_Assert(y_test.type() == CV_32S);

        CV_Assert(X_egitim.size() == Size(8404, 344));
        CV_Assert(X_test.size() == Size(8404, 147));

        // 7. OpenCV matrislerini dosyalara kaydet
        FileStorage egitimDosyasi(
            (cikis / "egitim.yml.gz").string(),
            FileStorage::WRITE | FileStorage::BASE64
        );

        if (!egitimDosyasi.isOpened())
            throw runtime_error("Egitim dosyasi acilamadi!");

        egitimDosyasi << "features" << X_egitim;
        egitimDosyasi << "labels" << y_egitim;
        egitimDosyasi.release();

        FileStorage testDosyasi(
            (cikis / "test.yml.gz").string(),
            FileStorage::WRITE | FileStorage::BASE64
        );

        if (!testDosyasi.isOpened())
            throw runtime_error("Test dosyasi acilamadi!");

        testDosyasi << "features" << X_test;
        testDosyasi << "labels" << y_test;
        testDosyasi.release();

        ofstream sozluk(cikis / "etiketler.csv");
        sozluk << "etiket,sinif\n";

        for (int i = 0; i < 5; i++)
            sozluk << i << "," << siniflar[i] << "\n";

        // 8. Eğitim kümesinden örnek görüntüler kaydet
        Mat roiPanel, lbpPanel;
        hconcat(roiOrnekleri, roiPanel);
        hconcat(lbpOrnekleri, lbpPanel);

        imwrite((cikis / "roi_ornekleri.png").string(),
                roiPanel);
        imwrite((cikis / "lbp_ornekleri.png").string(),
                lbpPanel);

        cout << "---------------------------------\n";
        cout << "EGITIM MATRISI: "
             << X_egitim.rows << " x "
             << X_egitim.cols << " | CV_32F\n";

        cout << "EGITIM ETIKETLERI: "
             << y_egitim.rows << " x 1 | CV_32S\n";

        cout << "TEST MATRISI: "
             << X_test.rows << " x "
             << X_test.cols << " | CV_32F\n";

        cout << "TEST ETIKETLERI: "
             << y_test.rows << " x 1 | CV_32S\n";

        cout << "\nSINIF DAGILIMI:\n";
        for (int i = 0; i < 5; i++) {
            cout << siniflar[i] << ": "
                 << sayac[i][0] << " egitim, "
                 << sayac[i][1] << " test\n";
        }

        cout << "\nTOPLAM: "
             << X_egitim.rows + X_test.rows
             << " goruntu\n";

        cout << "NORMALIZASYON: L2\n";
        cout << "EGITIM/TEST AYRIMI: KORUNDU\n";
        cout << "\nGOREV 2 BASARIYLA TAMAMLANDI!\n";

        return 0;

    } catch (const exception& e) {
        cerr << "HATA: " << e.what() << "\n";
        return 1;
    }
}
