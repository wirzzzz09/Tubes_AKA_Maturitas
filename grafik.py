"""Gambar grafik dari hasil CSV. Opsi --ukur menyimpan percobaan terpisah."""
import argparse
import csv
from datetime import datetime
from pathlib import Path

from pengukuran import bandingkan

DASAR = Path(__file__).resolve().parent


def baca_csv(berkas):
    with berkas.open(encoding="utf-8-sig", newline="") as sumber:
        return list(csv.DictReader(sumber))


def ukur_baru():
    # Setiap pengukuran mendapat folder tersendiri agar data laporan tetap utuh.
    with (DASAR / "data/amount.csv").open(encoding="utf-8-sig") as data:
        pokok = float(next(csv.DictReader(data))["Amount"])
    hasil = bandingkan(pokok, 0.005)
    folder = DASAR / "hasil/lokal" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    berkas = folder / "hasil_maturitas.csv"
    with berkas.open("x", encoding="utf-8-sig", newline="") as file:
        penulis = csv.DictWriter(file, fieldnames=hasil[0])
        penulis.writeheader()
        penulis.writerows(hasil)
    return berkas


def angka(x):
    return f"{x:,.3f}".rstrip("0").rstrip(".").translate(str.maketrans(".,", ",."))


def gambar(data, tujuan):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if not data:
        raise ValueError("CSV pengukuran kosong.")
    data = sorted(data, key=lambda baris: int(baris["n"]))
    n = [int(baris["n"]) for baris in data]
    it = [float(baris["iteratif_us"]) for baris in data]
    rek = [float(baris["rekursif_us"]) for baris in data]
    if min(n) < 0 or min(it + rek) <= 0:
        raise ValueError("Tenor harus nonnegatif dan waktu harus positif.")
    tinta, abu = "#122F43", "#496477"
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=150, facecolor="white")
    fig.subplots_adjust(left=0.095, bottom=0.19, right=0.83, top=0.78)
    fig.text(0.04, 0.90, "Waktu eksekusi per perhitungan", fontsize=20,
             color=tinta, weight="bold")
    fig.text(0.04, 0.835, "Median dari " + str(data[0]["ronde"]) +
             " ronde per algoritma  ·  " + str(len(n)) + " tenor",
             fontsize=11, color=abu)
    if min(n) > 0:
        ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(which="major", color="#DAE4EB", linewidth=0.8)
    ax.set_axisbelow(True)
    for nilai, label, warna, titik in [(it, "Iteratif", "#3658C9", "o"),
                                       (rek, "Rekursif", "#007568", "D")]:
        ax.plot(n, nilai, color=warna, marker=titik, markersize=6.5, linewidth=2.4,
                markeredgewidth=0.8, markeredgecolor="white", label=label)
    if min(n) > 0:
        ax.set_xticks([1, 10, 100, 1000, 10000], ["1", "10", "100", "1.000", "10.000"])
        ax.set_xlim(0.9, max(n) * 1.08)
    ax.set_ylim(min(it + rek) / 1.6, max(it + rek) * 1.75)
    ax.yaxis.set_major_formatter(lambda v, pos: angka(v) if v >= 0.001 else f"{v:g}")
    ax.set_ylabel("Waktu (µs)", labelpad=10, color=tinta, fontsize=11)
    ax.set_xlabel("Tenor dalam bulan (n)", labelpad=10, color=tinta, fontsize=11)
    ax.tick_params(which="both", length=0, colors=abu, pad=8, labelsize=10)
    for sisi in ax.spines.values():
        sisi.set_visible(False)
    ax.legend(loc="upper right", bbox_to_anchor=(1.16, 1.22), ncol=2,
              frameon=False, fontsize=11, labelcolor=tinta)
    # Perkecil risiko label bertumpuk bila waktu akhir kedua metode hampir sama.
    for nilai, warna, arah in [(it, "#3658C9", 1), (rek, "#007568", -1)]:
        dy = 10 * arah if abs(ax.transData.transform((n[-1], it[-1]))[1] -
                            ax.transData.transform((n[-1], rek[-1]))[1]) < 36 else 0
        ax.annotate(angka(nilai[-1]) + " µs", (n[-1], nilai[-1]),
                    xytext=(13, dy), textcoords="offset points", va="center",
                    weight="bold", color=warna, fontsize=11)
    catatan = "Kedua sumbu memakai skala logaritmik." if min(n) else "Sumbu waktu memakai skala logaritmik."
    fig.text(0.04, 0.035, catatan + " Waktu yang lebih rendah berarti perhitungan lebih cepat.",
             fontsize=9, color=abu)
    fig.savefig(tujuan, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    pilih = parser.add_mutually_exclusive_group()
    pilih.add_argument("--ukur", action="store_true", help="Uji 10 tenor pada baris pertama, bunga 0,5%%.")
    pilih.add_argument("--csv", type=Path, help="CSV hasil unduhan aplikasi.")
    args = parser.parse_args()
    berkas = ukur_baru() if args.ukur else args.csv or DASAR / "hasil/hasil_maturitas.csv"
    tujuan = berkas.with_suffix(".png") if args.csv else berkas.with_name("runtime_maturitas.png")
    gambar(baca_csv(berkas), tujuan)
    print("Data", berkas)
    print("Grafik", tujuan)


if __name__ == "__main__":
    main()
