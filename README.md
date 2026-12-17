# Tugas Besar AKA · Simulasi nilai jatuh tempo

**Analisis Kompleksitas Algoritma** · IF-49-01 · Semester ganjil 2026/2027

Berapa banyak perkalian yang dibutuhkan untuk menghitung bunga majemuk selama 12 bulan? Pada contoh di bawah, perpangkatan naif melakukan **12 perkalian** dan *Fast Exponentiation* hanya **4 perkalian**. Keduanya menghasilkan **158,85 unit** setelah pembulatan.

Aplikasi Streamlit ini membandingkan waktu eksekusi kedua algoritma pada berbagai tenor deposito dan pinjaman. Pengguna dapat memilih nominal transaksi, menelusuri langkah perhitungan, mengukur ulang waktu, dan mengunduh hasil CSV.

[Menjalankan aplikasi](#cara-menjalankan) · [Algoritma](#lokasi-dan-cara-kerja-algoritma) · [Hasil pengujian](#hasil-pengujian) · [Sumber data](data/README.md)

![Simulasi pada baris pertama dengan tenor 12 bulan, nominal 149,62 dan bunga 0,5 persen per bulan](tampilan_aplikasi.png)

## Struktur file

| File | Fungsi |
| --- | --- |
| [app.py](app.py) | Antarmuka Streamlit, kalkulator, grafik interaktif Plotly, ekspor CSV, dan penelusuran langkah. |
| [algoritma.py](algoritma.py) | Dua algoritma pangkat, rumus maturitas, serta penghitung perkalian. |
| [pengukuran.py](pengukuran.py) | Pengukuran waktu per perhitungan dari aplikasi atau terminal. |
| [grafik.py](grafik.py) | Pembuatan grafik PNG dari hasil pengujian. |
| [test_algoritma.py](test_algoritma.py) | Uji otomatis untuk algoritma, data, kasus batas, dan penelusuran. |
| [data/amount.csv](data/amount.csv) | 284.807 nominal transaksi dari kolom `Amount`. |
| [hasil/hasil_maturitas.csv](hasil/hasil_maturitas.csv) | Data pengukuran kelompok pada 10 tenor. |
| [hasil/runtime_maturitas.png](hasil/runtime_maturitas.png) | Grafik dari data pengukuran kelompok. |
| [Mulai_Windows.bat](Mulai_Windows.bat) | Pembuatan lingkungan Python, pemasangan pustaka, dan peluncuran aplikasi di Windows. |
| [requirements.txt](requirements.txt) | Pustaka yang dibutuhkan aplikasi web. |

## Cara menjalankan

### 1. Persiapan

Gunakan Python 3.12. Unduh proyek melalui **Code → Download ZIP**, ekstrak seluruh folder, lalu buka folder yang berisi `app.py`. Data nominal sudah tersedia. Koneksi internet diperlukan saat pertama kali memasang pustaka.

### 2. Aplikasi Streamlit

**Windows** — Klik dua kali `Mulai_Windows.bat`. Biarkan terminal terbuka dan kunjungi [127.0.0.1:8501](http://127.0.0.1:8501) jika peramban belum terbuka. Tekan **Ctrl+C** di terminal untuk berhenti.

<details>
<summary>Instalasi manual melalui terminal</summary>

Windows

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS atau Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

</details>

### 3. Demo singkat

1. Pilih baris **1**, produk **Deposito**, bunga bulanan **0,5%**, tenor **12**, dan **Bandingkan keduanya**. Jika kolom menggunakan titik desimal, ketik `0.5`.
2. Periksa saldo **158,85 unit** dengan bunga terakumulasi **9,23 unit**. Beralih ke **Pinjaman** untuk melihat nilai pelunasan sekaligus dengan parameter sama.
3. Di **05 Demo**, geser jumlah perkalian ke **4**. Versi iteratif baru mencapai pangkat 4, sedangkan versi rekursif sudah mencapai pangkat 12. Coba tenor **13** untuk melihat satu perkalian ekstra.
4. Bandingkan tenor 120, 1.000, dan 10.000. Arahkan kursor ke grafik, klik **Ukur ulang waktu**, lalu pilih **Unduh hasil CSV**. Tabel dan grafik selalu memuat kedua algoritma.

### 4. Pengujian dan grafik dari terminal

Jalankan perintah ini dengan Python 3.12 dari folder proyek. Di Windows, gunakan `py -3.12` jika perintah `python` belum dikenali. Di macOS atau Linux gunakan `python3`.

```bash
python -m unittest -v
python pengukuran.py
```

Untuk membuat grafik PNG, pasang Matplotlib. Perintah pertama setelah instalasi menggambar ulang data laporan. Opsi `--ukur` menyimpan CSV dan PNG baru di `hasil/lokal/` dalam subfolder berdasarkan waktu pengujian.

```bash
python -m pip install matplotlib
python grafik.py
python grafik.py --ukur
```

## Studi kasus dan dataset

Saldo deposito atau pelunasan pinjaman tanpa cicilan dihitung dengan rumus bunga majemuk

$$
A = P(1+r)^n
$$

- **P** adalah nominal awal yang diambil dari kolom `Amount` pada [Credit Card Fraud Detection di Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).
- **r** adalah bunga tetap per bulan dalam bentuk desimal. Contohnya, 0,5% menjadi 0,005.
- **n** adalah jumlah bulan sekaligus pangkat yang dianalisis. Jumlah baris dataset menentukan banyaknya pilihan nominal.
- **A** adalah nilai jatuh tempo. Dalam contoh di atas, $149{,}62 \times 1{,}005^{12} \approx 158{,}85$.

Simulasi mengabaikan setoran tambahan, cicilan, pajak, dan biaya. Tenor ekstrem hanya digunakan untuk menguji pertumbuhan waktu komputasi. [Rincian ekstraksi, atribusi, dan lisensi data](data/README.md).

## Lokasi dan cara kerja algoritma

Fungsi [`maturitas`](algoritma.py#L25-L27) menerima kedua metode sebagai parameter. Kedua fungsi menghitung pangkat dengan basis $x = 1 + r$ dan bilangan bulat $n \ge 0$. Program mengalikan hasilnya dengan pokok satu kali.

| Metode | Waktu | Ruang tambahan | Perkalian untuk n = 12 |
| --- | --- | --- | ---: |
| Naif iteratif | O(n) | O(1) | 12 |
| Cepat rekursif | O(log n) | O(log n) | 4 |

### 1. Perpangkatan naif iteratif

[`pangkat_iteratif` di algoritma.py, baris 4–9](algoritma.py#L4-L9) memulai hasil dari 1. Setiap putaran menambah satu faktor x. Setelah putaran ke-i, nilai sementara adalah $x^i$.

```text
FUNCTION PangkatIteratif(x, n)
    hasil ← 1
    FOR i ← 1 TO n DO
        hasil ← hasil × x
    END FOR
    RETURN hasil
END FUNCTION
```

Karena selalu ada n putaran, waktu eksekusi memiliki bentuk $T(n) = a + bn$. Pada n yang sama, kasus terbaik dan terburuk membutuhkan jumlah perkalian yang sama.

### 2. Perpangkatan cepat rekursif

[`pangkat_rekursif` di algoritma.py, baris 12–22](algoritma.py#L12-L22) menghitung pangkat separuh satu kali. Fungsi menyimpan hasilnya untuk dikuadratkan. Jika pangkat ganjil dan lebih dari 1, hasil tersebut dikalikan lagi dengan x.

```text
FUNCTION PangkatRekursif(x, n)
    IF n = 0 THEN RETURN 1
    IF n = 1 THEN RETURN x
    separuh ← PangkatRekursif(x, n DIV 2)
    kuadrat ← separuh × separuh
    IF n MOD 2 = 0 THEN RETURN kuadrat
    RETURN kuadrat × x
END FUNCTION
```

Relasi waktunya $T(n) = T(\lfloor n/2 \rfloor) + \Theta(1)$. Setiap tingkat memiliki satu pemanggilan lanjutan dengan pangkat yang kira-kira separuh semula. Kedalaman tumpukan fungsi bertambah secara logaritmik.

**Contoh pangkat 12.** Urutan pemanggilan adalah 12 → 6 → 3 → 1. Ketika fungsi kembali, hasil dibentuk sebagai berikut.

| Pangkat | Operasi | Perkalian baru |
| ---: | --- | ---: |
| 1 | Fungsi langsung mengembalikan x | 0 |
| 3 | x² = x × x, lalu x³ = x² × x | 2 |
| 6 | x⁶ = x³ × x³ | 1 |
| 12 | x¹² = x⁶ × x⁶ | 1 |

Untuk pangkat dengan **13 digit biner**, 4.096 membutuhkan 12 penguadratan. Pangkat 8.191 membutuhkan 12 penguadratan dan 12 perkalian tambahan. Keduanya menunjukkan jumlah perkalian minimum dan maksimum pada panjang biner tersebut. [Lihat fungsi penghitung dan penelusuran](algoritma.py#L30).

## Pengukuran waktu dan metrik performa

[`ukur` di pengukuran.py, baris 33–62](pengukuran.py#L33-L62) memeriksa hasil terhadap fungsi bawaan `pow` sebelum memulai pengukuran. Pengujian memakai toleransi relatif $10^{-9}$ dan toleransi absolut $10^{-12}$ untuk mengakomodasi pembulatan bilangan `float`.

**Pseudocode pengukuran**

```text
UNTUK setiap tenor n
    Pastikan kedua hasil mendekati nilai acuan
    Lakukan pemanasan dan tentukan jumlah pengulangan tiap metode
    UNTUK ronde 1 sampai 9
        Tentukan urutan metode, tukar urutan setiap ronde
        UNTUK setiap metode dalam urutan ronde
            awal ← perf_counter_ns()
            Ulangi perhitungan maturitas sesuai jumlah pengulangan
            durasi ← perf_counter_ns() − awal
            Simpan durasi / jumlah pengulangan / 1000
        SELESAI
    SELESAI
    Hitung median tiap metode dan rasio waktu iteratif / rekursif
SELESAI
```

Waktu mencakup perhitungan maturitas beserta perkalian dengan pokok. Hitungan perkalian di tabel hanya mencakup bagian pangkat. Pembacaan CSV, penelusuran langkah, dan penggambaran grafik dilakukan di luar pengukuran.

## Hasil pengujian

Pokok tetap **149,62 unit** dengan bunga **0,5% per bulan**. Setiap titik menunjukkan median dari sembilan rata-rata waktu per perhitungan. Rasio I/R di atas 1 berarti versi rekursif membutuhkan waktu lebih singkat pada sesi itu.

![Grafik waktu iteratif dan rekursif untuk 10 tenor, dari 1 sampai 10.000 bulan](hasil/runtime_maturitas.png)

| n (bulan) | Iteratif (µs) | Rekursif (µs) | Rasio I/R | Perkalian iteratif | Perkalian rekursif |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0,172076 | 0,100568 | 1,71× | 1 | 0 |
| 12 | 0,425696 | 0,413123 | 1,03× | 12 | 4 |
| 24 | 0,647900 | 0,512061 | 1,27× | 24 | 5 |
| 60 | 1,309326 | 0,579932 | 2,26× | 60 | 8 |
| 120 | 2,422559 | 0,682349 | 3,55× | 120 | 9 |
| 500 | 9,375000 | 0,933252 | 10,05× | 500 | 13 |
| 1.000 | 18,817187 | 1,041895 | 18,06× | 1.000 | 14 |
| 4.096 | 98,018750 | 1,320068 | 74,25× | 4.096 | 12 |
| 8.191 | 204,512500 | 1,379932 | 148,20× | 8.191 | 24 |
| 10.000 | 253,675000 | 1,466113 | 173,03× | 10.000 | 17 |

[Sumber pengukuran dalam format CSV](hasil/hasil_maturitas.csv)

Pada 12 bulan, pengurangan dari 12 menjadi 4 perkalian hanya menghemat sekitar **2,95%** waktu karena pemanggilan fungsi dan pemeriksaan kondisi juga memerlukan waktu. Pada 10.000 bulan, metode iteratif memerlukan waktu sekitar **173,03 kali** waktu metode rekursif. Besarnya rasio dapat berubah ketika program dijalankan kembali.

Penghematan berasal dari pembagian pangkat dan penggunaan kembali hasil. Teknik penguadratan berulang juga dapat diterapkan secara iteratif.

## Referensi

- [Machine Learning Group – ULB, Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
- [CP-Algorithms, Binary Exponentiation](https://cp-algorithms.com/algebra/binary-exp.html)
- [BCcampus, Business Mathematics, 4.3 Compound Interest Formula](https://pressbooks.bccampus.ca/businessmathematics/chapter/472/)
- [Python Software Foundation, time.perf_counter_ns](https://docs.python.org/3/library/time.html#time.perf_counter_ns)
