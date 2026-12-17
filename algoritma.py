"""Kedua fungsi menerima n bulat nonnegatif. Validasi dilakukan sebelum pengukuran."""


def pangkat_iteratif(x, n):
    """Hitung x pangkat n dengan n perkalian."""
    hasil = 1.0
    for _ in range(n):
        hasil *= x
    return hasil


def pangkat_rekursif(x, n):
    """Hitung satu submasalah per tingkat, lalu pakai kembali hasilnya."""
    if n == 0:
        return 1.0
    if n == 1:
        return x
    separuh = pangkat_rekursif(x, n // 2)
    kuadrat = separuh * separuh
    if n % 2 == 0:
        return kuadrat
    return kuadrat * x


def maturitas(pokok, bunga, n, pangkat):
    """bunga berupa desimal per periode, contoh 0.005 berarti 0,5%."""
    return pokok * pangkat(1.0 + bunga, n)


def jumlah_kali_cepat(n):
    """Jumlah perkalian di dalam pangkat_rekursif, tanpa perkalian pokok."""
    if n == 0:
        return 0
    return n.bit_length() - 1 + n.bit_count() - 1


def jejak_cepat(n):
    """Kembalikan urutan pangkat yang terbentuk, satu baris per perkalian.

    Tiap pasangan (a, b) menyatakan x^a dikali x^b. Fungsi untuk demo
    ini dijalankan di luar pengukuran waktu.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("Pangkat harus bilangan bulat nonnegatif.")
    langkah = []

    def telusuri(k):
        if k <= 1:
            return
        m = k // 2
        telusuri(m)
        langkah.append((m, m))
        if k % 2:
            langkah.append((2 * m, 1))

    telusuri(n)
    return langkah
