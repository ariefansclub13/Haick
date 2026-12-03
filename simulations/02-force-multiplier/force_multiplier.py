"""
Simulasi Pemetaan AI / Force Multiplier — HAICK Tahap 2
======================================================

Model sintetis (data contoh, BUKAN data kota nyata).
Tujuan: menunjukkan secara transparan bagaimana "Force Multiplier"
dihitung di sini, bukan membuktikan AI bisa melipatgandakan
kekuatan negara secara otomatis.

Definisi operasional (yang dipakai di script ini):
    Force Multiplier(a) = Output_dengan_AI(a) / Output_tanpa_AI
    a = tingkat adopsi AI, 0.0 s.d. 1.0 (0% s.d. 100%)

Rumus yang dipakai — semua eksplisit, tidak ada yang disembunyikan:
  1. Output satu sistem  = beban * efisiensi
     Output kota        = jumlah output semua sistem
  2. Efisiensi dengan AI:
         e'(a) = e + (0.95 - e) * 0.65 * a
     Artinya: AI menutup 65% dari jarak menuju efisiensi 0.95,
     sebanding dengan adopsi. Efisiensi TIDAK PERNAH mencapai 1.0.
  3. Efek jaringan (terinspirasi Metcalfe, versi sederhana):
         S(a) = 1 + 0.9 * a^2
     Alasan a^2: nilai jaringan tumbuh dengan jumlah pasangan
     sistem yang terhubung, bukan linear. Koefisien 0.9 adalah
     ASUMSI model ini — bisa diubah, dan hasilnya ikut berubah.
         Multiplier(a) = (Output_langsung(a) / Output_awal) * S(a)

Skenario:
  (a) Tanpa AI            : a = 0, multiplier = 1.0x (baseline)
  (b) AI parsial          : AI hanya di 1 sistem (Energi, beban terbesar)
  (c) AI terintegrasi     : semua sistem terhubung, a = 0..1

Kerugian inefisiensi satu sistem = beban * (1 - efisiensi).
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch  # noqa: F401  (cadangan)
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- data kota
# (nama, efisiensi awal 0.45-0.85, beban / satuan output per hari)
SISTEM = [
    ("Energi",        0.62, 100),
    ("Air",           0.71,  80),
    ("Transport",     0.48,  90),
    ("Kesehatan",     0.58,  85),
    ("Pendidikan",    0.66,  70),
    ("Komunikasi",    0.78,  75),
    ("Pangan",        0.55,  80),
    ("Limbah",        0.45,  60),
    ("Keamanan",      0.69,  65),
    ("Ekonomi",       0.60,  95),
    ("Data",          0.82,  70),
    ("Pemerintahan",  0.52,  60),
]
NAMA = [s[0] for s in SISTEM]
EFF0 = np.array([s[1] for s in SISTEM], dtype=float)
BEBAN = np.array([s[2] for s in SISTEM], dtype=float)

# Koneksi antar sistem (pasangan indeks). Dibuat realistis: energi & data
# adalah hub, sisanya terhubung lewat rantai layanan sehari-hari.
EDGES = [
    (0, 2), (0, 3), (0, 5), (0, 10),          # Energi -> Transport, Kesehatan, Komunikasi, Data
    (1, 3), (1, 6), (1, 7),                   # Air -> Kesehatan, Pangan, Limbah
    (2, 8), (2, 9),                           # Transport -> Keamanan, Ekonomi
    (3, 4),                                   # Kesehatan -> Pendidikan
    (4, 9),                                   # Pendidikan -> Ekonomi
    (5, 10), (5, 11),                         # Komunikasi -> Data, Pemerintahan
    (6, 7),                                   # Pangan -> Limbah
    (8, 11),                                  # Keamanan -> Pemerintahan
    (9, 10), (9, 11),                         # Ekonomi -> Data, Pemerintahan
    (10, 11),                                 # Data -> Pemerintahan
]

# ---------------------------------------------------------------- rumus
def eff_ai(eff, a):
    """Efisiensi setelah AI pada tingkat adopsi a (0..1)."""
    return eff + (0.95 - eff) * 0.65 * a

def output_total(eff):
    return float(np.sum(BEBAN * eff))

def sinergi(a):
    """Efek jaringan, terinspirasi Metcalfe (sederhana): 1 + 0.9*a^2."""
    return 1.0 + 0.9 * a * a

def multiplier(a):
    """Force Multiplier pada adopsi a, beserta komponennya."""
    langsung = output_total(eff_ai(EFF0, a)) / output_total(EFF0)
    return langsung * sinergi(a), langsung, sinergi(a)

def kerugian(eff):
    return BEBAN * (1.0 - eff)

# ---------------------------------------------------------------- hitungan
def main():
    print("=== Pemetaan AI / Force Multiplier (model sintetis) ===")
    print(f"12 sistem kota, beban total = {BEBAN.sum():.0f} satuan/hari")
    out0 = output_total(EFF0)
    loss0 = kerugian(EFF0)
    print(f"Output tanpa AI  : {out0:.1f} satuan/hari  (baseline = 1.00x)")
    print(f"Total kerugian inefisiensi tanpa AI: {loss0.sum():.1f} satuan/hari")
    print()

    # Skenario (b): AI parsial, hanya Energi (beban terbesar)
    eff_parsial = EFF0.copy()
    eff_parsial[0] = eff_ai(EFF0[0], 1.0)
    mult_parsial = output_total(eff_parsial) / out0
    print(f"Skenario (b) AI parsial (hanya Energi): "
          f"output {output_total(eff_parsial):.1f} -> multiplier {mult_parsial:.3f}x")

    # Kurva adopsi
    adopsi = np.linspace(0, 1, 21)
    mults, langsungs, sinergis = [], [], []
    for a in adopsi:
        m, l, s = multiplier(a)
        mults.append(m); langsungs.append(l); sinergis.append(s)
    mults = np.array(mults); langsungs = np.array(langsungs)
    print()
    print("--- FORCE MULTIPLIER vs ADOPSI AI ---")
    for a in (0.0, 0.25, 0.5, 0.75, 1.0):
        m, l, s = multiplier(a)
        print(f"Adopsi {a*100:5.0f}% : multiplier {m:.2f}x "
              f"(efek langsung {l:.2f}x, sinergi jaringan {s:.2f}x)")

    # 5 sistem paling tidak efisien
    urutan = np.argsort(EFF0)  # menaik: paling tidak efisien dulu
    print()
    print("--- 5 SISTEM PALING TIDAK EFISIEN (sebelum AI) ---")
    for i in urutan[:5]:
        print(f"{NAMA[i]:14s}: efisiensi {EFF0[i]:.2f}, "
              f"kerugian {loss0[i]:.1f} satuan/hari")

    # Kerugian sesudah AI terintegrasi 100%
    eff100 = eff_ai(EFF0, 1.0)
    loss100 = kerugian(eff100)
    hemat = loss0.sum() - loss100.sum()
    print()
    print(f"Total kerugian sesudah AI 100% (efek langsung saja): {loss100.sum():.1f}")
    print(f"Kerugian yang bisa dihemat: {hemat:.1f} satuan/hari "
          f"({100*hemat/loss0.sum():.1f}% dari kerugian awal)")
    print(f"Output dengan AI 100% (termasuk sinergi): "
          f"{out0 * multiplier(1.0)[0]:.1f} satuan/hari")

    # Sanity check
    assert abs(multiplier(0.0)[0] - 1.0) < 1e-9
    assert np.all(eff100 < 1.0) and np.all(eff100 > EFF0)
    print()
    print("Sanity check lolos: multiplier(0%) = 1.00x, "
          "semua efisiensi naik tapi tetap < 1.0.")
    print()
    print("CATATAN: ini model sintetis dengan data contoh. BUKAN data")
    print("kota nyata, BUKAN bukti AI bisa melipatgandakan kekuatan")
    print("negara secara otomatis. Ubah angka 0.65 / 0.9 di script dan")
    print("hasilnya ikut berubah — itulah gunanya model yang transparan.")

    buat_plot_1(eff100)
    buat_plot_2(adopsi, mults, langsungs)
    buat_plot_3(loss0, loss100)
    print()
    print("Plot tersimpan:")
    for f in ["01-peta-jaringan-kota.png",
              "02-force-multiplier-vs-adopsi.png",
              "03-kerugian-inefisiensi.png"]:
        print(" -", os.path.join(OUT, f))


# ---------------------------------------------------------------- plot 1
def posisi_lingkaran(n, r=1.0):
    sudut = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)
    return np.column_stack([r * np.cos(sudut), r * np.sin(sudut)])

def buat_plot_1(eff100):
    pos = posisi_lingkaran(len(NAMA))
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    fig.subplots_adjust(left=0.03, right=0.88, top=0.82, bottom=0.05, wspace=0.25)
    sc = None
    for ax, eff, judul in [
        (axes[0], EFF0, "Sebelum AI\n(efisiensi 0.45 - 0.82)"),
        (axes[1], eff100, "Sesudah AI terintegrasi 100%\n(efisiensi 0.66 - 0.91)"),
    ]:
        for i, j in EDGES:
            ax.plot([pos[i, 0], pos[j, 0]], [pos[i, 1], pos[j, 1]],
                    color="#9aa5b1", lw=1.2, zorder=1)
        sc = ax.scatter(pos[:, 0], pos[:, 1], c=eff, s=BEBAN * 9,
                        cmap="RdYlGn", vmin=0.4, vmax=0.95,
                        edgecolors="black", linewidths=0.8, zorder=2)
        for k, nama in enumerate(NAMA):
            ax.text(pos[k, 0] * 1.25, pos[k, 1] * 1.25, nama,
                    ha="center", va="center", fontsize=8)
        ax.set_title(judul, fontsize=11, pad=8)
        ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.7, 1.7)
        ax.set_aspect("equal"); ax.axis("off")
    cax = fig.add_axes([0.90, 0.15, 0.02, 0.65])
    cbar = fig.colorbar(sc, cax=cax)
    cbar.set_label("Efisiensi (merah = rendah, hijau = tinggi)")
    fig.suptitle("Peta Jaringan Kota Sintetis — 12 Sistem, ukuran simpul = beban",
                 fontsize=12, y=0.97)
    fig.savefig(os.path.join(OUT, "01-peta-jaringan-kota.png"), dpi=150)
    plt.close(fig)

# ---------------------------------------------------------------- plot 2
def buat_plot_2(adopsi, mults, langsungs):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(adopsi * 100, mults, marker="o", lw=2.5,
            label="Force Multiplier total")
    ax.plot(adopsi * 100, langsungs, linestyle="--", lw=2,
            label="Efek langsung saja (tanpa sinergi jaringan)")
    ax.axhline(1.0, color="grey", lw=1, linestyle=":")
    ax.text(62, 1.04, "baseline 1.00x (tanpa AI)", fontsize=9, color="grey")
    for a in (0.25, 0.5, 1.0):
        m, _, _ = multiplier(a)
        ax.annotate(f"{m:.2f}x", (a * 100, m), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=10, fontweight="bold")
    ax.set_xlabel("Tingkat adopsi AI (%)")
    ax.set_ylabel("Force Multiplier (output dengan AI / tanpa AI)")
    ax.set_title("Force Multiplier vs Adopsi AI — naik non-linear\n"
                 "karena efek langsung + sinergi jaringan (1 + 0.9·a²)")
    ax.set_xlim(0, 100); ax.set_ylim(0.9, max(mults) * 1.15)
    ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "02-force-multiplier-vs-adopsi.png"), dpi=150)
    plt.close(fig)

# ---------------------------------------------------------------- plot 3
def buat_plot_3(loss0, loss100):
    urutan = np.argsort(loss0)[::-1]  # kerugian terbesar dulu
    nama = [NAMA[i] for i in urutan]
    x = np.arange(len(nama))
    w = 0.38
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar(x - w / 2, loss0[urutan], w, label="Sebelum AI", color="#c0392b")
    ax.bar(x + w / 2, loss100[urutan], w, label="Sesudah AI 100%", color="#27ae60")
    ax.set_xticks(x); ax.set_xticklabels(nama, rotation=35, ha="right")
    ax.set_ylabel("Kerugian inefisiensi (satuan/hari)")
    ax.set_title("Kerugian Inefisiensi per Sistem — Sebelum vs Sesudah AI\n"
                 "Limbah & Transport paling boros; keduanya paling banyak dihemat")
    ax.legend(); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "03-kerugian-inefisiensi.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
