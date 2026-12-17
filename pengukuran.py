"""Ukur dua implementasi pada input yang identik. Bisa dijalankan tanpa Streamlit."""
import csv
import math
import statistics
import sys
from time import perf_counter_ns
from pathlib import Path

from algoritma import pangkat_iteratif, pangkat_rekursif, maturitas, jumlah_kali_cepat

UKURAN = (1, 12, 24, 60, 120, 500, 1000, 4096, 8191, 10000)
RONDE = 9
TARGET_NS = 2_000_000  # sasaran kira-kira 2 ms per kelompok pemanggilan


def durasi(pangkat, pokok, bunga, n, banyak):
    awal = perf_counter_ns()
    for _ in range(banyak):
        maturitas(pokok, bunga, n, pangkat)
    return perf_counter_ns() - awal


def kalibrasi(pangkat, pokok, bunga, n):
    banyak = 1
    while banyak < 131072:
        t = durasi(pangkat, pokok, bunga, n, banyak)
        if t >= TARGET_NS:
            return banyak
        banyak *= 2
    return banyak


def ukur(pokok, bunga, n):
    if not (isinstance(n, int) and 0 <= n <= 10000):
        raise ValueError("Tenor harus bilangan bulat 0 sampai 10.000.")
    if not (math.isfinite(pokok) and 0 <= pokok <= 1e15 and 0 <= bunga <= 0.05):
        raise ValueError("Periksa nominal dan bunga. Batas bunga simulasi 5% per bulan.")
    fungsi = [pangkat_iteratif, pangkat_rekursif]
    nilai = [maturitas(pokok, bunga, n, f) for f in fungsi]
    # Pangkat bawaan Python hanya sebagai acuan kebenaran di luar pengukuran.
    acuan = pokok * pow(1.0 + bunga, n)
    if not all(math.isclose(v, acuan, rel_tol=1e-9, abs_tol=1e-12) for v in nilai):
        raise ArithmeticError("Ada hasil berbeda dari nilai acuan.")
    for f in fungsi:
        durasi(f, pokok, bunga, n, 5)  # pemanasan
    banyak = [kalibrasi(f, pokok, bunga, n) for f in fungsi]
    waktu = [[], []]
    for ronde in range(RONDE):
        urutan = (0, 1) if ronde % 2 == 0 else (1, 0)
        for i in urutan:
            ns = durasi(fungsi[i], pokok, bunga, n, banyak[i])
            waktu[i].append(ns / banyak[i] / 1000)
    it, rek = (statistics.median(daftar) for daftar in waktu)
    return {
        "pokok": pokok, "bunga_per_bulan": bunga, "n": n,
        "nilai_iteratif": nilai[0], "nilai_rekursif": nilai[1],
        "iteratif_us": round(it, 6), "rekursif_us": round(rek, 6),
        "rasio_iteratif_per_rekursif": round(it / rek, 4),
        "kali_iteratif": n, "kali_rekursif": jumlah_kali_cepat(n),
        "ulangan_iteratif_per_ronde": banyak[0], "ulangan_rekursif_per_ronde": banyak[1],
        "ronde": RONDE,
    }


def bandingkan(pokok, bunga, daftar_n=UKURAN):
    return [ukur(pokok, bunga, n) for n in sorted(set(daftar_n))]


if __name__ == "__main__":
    asal = Path(__file__).parent / "data" / "amount.csv"
    with asal.open(encoding="utf-8") as file:
        p = float(next(csv.DictReader(file))["Amount"])
    data = bandingkan(p, 0.005)
    keluaran = csv.DictWriter(sys.stdout, fieldnames=data[0].keys(), lineterminator="\n")
    keluaran.writeheader()
    keluaran.writerows(data)
