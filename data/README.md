# Data nominal transaksi

[amount.csv](amount.csv) memuat kolom `Amount` dari [Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) versi 3. Machine Learning Group, Université libre de Bruxelles (ULB), dan Worldline mengumpulkan data dalam kerja sama penelitian deteksi penipuan kartu kredit.

Berkas asal memiliki 31 kolom. Aplikasi memakai satu kolom untuk menentukan skala nominal. Ekstraksi mempertahankan urutan 284.807 baris, termasuk nilai berulang dan 1.825 nominal nol. Nilai pertama 149,62 dan nilai maksimum 25.691,16. Baris ke-1 berarti baris pertama setelah judul kolom.

## Menjalankan dengan data sumber

1. Unduh dataset dari Kaggle dan ekstrak `creditcard.csv` di luar folder proyek.
2. Buka **Sumber nominal transaksi** di aplikasi lalu unggah CSV tersebut. Program membaca kolom `Amount` saja.
3. Bandingkan nomor baris 1, 384, dan 274772. Nominalnya berturut-turut 149,62, 0, dan 25.691,16.

Bunga dan tenor merupakan parameter simulasi. Dataset tidak memberi informasi mengenai kontrak deposito atau pinjaman.

## Atribusi dan lisensi data

- Sumber asli [Machine Learning Group – ULB, Credit Card Fraud Detection, Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).
- Basis data dan ekstrak nominal ini tersedia dengan [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Isi individual mengikuti [Database Contents License 1.0](https://opendatacommons.org/licenses/dbcl/1-0/).
- Perubahan pada ekstrak hanya mencakup pemilihan kolom dan penulisan ulang angka ke format CSV.
- Rujukan penelitian Dal Pozzolo, A., Caelen, O., Johnson, R. A., & Bontempi, G. (2015). *Calibrating Probability with Undersampling for Unbalanced Classification*. IEEE CIDM.

SHA-256 berkas sumber `creditcard.csv`

```text
76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89
```
