"""Antarmuka untuk praktikum perbandingan dua algoritma perpangkatan."""
import math
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algoritma import pangkat_iteratif, pangkat_rekursif, maturitas, jumlah_kali_cepat, jejak_cepat
from pengukuran import UKURAN, bandingkan

st.set_page_config(page_title="Maturitas · AKA", layout="wide", page_icon="📈")
HIJAU = "#00796C"
BIRU = "#355CCD"
BUNDEL = Path(__file__).parent / "data" / "amount.csv"


def angka(x, desimal=2):
    if abs(x) >= 1e10:
        return f"{x:.4e}".replace(".", ",")
    return f"{x:,.{desimal}f}".translate(str.maketrans(".,", ",."))


@st.cache_data(show_spinner=False, max_entries=3)
def baca_nominal(sumber):
    data = pd.read_csv(sumber, usecols=["Amount"], encoding="utf-8-sig", skip_blank_lines=False)
    a = pd.to_numeric(data["Amount"], errors="coerce")
    if a.empty or a.isna().any() or not a.between(0, 1e15).all():
        raise ValueError("Data Amount tidak valid.")
    return a


def grafik(df, log_waktu):
    fig = go.Figure()
    for nama, kolom, warna, bentuk in [
        ("Iteratif", "iteratif_us", BIRU, "circle"),
        ("Rekursif", "rekursif_us", HIJAU, "diamond"),
    ]:
        fig.add_scatter(
            x=df["n"], y=df[kolom], name=nama, mode="lines+markers",
            line=dict(width=2.6, color=warna),
            marker=dict(size=8, symbol=bentuk, line=dict(color="white", width=1)),
            hovertemplate="n = %{x:,.0f}<br>" + nama + " · %{y:.4f} µs<extra></extra>",
        )
    umum = dict(gridcolor="#E2E9ED", zeroline=False, showline=False, automargin=True)
    fig.update_xaxes(**umum, type="log" if min(df["n"]) > 0 else "linear",
                     title="Jumlah bulan (n)" + (" · skala log" if min(df["n"]) > 0 else ""),
                     tickvals=[1, 10, 100, 1000, 10000] if min(df["n"]) > 0 else None,
                     ticktext=["1", "10", "100", "1.000", "10.000"] if min(df["n"]) > 0 else None)
    fig.update_yaxes(**umum, type="log" if log_waktu else "linear",
                     dtick=1 if log_waktu else None,
                     title="Waktu (µs)" + (" · skala log" if log_waktu else ""),
                     rangemode="normal" if log_waktu else "tozero")
    fig.update_layout(template="plotly_white", height=300, margin=dict(t=5, b=5, l=5, r=15),
                      font=dict(family="Arial", size=12, color="#405866"), separators=",.",
                      showlegend=False, hovermode="x unified", dragmode=False,
                      paper_bgcolor="white", plot_bgcolor="white")
    return fig


