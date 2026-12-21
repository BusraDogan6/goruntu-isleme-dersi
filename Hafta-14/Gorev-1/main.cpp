
#include <iostream>
#include <filesystem>
#include <vector>
#include <string>
#include <random>
#include <algorithm>
#include <fstream>
#include <cmath>
#include <set>
#include <stdexcept>

namespace fs = std::filesystem;
using namespace std;

int main() {
    const unsigned int SEED = 42;
    const int MAKSIMUM = 100;

    fs::path kaynak =
        "/content/Hafta-14/veri_kumesi/siniflar_ham";
    fs::path hedef =
        "/content/Hafta-14/Gorev-1";

    vector<string> siniflar = {
        "airplanes",
        "Motorbikes",
        "watch",
        "bonsai",
        "butterfly"
    };

    // Rastgelelik tohumunu sabitle
    mt19937 rng(SEED);

    // Önce kaynak klasörleri kontrol et
    for (const auto& sinif : siniflar) {
        if (!fs::exists(kaynak / sinif)) {
            cerr << "Eksik sinif: " << sinif << endl;
            return 1;
        }
    }

    // Yalnızca önceki görev çıktısını temizle
    fs::remove_all(hedef / "egitim");
    fs::remove_all(hedef / "test");

    fs::create_directories(hedef / "egitim");
    fs::create_directories(hedef / "test");

    ofstream csv(hedef / "veri_ayrimi.csv");
    if (!csv) {
        cerr << "CSV olusturulamadi!" << endl;
        return 1;
    }

    csv << "sinif,dosya,grup\n";

    int toplamEgitim = 0;
    int toplamTest = 0;
    set<string> egitimKimlikleri;
    set<string> testKimlikleri;

    cout << "SEED: " << SEED << "\n\n";
    cout << "SINIF        SECILEN  EGITIM  TEST\n";
    cout << "---------------------------------\n";

    for (const string& sinif : siniflar) {
        vector<fs::path> resimler;

        for (const auto& dosya :
             fs::directory_iterator(kaynak / sinif)) {

            if (!dosya.is_regular_file())
                continue;

            string uzanti =
                dosya.path().extension().string();

            transform(uzanti.begin(), uzanti.end(),
                      uzanti.begin(), ::tolower);

            if (uzanti == ".jpg" ||
                uzanti == ".jpeg" ||
                uzanti == ".png") {
                resimler.push_back(dosya.path());
            }
        }

        if (resimler.empty()) {
            cerr << "Bos sinif: " << sinif << endl;
            return 1;
        }

        // Dosya sırası sabit olsun
        sort(resimler.begin(), resimler.end());

        // Rastgele karıştır
        shuffle(resimler.begin(), resimler.end(), rng);

        // En fazla 100 resim seç
        if (resimler.size() > MAKSIMUM)
            resimler.resize(MAKSIMUM);

        int adet = (int)resimler.size();

        // %70 eğitim, %30 test
        int egitimSayisi =
            (int)round(adet * 0.70);

        int testSayisi = adet - egitimSayisi;

        fs::create_directories(hedef / "egitim" / sinif);
        fs::create_directories(hedef / "test" / sinif);

        for (int i = 0; i < adet; i++) {
            bool egitimMi = (i < egitimSayisi);

            string grup = egitimMi ? "egitim" : "test";

            fs::path hedefDosya =
                hedef / grup / sinif /
                resimler[i].filename();

            fs::copy_file(
                resimler[i],
                hedefDosya,
                fs::copy_options::overwrite_existing
            );

            string kimlik =
                sinif + "/" + resimler[i].filename().string();

            if (egitimMi)
                egitimKimlikleri.insert(kimlik);
            else
                testKimlikleri.insert(kimlik);

            csv << sinif << ","
                << resimler[i].filename().string()
                << "," << grup << "\n";
        }

        toplamEgitim += egitimSayisi;
        toplamTest += testSayisi;

        cout << sinif << ": "
             << adet << "       "
             << egitimSayisi << "       "
             << testSayisi << endl;
    }

    csv.close();

    // Eğitim ve testte aynı dosya var mı?
    bool sizinti = false;

    for (const auto& kimlik : egitimKimlikleri) {
        if (testKimlikleri.count(kimlik)) {
            sizinti = true;
            break;
        }
    }

    cout << "\nTOPLAM EGITIM: " << toplamEgitim;
    cout << "\nTOPLAM TEST: " << toplamTest;
    cout << "\nTOPLAM SECILEN: "
         << toplamEgitim + toplamTest << endl;

    if (sizinti) {
        cerr << "\nHATA: Veri sizintisi tespit edildi!";
        return 1;
    }

    cout << "\nVERI SIZINTISI: YOK";
    cout << "\nGOREV 1 BASARIYLA TAMAMLANDI!\n";

    return 0;
}
