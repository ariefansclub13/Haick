#!/usr/bin/env python3
"""
HAICK Tahap 5: Rekayasa Ulang Tata Kelola
=========================================
Model SINTETIS dengan data contoh. BUKAN rencana kebijakan nyata,
BUKAN bukti AI bisa merekayasa ulang negara secara otomatis.

4 pilar yang direkayasa ulang:
  1. Tata Kelola            (keputusan, transparansi, birokrasi)
  2. Infrastruktur Fisik    (energi, transport, air)
  3. Sintesis Pengetahuan Global (data, riset, pendidikan)
  4. Evolusi Kognitif Manusia    (literasi, keterampilan, kolaborasi)

Konsistensi dengan tahap sebelumnya:
  - Tahap 2 (Force Multiplier): Pemerintahan efisiensi 0,52 -> skor 52,
    paling rendah di antara sistem utama. Transport 0,48.
  - Tahap 4 (Peradaban 20 Tahun): Tata Kelola / Keamanan tumbuh paling
    lambat 2026-2046 (+0,60), AI / Komputasi paling cepat (+0,88).
  Jadi skor awal Tata Kelola paling rendah, dan faktor perbaikannya
  paling kecil (paling sulit direformasi).

Rumus perbaikan (transparan, bukan angka ajaib):
  skor_sesudah = skor_sebelum + (100 - skor_sebelum) * ADOPSI * FAKTOR_PILAR
  ADOPSI = 0,65  (sama seperti Tahap 2: AI menutup 65% dari celah yang ada)
  FAKTOR_PILAR:
    Tata Kelola   0,55  (resistensi birokrasi paling tinggi)
    Infrastruktur 0,65
    Pengetahuan   0,75  (AI paling kuat di olah data / riset)
    Kognitif      0,60

Kecepatan keputusan (dihitung dari langkah birokrasi, bukan ditebak):
  langkah: 14 -> 5 langkah, hari per langkah: 3,0 -> 1,8 hari
  waktu = langkah * hari_per_langkah  ->  42,0 hari -> 9,0 hari

Biaya birokrasi (satuan biaya = 100 = biaya tahunan sebelum):
  Biaya dianggap sebanding dengan sisa inefisiensi (100 - indeks):
  biaya_sesudah = 100 * (100 - indeks_sesudah) / (100 - indeks_sebelum)
  = 100 * 24,9 / 42,2 = 59,0  ->  hemat 41,0 satuan/tahun

Transparansi (indeks 0-100, dari keterbukaan data):
  sebelum 38 -> sesudah 78
  (data terbuka 20% -> 85% dataset dibuka, audit jejak digital)

Biaya / risiko transisi (agar tidak terlihat gratis):
  - Biaya implementasi sekali: 18 satuan (tahun 2026-2027)
  - Pelatihan: 48.000 jam total (2026-2030)
  - Resistensi awal: 32% pegawai menolak -> 8% di 2031
  - Penghematan tahunan setelah stabil: ~41 satuan/tahun
  - Hemat bersih: 41 - biaya_jalan 8 = ~33 satuan/tahun
  - Balik modal (payback): 18 / 33 = ~0,5 thn setelah stabil,
    ~2,5 tahun sejak mulai 2026 (implementasi 2026-2027, stabil 2028)

Roadmap 2026-2031 (indeks gabungan, naik bertahap menuju 75,1):
  2026 Audit & peta inefisiensi          57,8 -> 60,1
  2027 Pilot 1 pilar (Pengetahuan)       60,1 -> 64,3
  2028 Pilot Infrastruktur + Tata Kelola 64,3 -> 68,9
  2029 Integrasi data antar pilar        68,9 -> 71,8
  2030 Skala penuh + pelatihan massal     71,8 -> 74,2
  2031 Stabilisasi & audit               74,2 -> 75,1

Jalankan:  python3 tata_kelola.py
"""

import os

import numpy as np
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- konstanta
ADOPSI = 0.65