st.markdown("""
<style>
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMainBlockContainer"] {max-width:1250px; padding:2.65rem 2.2rem 2.5rem;}
.st-key-masukan,.st-key-hasil,.st-key-rincian {
  border-color:#dbe4e8!important; background:white; border-radius:16px!important;}
[data-testid="stVerticalBlock"] {gap:.73rem;}
.head{display:flex; align-items:center;gap:10px; font-size:11px; line-height:16px; color:#38616c;
font-weight:700; letter-spacing:1.45px;}
.head b {background:#065b53;color:white;padding:5px 9px;border-radius:7px;}
.title{font-weight:720; letter-spacing:-1.4px; font-size:clamp(27px,3vw,37px);line-height:1.22;margin:13px 0 6px;}
.sub{font-size:15px; color:#506773;line-height:1.5; margin-bottom:12px;}
.panel{font-size:19px;line-height:1.3;letter-spacing:-.5px;font-weight:700;margin:3px 0 5px;}
.tag{font-size:11px; color:#08695f;font-weight:700;letter-spacing:1.1px;margin-bottom:3px;}
.note{font-size:13px;color:#526A75;line-height:1.5;margin-bottom:5px;}
.result{display:flex;align-items:stretch;gap:12px; margin-bottom:6px;}
.metric{background:#eaf4f2;flex:1;min-width:0;padding:15px 18px;border-radius:12px;}
.metric strong {display:block;color:#07594F;letter-spacing:-.8px;font-size:clamp(20px,2.3vw,29px);line-height:1.55;overflow-wrap:anywhere;}
.metric span{display:block;font-weight:600;font-size:13px;}
.metric small{font-size:12.5px;color:#436660;overflow-wrap:anywhere;}
.metric.secondary{background:#eef2fd;}.secondary strong,.secondary small{color:#334f9c}
.info{font-size:14px;color:#344d5d;background:#f3f6f8;border-radius:9px;padding:12px 16px;line-height:1.52;}
.keys{font-size:13px;font-weight:600;display:flex;align-items:center;gap:17px;margin-top:5px;}
.keys i{font-size:15px;font-style:normal;}
@media(max-width:680px){[data-testid="stMainBlockContainer"]{padding:3.1rem 1rem 1.6rem;}
.result{flex-wrap:wrap;gap:7px;}.metric{min-width:125px;padding:12px;}.head{font-size:10px;}}
</style>
<div class="head"><b>AKA</b> ANALISIS KOMPLEKSITAS ALGORITMA &nbsp; / &nbsp; IF-49-01</div>
<div class="title">Simulasi nilai jatuh tempo</div>
<div class="sub">Hitung bunga majemuk dan bandingkan waktu eksekusi perpangkatan naif dengan perpangkatan cepat.</div>
""", unsafe_allow_html=True)

kiri, kanan = st.columns([0.34, 0.66], gap="medium")
with kiri, st.container(border=True, key="masukan"):
    st.markdown('<div class="tag">01 &nbsp; SIMULASI</div><div class="panel">Parameter perhitungan</div>', unsafe_allow_html=True)
    with st.expander("Sumber nominal transaksi"):
        st.caption("Data bawaan memuat semua nominal dari creditcard.csv. Urutan baris asli dipertahankan.")
        file = st.file_uploader("Pilih CSV lain dengan kolom Amount", type="csv")
        st.markdown("[Sumber data di Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)")
    try:
        nominal = baca_nominal(file if file is not None else BUNDEL)
    except (ValueError, OSError, UnicodeError):
        st.error("Gunakan CSV dengan kolom Amount berisi angka 0 hingga 10¹⁵ tanpa nilai kosong. Gunakan titik untuk desimal.")
        st.stop()
    st.markdown(f'<div class="note">{"CSV pilihan" if file else "Data bawaan"} · {angka(len(nominal), 0)} transaksi tersedia</div>', unsafe_allow_html=True)
    baris = st.number_input("Nomor baris data", min_value=1, max_value=len(nominal), value=1, step=1,
                            help="Baris pertama setelah judul kolom bernomor 1.")
    p = float(nominal.iloc[baris - 1])
    st.markdown(f'<div class="info">Nominal awal &nbsp; <b>{angka(p)}</b> unit</div>', unsafe_allow_html=True)
    if p == 0:
        st.caption("Kasus batas. Pokok nol menghasilkan nilai jatuh tempo nol.")
    jenis = st.radio("Produk", ["Deposito", "Pinjaman"], horizontal=True)
    persen = st.number_input("Bunga per bulan (%)", 0.0, 5.0, 0.5, 0.05, format="%.3f")
    bunga = persen / 100
    n = st.number_input("Tenor dalam bulan (n)", 0, 10000, 12, step=1)
    metode = st.selectbox("Algoritma kalkulator", ["Bandingkan keduanya", "Iteratif", "Rekursif"])
    st.caption("Hasil berubah otomatis. Grafik dan tabel selalu menguji kedua algoritma pada masukan yang sama.")
    ukur_ulang = st.button("Ukur ulang waktu", type="primary", width="stretch")
    st.caption("Model A = P × (1 + r)ⁿ. Bunga tetap, tanpa setoran, cicilan, pajak, atau biaya. Tenor ekstrem hanya untuk uji komputasi.")

