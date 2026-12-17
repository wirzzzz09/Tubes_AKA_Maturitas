import csv
import math
import unittest
from pathlib import Path
from algoritma import pangkat_iteratif, pangkat_rekursif, jumlah_kali_cepat, maturitas, jejak_cepat
from pengukuran import ukur, UKURAN


class UjiMaturitas(unittest.TestCase):
    def test_pangkat(self):
        for x in [1.0, 1.001, 1.005, 1.05]:
            for n in [0, 1, 2, 3, 5, 10, 12, 24, 60, 120, 500, 1000, 4096, 8191, 10000]:
                for fungsi in [pangkat_iteratif, pangkat_rekursif]:
                    with self.subTest(x=x, n=n, fungsi=fungsi.__name__):
                        self.assertTrue(math.isclose(fungsi(x, n), x**n, rel_tol=1e-9))

    def test_contoh_dan_batas(self):
        for fungsi in [pangkat_iteratif, pangkat_rekursif]:
            self.assertAlmostEqual(maturitas(149.62, 0.005, 12, fungsi), 158.84823421116643)
            self.assertEqual(maturitas(149.62, 0.005, 0, fungsi), 149.62)
            self.assertEqual(maturitas(0, 0.005, 24, fungsi), 0)
            self.assertEqual(maturitas(25691.16, 0, 10000, fungsi), 25691.16)

    def test_perkalian(self):
        for n, harapan in [(0, 0), (1, 0), (2, 1), (3, 2), (12, 4),
                           (4096, 12), (8191, 24), (10000, 17)]:
            self.assertEqual(jumlah_kali_cepat(n), harapan)

    def test_semua_nominal(self):
        sumber = Path(__file__).parent / "data" / "amount.csv"
        with sumber.open(encoding="utf-8") as f:
            data = [float(d["Amount"]) for d in csv.DictReader(f)]
        self.assertEqual(len(data), 284807)
        self.assertEqual(data.count(0.0), 1825)
        self.assertEqual(max(data), 25691.16)
        for p in data:
            a = maturitas(p, 0.005, 12, pangkat_iteratif)
            b = maturitas(p, 0.005, 12, pangkat_rekursif)
            self.assertTrue(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12))

    def test_jejak_semua_tenor(self):
        self.assertEqual(jejak_cepat(12), [(1, 1), (2, 1), (3, 3), (6, 6)])
        for n in range(10001):
            langkah = jejak_cepat(n)
            self.assertEqual(len(langkah), jumlah_kali_cepat(n))
            pangkat = min(1, n)
            for a, b in langkah:
                self.assertEqual(a, pangkat)
                self.assertIn(b, (1, a))
                pangkat = a + b
            self.assertEqual(pangkat, n)

    def test_data_laporan(self):
        path = Path(__file__).parent / "hasil/hasil_maturitas.csv"
        with path.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r["n"]) for r in rows], list(UKURAN))
        for r in rows:
            n = int(r["n"])
            self.assertEqual(int(r["ronde"]), 9)
            self.assertEqual(int(r["kali_iteratif"]), n)
            self.assertEqual(int(r["kali_rekursif"]), jumlah_kali_cepat(n))
            for nama, fungsi in [("iteratif", pangkat_iteratif), ("rekursif", pangkat_rekursif)]:
                nilai = maturitas(float(r["pokok"]), float(r["bunga_per_bulan"]), n, fungsi)
                self.assertTrue(math.isclose(nilai, float(r["nilai_" + nama]), rel_tol=1e-9))
                self.assertGreater(float(r[nama + "_us"]), 0.0)
            rasio = float(r["iteratif_us"]) / float(r["rekursif_us"])
            self.assertAlmostEqual(rasio, float(r["rasio_iteratif_per_rekursif"]), delta=0.0002)

    def test_input_tidak_valid(self):
        for p, r, n in [(1, 0.01, -1), (1, 0, 0.5), (-3, 0, 1), (1, 0.06, 30)]:
            with self.assertRaises(ValueError):
                ukur(p, r, n)


if __name__ == "__main__":
    unittest.main()