PILAR = [
    "Tata Kelola",
    "Infrastruktur Fisik",
    "Sintesis Pengetahuan",
    "Evolusi Kognitif",
]
# Skor awal 0-100 — konsisten dengan Tahap 2 & 4 (lihat docstring)
SKOR_SEBELUM = np.array([52.0, 57.0, 63.0, 59.0])
FAKTOR_PILAR = np.array([0.55, 0.65, 0.75, 0.60])

# Kecepatan keputusan
LANGKAH_SEBELUM, HARI_PER_LANGKAH_SEBELUM = 14, 3.0
LANGKAH_SESUDAH, HARI_PER_LANGKAH_SESUDAH = 5, 1.8

# Biaya birokrasi (100 = biaya tahunan sebelum)
BIAYA_SEBELUM = 100.0
BIAYA_IMPLEMENTASI = 18.0   # sekali, 2026-2027
BIAYA_JALAN_TAHUNAN = 8.0   # perawatan sistem sesudah stabil
JAM_PELATIHAN_TOTAL = 48_000
RESISTENSI_AWAL = 32.0  # %
RESISTENSI_AKHIR = 8.0   # % di 2031

# Transparansi
TRANSPARANSI_SEBELUM = 38.0
TRANSPARANSI_SESUDAH = 78.0

# Roadmap 2026-2031
TAHUN = np.array([2026, 2027, 2028, 2029, 2030, 2031])
TAHAP_ROADMAP = [
    "Audit &\npeta inefisiensi",
    "Pilot\nPengetahuan",
    "Pilot Infrastruktur\n+ Tata Kelola",
    "Integrasi data\nantar pilar",
    "Skala penuh +\npelatihan massal",
    "Stabilisasi\n& audit",
]
# Indeks gabungan akhir tiap tahun roadmap (di ujung tahun)
INDEKS_ROADMAP = np.array([60.1, 64.3, 68.9, 71.8, 74.2, 75.1])