with kanan, st.container(border=True, key="hasil"):
    judul = "Saldo deposito" if jenis == "Deposito" else "Jumlah pelunasan"
    st.markdown(f'<div class="tag">02 &nbsp; HASIL</div><div class="panel">{judul} setelah {angka(n, 0)} bulan</div>', unsafe_allow_html=True)
    pilihan = {"Iteratif": pangkat_iteratif, "Rekursif": pangkat_rekursif}
    nilai = {m: maturitas(p, bunga, n, f) for m, f in pilihan.items() if metode == m or metode.startswith("Bandingkan")}
    kartu = ""
    for nama, hasil in nilai.items():
        cepat = nama == "Rekursif"
        kali = jumlah_kali_cepat(n) if cepat else n
        kartu += f"""<div class="metric {'' if cepat else 'secondary'}">
        <span>{nama} · {'O(log n)' if cepat else 'O(n)'}</span>
        <strong>{angka(hasil)}</strong><small>{angka(kali, 0)} perkalian untuk pangkat</small></div>"""
    st.markdown(f'<div class="result">{kartu}</div>', unsafe_allow_html=True)
    if len(nilai) == 2 and not math.isclose(*nilai.values(), rel_tol=1e-9, abs_tol=1e-12):
        st.warning("Perbedaan melebihi toleransi numerik.")
    st.caption(f"Nilai dalam satuan data asli. Bunga terakumulasi sebesar {angka(next(iter(nilai.values())) - p)} unit. Tampilan dibulatkan.")
    st.markdown('<div style="height:1px;background:#dce5e7;margin:15px 0"></div>', unsafe_allow_html=True)
    st.markdown('<div class="tag">03 &nbsp; PENGUKURAN</div><div class="panel">Waktu eksekusi per perhitungan</div>', unsafe_allow_html=True)
    kiri2, kanan2 = st.columns([0.6, 0.4])
    with kiri2:
        st.markdown('<div class="keys"><span style="color:#355CCD"><i>●</i> &nbsp;Iteratif</span><span style="color:#00796C"><i>◆</i> &nbsp;Rekursif</span></div>', unsafe_allow_html=True)
    with kanan2:
        log = st.toggle("Skala log waktu", value=True)
    ukuran = sorted(set(UKURAN) | {int(n)})
    identitas = (p, bunga, tuple(ukuran))
    if ukur_ulang or st.session_state.get("parameter") != identitas:
        with st.spinner("Mengukur waktu kedua algoritma…"):
            st.session_state.tabel = pd.DataFrame(bandingkan(p, bunga, ukuran))
            st.session_state.parameter = identitas
    df = st.session_state.tabel
    st.plotly_chart(grafik(df, log), theme=None, config={"displayModeBar": False, "scrollZoom": False})
    pilih = df[df.n == n].iloc[0]
    it, rek = pilih.iteratif_us, pilih.rekursif_us
    unggul = "Iteratif" if it < rek else "Rekursif"
    selisih = max(it, rek) / min(it, rek)
    pesan = (f"{unggul} lebih cepat sekitar <b>{angka(selisih)}×</b> pada pengukuran ini."
             if selisih >= 1.05 else "Selisih di bawah 5%. Ulangi pengukuran untuk memeriksa kestabilannya.")
    st.markdown(f'<div class="info">Pada <b>n = {angka(n,0)}</b>, iteratif memerlukan {angka(it,3)} µs dan rekursif {angka(rek,3)} µs. {pesan}</div>', unsafe_allow_html=True)
    st.caption("Median 9 ronde per algoritma. Waktu lebih rendah berarti lebih cepat. Arahkan kursor ke titik untuk melihat angkanya.")

