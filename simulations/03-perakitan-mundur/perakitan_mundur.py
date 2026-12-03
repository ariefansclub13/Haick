"""
Perakitan Mundur — HAICK Tahap 3
================================
Simulasi pembalikan URUTAN PROSES (reverse process), BUKAN pembalikan
waktu fisik nyata.

Produk contoh: Modul Sensor Navigasi Drone (sederhana, konkret).
7 tahap maju (t = 0 -> 100):
  1. Bijih logam
  2. Pemurnian material
  3. Sintesis komponen
  4. Fabrikasi sirkuit
  5. Pengelasan / perakitan fisik
  6. Pemrograman / firmware
  7. Produk jadi

Lalu 7 tahap mundur (t = 100 -> 200): produk "terurai kembali" tahap
demi tahap ke bahan mentah dan kode dasar — persis seperti "Observasi
Perakitan Mundur", tapi di sini sebagai model yang
transparan dan bisa dicek angkanya.

BATASAN FISIKA — BACA DULU, INI PENTING:
  * Simetri-T dalam fisika partikel berlaku untuk hukum gerak
    mikroskopis yang reversibel. Itu TIDAK sama dengan memutar
    mundur waktu makroskopik dan membongkar mesin secara otomatis.
  * Di model ini, membalik urutan proses justru BUTUH ENERGI
    TAMBAHAN (membongkar, memisahkan, menghapus firmware) dan
    entropi total TETAP NAIK. Tidak ada yang gratis.
  * Recovery tidak 100%: sebagian material hilang/rusak saat
    dibongkar (di model ini 92% massa bisa dipulihkan).
  * Ini model matematis dari urutan proses, bukan bukti time
    travel, bukan bukti artefak alien bisa diurai otomatis.

Satuan waktu: 1 satuan = 1 hari kerja simulasi (total maju 100 hari,
mundur 100 hari). Massa kg, energi MJ, entropi J/K (indeks proses).
"""

import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------
# Data tahap — angka contoh yang konsisten dan bisa dicek
# ----------------------------------------------------------------------
# (nama, durasi_hari, energi_MJ, massa_terakit_akhir_kg,
#  kompleksitas_akhir_indeks_0_100, info_bits)
TAHAP = [
    ("1. Bijih logam",            10,   5.0, 0.00,   2,      0),
    ("2. Pemurnian material",     15,  18.0, 0.30,  10,    120),
    ("3. Sintesis komponen",      15,  25.0, 0.90,  28,    950),
    ("4. Fabrikasi sirkuit",      20,  40.0, 1.60,  55,   4200),
    ("5. Pengelasan / perakitan", 15,  22.0, 2.20,  78,   6800),
    ("6. Pemrograman / firmware", 15,   8.0, 2.40,  95,  12400),
    ("7. Produk jadi",            10,   2.0, 2.40, 100,  13800),
]

MASSA_BAHAN_MENTAH_AWAL_KG = 12.0   # bijih yang masuk
RECOVERY_MUNDUR = 0.92              # 92% massa bisa dipulihkan saat dibongkar
ENERGI_BONGKAR_PER_TAHAP_MJ = 6.0   # energi tambahan per tahap saat mundur

DURASI = [t[1] for t in TAHAP]
ENERGI = np.array([t[2] for t in TAHAP], dtype=float)
MASSA = np.array([t[3] for t in TAHAP], dtype=float)
KOMPLEKS = np.array([t[4] for t in TAHAP], dtype=float)
BITS = np.array([t[5] for t in TAHAP], dtype=float)

TOTAL_WAKTU_MAJU = sum(DURASI)              # 100
TOTAL_ENERGI_MAJU = ENERGI.sum()            # 120 MJ
TOTAL_ENERGI_MUNDUR = ENERGI_BONGKAR_PER_TAHAP_MJ * len(TAHAP)  # 42 MJ
TOTAL_ENERGI = TOTAL_ENERGI_MAJU + TOTAL_ENERGI_MUNDUR          # 162 MJ
MASSA_AKHIR_PRODUK = MASSA[-1]              # 2.40 kg
MASSA_DIPULIHKAN = MASSA_AKHIR_PRODUK * RECOVERY_MUNDUR  # 2.208 kg
MASSA_HILANG = MASSA_AKHIR_PRODUK - MASSA_DIPULIHKAN     # 0.192 kg


