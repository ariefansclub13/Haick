#!/usr/bin/env python3
"""
HAICK Tahap 4: Peta Peradaban & Ancaman 20 Tahun (2026-2046)
===========================================================
Model SKENARIO, bukan ramalan. Futurologi di sini artinya:
kita ambil perkembangan dunia saat ini, pasang asumsi yang
transparan (kurva logistik / S-curve), lalu lihat apa yang
terjadi kalau asumsi itu benar. Ubah asumsi -> hasil berubah.

Rumus logistik (S-curve), untuk tiap domain:
    A(t) = K / (1 + exp(-r * (t - t_mid)))
    K = 1.0 (adopsi penuh = 100%), r = laju, t_mid = tahun
    titik belok (adopsi 50%).

Indeks Peradaban = rata-rata terbobot adopsi 6 domain x 100.

Ancaman: Skor Risiko = Probabilitas (0-1) x Dampak (1-10),
skala 0-10. Probabilitas berubah seiring adopsi domain
pemicunya. Ini model sintetis, bukan data resmi.

Hanya numpy + matplotlib.
Jalankan: python3 peradaban_20_tahun.py
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Konstanta / parameter
# ------------------------------------------------------------------
YEARS = np.arange(2026, 2047)  # 2026..2046 inklusif
TAHUN_PETA = [2026, 2031, 2036, 2041, 2046]

# 6 domain peradaban: (nama, bobot indeks, r baseline, t_mid baseline)
DOMAINS = [
    ("AI / Komputasi",        0.25, 0.35, 2032),
    ("Energi",                0.20, 0.22, 2036),
    ("Transport / Antariksa", 0.15, 0.25, 2038),
    ("Biotek / Kesehatan",    0.15, 0.27, 2035),
    ("Material / Manufaktur", 0.15, 0.20, 2037),
    ("Tata Kelola / Keamanan", 0.10, 0.15, 2040),
]

# 3 skenario: HANYA geser t_mid (tahun titik belok).
# Sengaja tidak mengubah r: mengubah r saja membuat kurva
# Pesimis malah lebih tinggi di tahun awal (ekor logistik
# yang lebih datar), jadi skenario tidak monoton.
# Geser t_mid menjamin Pesimis < Baseline < Optimis di
# semua tahun. Pesimis = titik belok 4 tahun lebih lambat,
# Optimis = 4 tahun lebih cepat.
SCENARIOS = {
    "Pesimis":  {"r_mult": 1.00, "t_shift": +4},
    "Baseline": {"r_mult": 1.00, "t_shift": 0},
    "Optimis":  {"r_mult": 1.00, "t_shift": -4},
}

# 6 ancaman: (nama, p0 2026, dampak 1-10, domain pemicu, koefisien)
# p(t) = clip(p0 + koef * (A_pemicu(t) - A_pemicu(2026)), 0.05, 0.95)
# koef positif = risiko naik kalau domain itu maju, negatif = turun.
THREATS = [
    # nama,                      p0,   dampak, pemicu (indeks domain), koef
    # Koefisien sengaja dijaga agar p(t) tidak mentok di 0,95
    # terlalu dini: risiko harus tetap bergerak sampai 2046.
    ("Kesenjangan teknologi",    0.55, 8, 0, +0.40),
    ("Ketergantungan energi",    0.60, 7, 1, -0.30),
    ("Disinformasi AI",          0.48, 9, 0, +0.50),
    ("Kerentanan infrastruktur", 0.45, 8, 2, +0.30),
    ("Ketimpangan akses",        0.58, 7, 0, +0.35),
    ("Risiko tata kelola",       0.62, 8, 5, -0.50),
]


def logistik(tahun, r, t_mid, K=1.0):
    """Kurva S logistik, hasil 0..K."""
    return K / (1.0 + np.exp(-r * (tahun - t_mid)))


def adopsi_domain(skenario):
    """Return array bentuk (6 domain, 21 tahun) untuk satu skenario."""
    p = SCENARIOS[skenario]
    out = []
    for _nama, _bobot, r0, mid0 in DOMAINS:
        r = r0 * p["r_mult"]
        mid = mid0 + p["t_shift"]
        out.append(logistik(YEARS.astype(float), r, mid))
    return np.array(out)


def indeks_peradaban(adopsi):
    """Rata-rata terbobot x 100."""
    bobot = np.array([d[1] for d in DOMAINS])
    return (adopsi.T @ bobot) * 100.0


def risiko_ancaman(adopsi_baseline):
    """Return array (6 ancaman, 21 tahun), skala 0-10."""
    out = []
    for _nama, p0, dampak, pemicu, koef in THREATS:
        a = adopsi_baseline[pemicu]
        p = p0 + koef * (a - a[0])
        p = np.clip(p, 0.05, 0.95)
        out.append(p * dampak)
    return np.array(out)


def ranking_ancaman(risiko, tahun_target):
    """Ranking ancaman di satu tahun, (nama, skor) terurut menurun."""
    idx = int(np.where(YEARS == tahun_target)[0][0])
    skor = risiko[:, idx]
    urutan = np.argsort(skor)[::-1]
    return [(THREATS[i][0], float(skor[i])) for i in urutan]


def main():
    print("=== Peta Peradaban & Ancaman 20 Tahun (2026-2046) ===")
    print("Model SKENARIO (kurva logistik), BUKAN ramalan pasti.")
    print()

    # --- hitung semua skenario ---
    adopsi = {s: adopsi_domain(s) for s in SCENARIOS}
    indeks = {s: indeks_peradaban(adopsi[s]) for s in SCENARIOS}
    risiko = risiko_ancaman(adopsi["Baseline"])

    # --- angka kunci: indeks peradaban ---
    print("--- INDEKS PERADABAN (0-100) ---")
    for s in ["Pesimis", "Baseline", "Optimis"]:
        print(f"{s:9s}: 2026 = {indeks[s][0]:5.1f}  |  2046 = {indeks[s][-1]:5.1f}  "
              f"|  naik +{indeks[s][-1] - indeks[s][0]:.1f} poin")

    # --- domain tumbuh paling cepat (Baseline, kenaikan absolut) ---
    print()
    print("--- PERTUMBUHAN DOMAIN (Baseline, 2026 -> 2046) ---")
    tumbuh = []
    for i, (nama, _b, _r, _m) in enumerate(DOMAINS):
        a0, a1 = adopsi["Baseline"][i, 0], adopsi["Baseline"][i, -1]
        tumbuh.append((nama, a0, a1, a1 - a0))
        print(f"{nama:22s}: {a0:.2f} -> {a1:.2f}  (+{a1 - a0:.2f})")
    tercepat = max(tumbuh, key=lambda x: x[3])
    print(f"Domain tumbuh paling cepat: {tercepat[0]} (+{tercepat[3]:.2f})")

    # --- ranking ancaman Baseline ---
    print()
    print("--- ANCAMAN TERTINGGI (Baseline, skor 0-10) ---")
    for tahun in [2026, 2036, 2046]:
        rank = ranking_ancaman(risiko, tahun)
        print(f"{tahun}: " + " | ".join(f"{n} {s:.1f}" for n, s in rank[:3]))

    # --- sanity check ---
    assert np.all((adopsi["Baseline"] >= 0) & (adopsi["Baseline"] <= 1.0))
    assert np.all(indeks["Pesimis"] < indeks["Baseline"])
    assert np.all(indeks["Baseline"] < indeks["Optimis"])
    assert np.all((risiko >= 0.5) & (risiko <= 9.5))
    print()
    print("Sanity check lolos: adopsi 0..1, Pesimis < Baseline < Optimis")
    print("di SEMUA tahun, skor risiko dalam 0-10.")

    # ==================================================================
    # PLOT 1: kurva adopsi 6 domain, Baseline
    # ==================================================================
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, (nama, _b, _r, _m) in enumerate(DOMAINS):
        ax.plot(YEARS, adopsi["Baseline"][i] * 100, marker="o",
                markersize=3, linewidth=2, label=nama)
    ax.set_title("Adopsi Teknologi 6 Domain Peradaban, 2026-2046 (Baseline)",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("Tingkat adopsi (%)")
    ax.set_xlim(2026, 2046)
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig("01-adopsi-6-domain.png", dpi=150)
    plt.close(fig)

    # ==================================================================
    # PLOT 2: heatmap risiko ancaman (Baseline)
    # ==================================================================
    # kolom = tahun peta, baris = ancaman
    cols = [int(np.where(YEARS == t)[0][0]) for t in TAHUN_PETA]
    mat = risiko[:, cols]  # (6, 5)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    im = ax.imshow(mat, cmap="Reds", vmin=0, vmax=10, aspect="auto")
    ax.set_xticks(range(len(TAHUN_PETA)))
    ax.set_xticklabels([str(t) for t in TAHUN_PETA])
    ax.set_yticks(range(len(THREATS)))
    ax.set_yticklabels([t[0] for t in THREATS])
    ax.set_title("Peta Panas Risiko Ancaman (Baseline) — skor 0-10\n"
                 "Risiko = Probabilitas x Dampak", fontsize=12, fontweight="bold")
    ax.set_xlabel("Tahun")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            warna = "white" if v > 5.5 else "black"
            ax.text(j, i, f"{v:.1f}", ha="center", va="center",
                    color=warna, fontsize=10, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, shrink=0.85)
    cbar.set_label("Skor risiko (0-10)")
    fig.tight_layout()
    fig.savefig("02-heatmap-risiko.png", dpi=150)
    plt.close(fig)

    # ==================================================================
    # PLOT 3: indeks peradaban, 3 skenario
    # ==================================================================
    fig, ax = plt.subplots(figsize=(10, 5.5))
    gaya = {"Pesimis": ("--", "tab:red"), "Baseline": ("-", "tab:blue"),
            "Optimis": ("-", "tab:green")}
    for s in ["Pesimis", "Baseline", "Optimis"]:
        ls, c = gaya[s]
        ax.plot(YEARS, indeks[s], linestyle=ls, color=c, linewidth=2,
                label=f"{s} (2046: {indeks[s][-1]:.0f})")
    ax.set_title("Indeks Peradaban Gabungan, 2026-2046 — 3 Skenario",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("Indeks peradaban (0-100)")
    ax.set_xlim(2026, 2046)
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=10, loc="upper left")
    fig.tight_layout()
    fig.savefig("03-indeks-3-skenario.png", dpi=150)
    plt.close(fig)

    print()
    print("CATATAN: ini model skenario dengan data contoh dan asumsi")
    print("S-curve yang transparan. BUKAN prediksi pasti, BUKAN data")
    print("resmi. Ubah r / t_mid di script dan hasilnya ikut berubah.")
    print()
    print("Plot tersimpan:")
    print(" - 01-adopsi-6-domain.png")
    print(" - 02-heatmap-risiko.png")
    print(" - 03-indeks-3-skenario.png")


if __name__ == "__main__":
    main()