with st.container(border=True, key="rincian"):
    a, b = st.columns([0.72, 0.28])
    with a:
        st.markdown('<div class="tag">04 &nbsp; RINCIAN</div><div class="panel">Perbandingan per tenor</div>', unsafe_allow_html=True)
    with b:
        st.download_button("Unduh hasil CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           "hasil_maturitas.csv", "text/csv", width="stretch", on_click="ignore")
    tampil = pd.DataFrame({
        "Tenor (bulan)": df.n,
        "Iteratif (µs)": df.iteratif_us,
        "Rekursif (µs)": df.rekursif_us,
        "Rasio I / R": df.rasio_iteratif_per_rekursif,
        "Kali iteratif": df.kali_iteratif,
        "Kali rekursif": df.kali_rekursif,
    })
    st.dataframe(tampil, hide_index=True, height="content", column_config={
        k: st.column_config.NumberColumn(format="%.4f") for k in list(tampil.columns)[1:4]})
    st.caption("Rasio I / R di atas 1 berarti rekursif lebih cepat. Jumlah perkalian hanya mencakup operasi pemangkatan.")
    with st.expander("Cara membaca hasil dan memeriksa algoritma"):
        st.markdown("""
- **Iteratif** memulai hasil dari 1 dan mengalikannya dengan basis sebanyak n kali.
- **Rekursif** menghitung satu pangkat separuh, lalu menguadratkan hasilnya. Jika n ganjil, kalikan sekali lagi dengan basis. Untuk n = 0 atau 1, hasil langsung dikembalikan.
- **Kasus uji** mencakup 4.096 dan 8.191. Keduanya memiliki 13 digit biner, tetapi butuh 12 dan 24 perkalian rekursif. Tenor yang dipilih ditambahkan bila belum ada.
- **Pengukuran** memakai perf_counter_ns. Program memanaskan fungsi dan menyesuaikan pengulangan sebelum mengambil median 9 rata-rata per panggilan. Waktu baca CSV dan render grafik dikeluarkan.
- **Ketelitian** diperiksa terhadap pow di luar pengukuran dengan toleransi relatif 10⁻⁹ dan absolut 10⁻¹². Perbedaan kecil dapat muncul akibat pembulatan float. Hasil berlaku untuk simulasi akademik.
""")

# Penelusuran memakai data pangkat saja dan tidak masuk dalam proses pengukuran.
with st.container(border=True):
    st.markdown('<div class="tag">05 &nbsp; DEMO</div><div class="panel">Langkah perpangkatan</div>',
                unsafe_allow_html=True)
    st.caption("Bandingkan cara kedua fungsi membentuk pangkat. Perkalian dengan pokok dilakukan setelahnya.")
    if n == 0:
        st.write("Untuk n = 0, kedua fungsi mengembalikan 1 tanpa perkalian. Saldo akhir sama dengan pokok.")
    else:
        urutan = [int(n)]
        while urutan[-1] > 1:
            urutan.append(urutan[-1] // 2)
        st.write("Urutan pangkat saat fungsi rekursif dipanggil")
        st.code(" → ".join(angka(k, 0) for k in urutan), language=None)
        st.write(f"Gunakan x = 1 + r = **{angka(1 + bunga, 5)}**. "
                 "Geser langkah untuk melihat hasil pada setiap metode.")
        langkah = st.slider("Jumlah perkalian yang sudah dilakukan", 0, int(n), int(n))
        jejak = jejak_cepat(int(n))
        kolom_i, kolom_r = st.columns(2, gap="medium")
        with kolom_i:
            st.markdown(f"**Iteratif · {langkah} dari {n} perkalian**")
            if langkah:
                st.latex(rf"x^{{{langkah - 1}}} \times x = x^{{{langkah}}}")
            else:
                st.latex("x^0 = 1")
            st.caption("Faktor saat ini " + angka(pangkat_iteratif(1 + bunga, langkah), 8))
        with kolom_r:
            tahap = min(langkah, len(jejak))
            st.markdown(f"**Rekursif · {tahap} dari {len(jejak)} perkalian**")
            if tahap:
                a, b = jejak[tahap - 1]
                pangkat = a + b
                st.latex(rf"x^{{{a}}} \times x^{{{b}}} = x^{{{pangkat}}}")
            else:
                pangkat = 1
                st.latex("x^1 = x")
            st.caption("Faktor saat ini " + angka(pangkat_rekursif(1 + bunga, pangkat), 8))
            if langkah >= len(jejak):
                st.write(f"Pangkat {n} sudah tercapai dalam {len(jejak)} perkalian.")
        if jejak:
            with st.expander("Tampilkan seluruh perkalian rekursif"):
                st.table(pd.DataFrame([
                    {"Langkah": i, "Operasi": "Kuadratkan" if a == b else "Kalikan dengan x",
                     "Pangkat awal": a, "Pangkat pengali": b, "Pangkat hasil": a + b}
                    for i, (a, b) in enumerate(jejak, start=1)
                ]).set_index("Langkah"))