def smoothstep(x):
    """Transisi halus 0 -> 1 untuk x di [0, 1]."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def bangun_kurva():
    """Bangun kurva t = 0..200 (maju 0-100, mundur 100-200)."""
    t = np.linspace(0, 200, 2001)
    kompleks = np.zeros_like(t)
    massa = np.zeros_like(t)
    energi_kum = np.zeros_like(t)
    entropi = np.zeros_like(t)  # indeks entropi proses, naik terus

    # Batas waktu tiap tahap maju
    batas = np.cumsum([0] + DURASI)  # 0,10,25,40,60,75,90,100

    # Entropi: naik ~2.0 J/K per MJ energi yang dipakai (indeks proses),
    # ditambah 0.5 per tahap yang dilewati. Sengaja dibuat monoton naik
    # di maju MAUPUN mundur — membongkar juga menghasilkan entropi.
    for i, tt in enumerate(t):
        if tt <= 100:
            # --- MAJU: cari tahap yang sedang berjalan ---
            if tt >= 100:
                s, frac = len(TAHAP) - 1, 1.0
            else:
                s = int(np.searchsorted(batas, tt, side="right") - 1)
                s = min(max(s, 0), len(TAHAP) - 1)
                a, b = batas[s], batas[s + 1]
                frac = smoothstep((tt - a) / (b - a))
            c0 = KOMPLEKS[s - 1] if s > 0 else 0.0
            m0 = MASSA[s - 1] if s > 0 else 0.0
            kompleks[i] = c0 + (KOMPLEKS[s] - c0) * frac
            massa[i] = m0 + (MASSA[s] - m0) * frac
            e = ENERGI[:s].sum() + ENERGI[s] * frac
            energi_kum[i] = e
            entropi[i] = 2.0 * e + 0.5 * (s + frac)
        else:
            # --- MUNDUR: t=100..200, tahap dibalik 7 -> 1 ---
            u = tt - 100.0  # 0..100
            if u >= 100:
                k, frac = len(TAHAP) - 1, 1.0
            else:
                k = int(np.searchsorted(batas, u, side="right") - 1)
                k = min(max(k, 0), len(TAHAP) - 1)
                a, b = batas[k], batas[k + 1]
                frac = smoothstep((u - a) / (b - a))
            s = len(TAHAP) - 1 - k  # tahap yang sedang dibongkar
            c1 = KOMPLEKS[s]
            c0 = KOMPLEKS[s - 1] if s > 0 else 0.0
            m1 = MASSA[s]
            m0 = MASSA[s - 1] if s > 0 else 0.0
            kompleks[i] = c1 - (c1 - c0) * frac
            massa[i] = m1 - (m1 - m0) * frac
            e_bongkar = ENERGI_BONGKAR_PER_TAHAP_MJ * (k + frac)
            energi_kum[i] = TOTAL_ENERGI_MAJU + e_bongkar
            entropi[i] = 2.0 * energi_kum[i] + 0.5 * (7 + k + frac)
    return t, kompleks, massa, energi_kum, entropi, batas


def plot1_timeline(batas):
    """Plot 1: diagram alir / timeline 7 tahap maju vs mundur."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 5.5), sharex=True)
    fig.suptitle("Perakitan Mundur — Timeline 7 Tahap (Maju vs Mundur)",
                 fontsize=13, fontweight="bold")
    warna = plt.cm.viridis(np.linspace(0.15, 0.85, len(TAHAP)))

    # Maju: t 0-100 — di dalam bar hanya nomor tahap (nama lengkap
    # tidak muat di bar 10-20 hari); pemetaan nomor->nama ada di xlabel.
    for s, (nama, dur, *_rest) in enumerate(TAHAP):
        ax1.broken_barh([(batas[s], dur)], (0.5, 0.8), facecolors=warna[s])
        ax1.text(batas[s] + dur / 2, 0.9, str(s + 1),
                 ha="center", va="center",
                 fontsize=12, color="white", fontweight="bold")
        ax1.text(batas[s] + dur / 2, 0.28, f"{dur} hari",
                 ha="center", va="center", fontsize=8)
    ax1.set_ylim(0, 1.3)
    ax1.set_yticks([])
    ax1.set_title("MAJU  (t = 0 → 100):  bijih logam → produk jadi", fontsize=11)
    ax1.grid(axis="x", alpha=0.3)

    # Mundur: t 100-200, urutan dibalik, digambar pada sumbu 100-200
    for s in range(len(TAHAP) - 1, -1, -1):
        nama, dur = TAHAP[s][0], TAHAP[s][1]
        idx = len(TAHAP) - 1 - s  # 0 = tahap 7 dibongkar pertama
        mulai = 100 + batas[idx]
        ax2.broken_barh([(mulai, dur)], (0.5, 0.8), facecolors=warna[s])
        ax2.text(mulai + dur / 2, 0.9, str(s + 1),
                 ha="center", va="center",
                 fontsize=12, color="white", fontweight="bold")
        ax2.text(mulai + dur / 2, 0.28, f"{dur} hari",
                 ha="center", va="center", fontsize=8)
    ax2.set_ylim(0, 1.3)
    ax2.set_yticks([])
    ax2.set_xlim(0, 200)
    ax2.set_xlabel("Waktu simulasi (hari)\n"
                   "1 Bijih logam  •  2 Pemurnian  •  3 Sintesis  •  "
                   "4 Fabrikasi  •  5 Pengelasan  •  6 Pemrograman  •  "
                   "7 Produk jadi", fontsize=9)
    ax2.set_title("MUNDUR  (t = 100 → 200):  produk jadi → bijih logam + kode dasar",
                  fontsize=11)
    ax2.grid(axis="x", alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(HERE, "01-timeline-tahap.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot2_kompleks_massa(t, kompleks, massa):
    """Plot 2: kompleksitas & massa terakit vs waktu (maju + mundur)."""
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    ax1.plot(t, kompleks, color="#1f77b4", linewidth=2.5,
             label="Kompleksitas (indeks 0–100)")
    ax1.axvline(100, color="gray", linestyle="--", linewidth=1.5)
    ax1.text(102, 6, "titik balik t = 100", fontsize=9, rotation=90,
             va="bottom", color="gray")
    ax1.set_xlabel("Waktu simulasi (hari)")
    ax1.set_ylabel("Kompleksitas (indeks 0–100)", color="#1f77b4")
    ax1.tick_params(axis="y", labelcolor="#1f77b4")
    ax1.set_xlim(0, 200)
    ax1.set_ylim(0, 112)
    ax1.grid(alpha=0.3)
    ax1.annotate("Produk jadi\nkompleksitas 100",
                 xy=(100, 100), xytext=(52, 84),
                 arrowprops=dict(arrowstyle="->", color="#1f77b4"),
                 fontsize=9)
    ax1.annotate("Terurai kembali\nke 0 (kode dasar)",
                 xy=(200, 0), xytext=(168, 26),
                 arrowprops=dict(arrowstyle="->", color="#1f77b4"),
                 fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(t, massa, color="#d62728", linewidth=2.5,
             label="Massa terakit (kg)")
    ax2.set_ylabel("Massa terakit (kg)", color="#d62728")
    ax2.tick_params(axis="y", labelcolor="#d62728")
    ax2.set_ylim(0, 2.9)
    ax2.text(128, 2.62, f"Massa produk {MASSA_AKHIR_PRODUK:.2f} kg",
             fontsize=9, color="#d62728")
    fig.suptitle("Kompleksitas & Massa Terakit vs Waktu — Naik Saat Maju, "
                 "Turun Saat Mundur", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(HERE, "02-kompleksitas-massa.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot3_energi_entropi(t, energi_kum, entropi):
    """Plot 3: energi kumulatif & entropi vs waktu — keduanya TERUS NAIK."""
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    ax1.plot(t, energi_kum, color="#2ca02c", linewidth=2.5,
             label="Energi kumulatif (MJ)")
    ax1.axvline(100, color="gray", linestyle="--", linewidth=1.5)
    ax1.text(102, 12, "titik balik t = 100", fontsize=9, rotation=90,
             va="bottom", color="gray")
    ax1.set_xlabel("Waktu simulasi (hari)")
    ax1.set_ylabel("Energi kumulatif (MJ)", color="#2ca02c")
    ax1.tick_params(axis="y", labelcolor="#2ca02c")
    ax1.set_xlim(0, 200)
    ax1.set_ylim(0, TOTAL_ENERGI * 1.12)
    ax1.grid(alpha=0.3)
    ax1.annotate(f"Maju: {TOTAL_ENERGI_MAJU:.0f} MJ",
                 xy=(100, TOTAL_ENERGI_MAJU), xytext=(28, 152),
                 arrowprops=dict(arrowstyle="->", color="#2ca02c"),
                 fontsize=9)
    ax1.annotate(f"Total: {TOTAL_ENERGI:.0f} MJ\n(+{TOTAL_ENERGI_MUNDUR:.0f} MJ biaya bongkar)",
                 xy=(196, TOTAL_ENERGI), xytext=(128, 168),
                 arrowprops=dict(arrowstyle="->", color="#2ca02c"),
                 fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(t, entropi, color="#9467bd", linewidth=2.0, linestyle="--",
             label="Entropi proses (indeks J/K)")
    ax2.set_ylabel("Entropi proses (indeks)", color="#9467bd")
    ax2.tick_params(axis="y", labelcolor="#9467bd")
    # Sumbu entropi dibuat lebih lebar (0-500) supaya garis ungu tidak
    # menempel persis di atas garis hijau — keduanya naik, tapi nilainya
    # berbeda dan harus tetap bisa dibedakan.
    ax2.set_ylim(0, 500)
    fig.suptitle("Energi & Entropi vs Waktu — Keduanya TERUS NAIK, "
                 "Bahkan Saat Mundur", fontsize=12, fontweight="bold")
    fig.text(0.5, 0.01,
             "Poin jujur: membalik urutan proses butuh kerja tambahan. "
             "Waktu fisik tidak diputar balik di sini.",
             ha="center", fontsize=9, style="italic")
    fig.tight_layout(rect=[0, 0.04, 1, 0.94])
    out = os.path.join(HERE, "03-energi-entropi.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main():
    print("=== Simulasi Perakitan Mundur (HAICK Tahap 3) ===")
    print("Produk: Modul Sensor Navigasi Drone — 7 tahap")
    print(f"Bahan mentah masuk : {MASSA_BAHAN_MENTAH_AWAL_KG:.2f} kg bijih logam")
    print(f"Massa produk jadi  : {MASSA_AKHIR_PRODUK:.2f} kg")
    print(f"Kompleksitas puncak: {KOMPLEKS[-1]:.0f} / 100  "
          f"({BITS[-1]:.0f} bit informasi)")
    print()
    print("--- TABEL TAHAP MAJU ---")
    print(f"{'Tahap':28s} {'Durasi':>7s} {'Energi':>8s} "
          f"{'Massa':>7s} {'Kompleks':>9s}")
    for nama, dur, e, m, c, b in TAHAP:
        print(f"{nama:28s} {dur:5d} h  {e:6.1f} MJ {m:5.2f} kg "
              f"{c:7.0f} /100")
    print()
    print("--- ANGKA KUNCI ---")
    print(f"Durasi maju total   : {TOTAL_WAKTU_MAJU} hari")
    print(f"Durasi mundur total : {TOTAL_WAKTU_MAJU} hari")
    print(f"Energi maju total   : {TOTAL_ENERGI_MAJU:.0f} MJ")
    print(f"Energi bongkar total: {TOTAL_ENERGI_MUNDUR:.0f} MJ "
          f"({ENERGI_BONGKAR_PER_TAHAP_MJ:.0f} MJ x 7 tahap)")
    print(f"Energi total        : {TOTAL_ENERGI:.0f} MJ")
    print(f"Massa dipulihkan    : {MASSA_DIPULIHKAN:.3f} kg "
          f"({RECOVERY_MUNDUR * 100:.0f}% dari produk)")
    print(f"Massa hilang/rusak  : {MASSA_HILANG:.3f} kg")
    print(f"Efisiensi massa     : "
          f"{MASSA_AKHIR_PRODUK / MASSA_BAHAN_MENTAH_AWAL_KG * 100:.0f}% "
          f"bijih menjadi produk")
    print()
    print("CATATAN: ini model pembalikan URUTAN PROSES, bukan pembalikan")
    print("waktu fisik. Simetri-T mikroskopis tidak sama dengan memutar")
    print("mundur waktu makroskopik. Membongkar butuh energi tambahan")
    print("dan entropi tetap naik — lihat plot 3.")

    t, kompleks, massa, energi_kum, entropi, batas = bangun_kurva()

    # Sanity check — gagal keras kalau modelnya tidak konsisten
    assert abs(kompleks[1000] - 100.0) < 1.0, kompleks[1000]  # t=100
    assert abs(kompleks[-1]) < 1.0, kompleks[-1]               # t=200 -> 0
    assert abs(massa[1000] - MASSA_AKHIR_PRODUK) < 0.05
    assert abs(massa[-1]) < 0.05
    assert abs(energi_kum[1000] - TOTAL_ENERGI_MAJU) < 1.0
    assert abs(energi_kum[-1] - TOTAL_ENERGI) < 1.0
    assert entropi[-1] > entropi[1000] > entropi[0], "entropi harus naik terus"
    print()
    print("Sanity check lolos: kompleksitas 100 di t=100, 0 di t=200;")
    print("massa 2.40 kg di t=100, 0 di t=200; energi 120 MJ di t=100,")
    print("162 MJ di t=200; entropi naik terus (maju maupun mundur).")

    p1 = plot1_timeline(batas)
    p2 = plot2_kompleks_massa(t, kompleks, massa)
    p3 = plot3_energi_entropi(t, energi_kum, entropi)
    print()
    print("Plot tersimpan:")
    for p in (p1, p2, p3):
        print(" -", p)


if __name__ == "__main__":
    main()