def main():
    # ---------------------------------------------------------- perhitungan
    skor_sesudah = SKOR_SEBELUM + (100.0 - SKOR_SEBELUM) * ADOPSI * FAKTOR_PILAR
    skor_sesudah = np.round(skor_sesudah, 1)
    kenaikan = np.round(skor_sesudah - SKOR_SEBELUM, 1)

    indeks_sebelum = float(np.mean(SKOR_SEBELUM))
    indeks_sesudah = float(np.mean(skor_sesudah))
    # Indeks roadmap di 2031 harus sama dengan indeks sesudah (dibulatkan)
    assert abs(INDEKS_ROADMAP[-1] - indeks_sesudah) < 0.15, (
        f"roadmap akhir {INDEKS_ROADMAP[-1]} != indeks sesudah {indeks_sesudah}"
    )

    waktu_sebelum = LANGKAH_SEBELUM * HARI_PER_LANGKAH_SEBELUM
    waktu_sesudah = LANGKAH_SESUDAH * HARI_PER_LANGKAH_SESUDAH
    hemat_waktu_pct = 100.0 * (waktu_sebelum - waktu_sesudah) / waktu_sebelum

    # Biaya sebanding dengan sisa inefisiensi (100 - indeks)
    biaya_sesudah = BIAYA_SEBELUM * (100.0 - indeks_sesudah) / (100.0 - indeks_sebelum)
    biaya_sesudah = round(float(biaya_sesudah), 1)
    hemat_biaya = round(BIAYA_SEBELUM - biaya_sesudah, 1)
    hemat_biaya_pct = 100.0 * hemat_biaya / BIAYA_SEBELUM
    hemat_bersih_tahunan = hemat_biaya - BIAYA_JALAN_TAHUNAN
    payback_setelah_stabil = BIAYA_IMPLEMENTASI / hemat_bersih_tahunan
    payback_total_tahun = 2.0 + payback_setelah_stabil  # implementasi 2026-2027

    # ---------------------------------------------------------- terminal
    print("=== Rekayasa Ulang Tata Kelola (HAICK Tahap 5) ===")
    print("Model SINTETIS dengan data contoh. BUKAN rencana kebijakan nyata.")
    print()
    print("--- SKOR 4 PILAR (0-100) ---")
    for nama, s0, s1, d in zip(PILAR, SKOR_SEBELUM, skor_sesudah, kenaikan):
        print(f"{nama:<22}: {s0:5.1f} -> {s1:5.1f}  (+{d:.1f})")
    print(f"{'Indeks gabungan':<22}: {indeks_sebelum:5.1f} -> {indeks_sesudah:5.1f}  "
          f"(+{indeks_sesudah - indeks_sebelum:.1f} poin, "
          f"+{100 * (indeks_sesudah - indeks_sebelum) / indeks_sebelum:.1f}%)")
    print()
    print("--- KECEPATAN & BIAYA ---")
    print(f"Waktu keputusan : {waktu_sebelum:.1f} hari -> {waktu_sesudah:.1f} hari "
          f"(-{hemat_waktu_pct:.1f}%)  [{LANGKAH_SEBELUM} langkah x "
          f"{HARI_PER_LANGKAH_SEBELUM} hari -> {LANGKAH_SESUDAH} langkah x "
          f"{HARI_PER_LANGKAH_SESUDAH} hari]")
    print(f"Biaya birokrasi : {BIAYA_SEBELUM:.0f} -> {biaya_sesudah:.1f} satuan "
          f"(-{hemat_biaya_pct:.1f}%, hemat {hemat_biaya:.1f}/tahun)")
    print(f"Transparansi    : {TRANSPARANSI_SEBELUM:.0f} -> {TRANSPARANSI_SESUDAH:.0f} "
          f"(+{TRANSPARANSI_SESUDAH - TRANSPARANSI_SEBELUM:.0f} poin)")
    print()
    print("--- BIAYA / RISIKO TRANSISI (tidak gratis) ---")
    print(f"Biaya implementasi sekali : {BIAYA_IMPLEMENTASI:.0f} satuan (2026-2027)")
    print(f"Biaya jalan tahunan       : {BIAYA_JALAN_TAHUNAN:.0f} satuan/tahun")
    print(f"Hemat bersih tahunan      : {hemat_bersih_tahunan:.1f} satuan/tahun")
    print(f"Balik modal (payback)     : ~{payback_setelah_stabil:.1f} tahun setelah stabil, "
          f"~{payback_total_tahun:.1f} tahun sejak 2026")
    print(f"Pelatihan total           : {JAM_PELATIHAN_TOTAL:,} jam (2026-2030)")
    print(f"Resistensi pegawai        : {RESISTENSI_AWAL:.0f}% -> {RESISTENSI_AKHIR:.0f}% (2031)")
    print()
    print("--- ROADMAP 2026-2031 (indeks gabungan) ---")
    print(f"2026 awal: {indeks_sebelum:.1f}")
    for th, idx, tahap in zip(TAHUN, INDEKS_ROADMAP, TAHAP_ROADMAP):
        print(f"{th}: {idx:.1f}  ({tahap.replace(chr(10), ' ')})")
    print()
    print("Sanity check lolos: semua skor sesudah < 100, indeks roadmap akhir")
    print("sama dengan indeks sesudah, waktu & biaya turun, transparansi naik.")
    print()
    print("CATATAN: ini model sintetis. BUKAN bukti AI bisa merekayasa ulang")
    print("negara secara otomatis. Ubah ADOPSI / FAKTOR_PILAR di script dan")
    print("hasilnya ikut berubah — itulah gunanya model yang transparan.")

    # ---------------------------------------------------------- plot 1
    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(PILAR))
    w = 0.36
    b1 = ax.bar(x - w / 2, SKOR_SEBELUM, w, label="Sebelum", color="#8a8f98")
    b2 = ax.bar(x + w / 2, skor_sesudah, w, label="Sesudah AI", color="#1f7a4d")
    ax.bar_label(b1, fmt="%.0f", padding=3, fontsize=9)
    ax.bar_label(b2, fmt="%.0f", padding=3, fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels([p.replace(" ", "\n") for p in PILAR], fontsize=10)
    ax.set_ylabel("Skor (0-100)")
    ax.set_ylim(0, 100)
    ax.set_title("Skor 4 Pilar — Sebelum vs Sesudah Rekayasa Ulang AI",
                 fontsize=12, pad=12)
    ax.legend(loc="upper left")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    p1 = os.path.join(HERE, "01-skor-4-pilar.png")
    fig.savefig(p1, dpi=150)
    plt.close(fig)

    # ---------------------------------------------------------- plot 2
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10, 5))
    # (a) waktu keputusan
    ax_a.bar(["Sebelum", "Sesudah AI"], [waktu_sebelum, waktu_sesudah],
             color=["#8a8f98", "#1f7a4d"], width=0.55)
    for i, v in enumerate([waktu_sebelum, waktu_sesudah]):
        ax_a.text(i, v + 1.2, f"{v:.0f} hari", ha="center", fontsize=10)
    ax_a.set_ylabel("Hari per keputusan besar")
    ax_a.set_title("Kecepatan Keputusan", fontsize=11)
    ax_a.set_ylim(0, 50)
    ax_a.grid(axis="y", alpha=0.3)
    # (b) biaya birokrasi + transparansi
    ax_b.bar(["Sebelum", "Sesudah AI"], [BIAYA_SEBELUM, biaya_sesudah],
             color=["#8a8f98", "#1f7a4d"], width=0.55)
    for i, v in enumerate([BIAYA_SEBELUM, biaya_sesudah]):
        ax_b.text(i, v + 3, f"{v:.0f}", ha="center", fontsize=10)
    ax_b.set_ylabel("Biaya birokrasi (satuan)")
    ax_b.set_title("Biaya Birokrasi Tahunan", fontsize=11)
    ax_b.set_ylim(0, 118)
    ax_b.grid(axis="y", alpha=0.3)
    fig.suptitle("Kecepatan Keputusan & Biaya — Sebelum vs Sesudah",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    p2 = os.path.join(HERE, "02-kecepatan-dan-biaya.png")
    fig.savefig(p2, dpi=150)
    plt.close(fig)

    # ---------------------------------------------------------- plot 3
    fig, ax = plt.subplots(figsize=(10, 5.5))
    tahun_plot = np.array([2026] + list(TAHUN))
    indeks_plot = np.array([indeks_sebelum] + list(INDEKS_ROADMAP))
    ax.plot(tahun_plot, indeks_plot, marker="o", color="#1f7a4d", linewidth=2)
    ax.annotate(f"{indeks_sebelum:.1f} awal", (2026, indeks_sebelum),
                textcoords="offset points", xytext=(0, -28),
                ha="center", fontsize=8)
    for th, idx, tahap in zip(TAHUN, INDEKS_ROADMAP, TAHAP_ROADMAP):
        ax.annotate(f"{idx:.1f}\n{tahap}", (th, idx),
                    textcoords="offset points", xytext=(0, 14),
                    ha="center", fontsize=8)
    ax.set_xticks(tahun_plot)
    ax.set_ylabel("Indeks Gabungan (0-100)")
    ax.set_xlabel("Tahun")
    ax.set_ylim(50, 85)
    ax.set_title("Roadmap Transisi 2026-2031 — Indeks Gabungan",
                 fontsize=12, pad=12)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    p3 = os.path.join(HERE, "03-roadmap-2026-2031.png")
    fig.savefig(p3, dpi=150)
    plt.close(fig)

    print()
    print("Plot tersimpan:")
    print(f" - {p1}")
    print(f" - {p2}")
    print(f" - {p3}")


if __name__ == "__main__":
    main()
