#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HAICK Benchmark — tantangan / benchmark sukarela dan transparan.
HAICK Benchmark — voluntary, transparent challenges.

Apa yang dilakukan script ini / What this script does (ID + EN):
  1. Menjalankan 5 simulasi HAICK asli dan memeriksa angka kuncinya
     terhadap nilai referensi yang sudah diketahui (PASS/FAIL).
     Runs the 5 original HAICK simulations and checks their key numbers
     against known reference values (PASS/FAIL).
  2. Menghitung skor total 0-100 (5 simulasi x 20 poin).
     Computes a total score 0-100 (5 simulations x 20 points).
  3. Menilai 3 tantangan optimasi dengan rumus yang transparan:
     Scores 3 optimisation challenges with transparent formulas:
       a. Warp Challenge       — minimalkan energi total / minimise total energy
       b. Force Multiplier     — maksimalkan multiplier dengan anggaran adopsi
                                maximise the multiplier under an adoption budget
       c. Tata Kelola / Governance — maksimalkan indeks dengan anggaran adopsi
                                maximise the index under an adoption budget
  4. Memverifikasi pengiriman hasil (submission) lewat --submission file.json.
     Verifies a result submission via --submission file.json.

Keikutsertaan selalu sukarela. Tidak ada auto-submit, tidak ada
penyebaran paksa, tidak ada koneksi jaringan.
Participation is always voluntary. No auto-submit, no forced
distribution, no network connection.

Hanya butuh stdlib + numpy. / Only stdlib + numpy required.
Jalankan / Run:
    python3 benchmark.py                    # cek referensi + contoh tantangan
    python3 benchmark.py --submission hasil.json   # nilai satu pengiriman
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

# --------------------------------------------------------------------------
# Lokasi / Locations
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent          # haick-open/
BENCH = Path(__file__).resolve().parent                # haick-open/benchmark/
SIMS = {
    "warp": ROOT / "simulations" / "01-warp-drive" / "warp_drive_sim.py",
    "force-multiplier": ROOT / "simulations" / "02-force-multiplier" / "force_multiplier.py",
    "perakitan-mundur": ROOT / "simulations" / "03-perakitan-mundur" / "perakitan_mundur.py",
    "peradaban-20-tahun": ROOT / "simulations" / "04-peradaban-20-tahun" / "peradaban_20_tahun.py",
    "tata-kelola": ROOT / "simulations" / "05-tata-kelola" / "tata_kelola.py",
}
SIM_DIRS = {k: v.parent for k, v in SIMS.items()}

# Nilai referensi yang sudah diketahui (dari hasil simulasi asli).
# Known reference values (from the original simulation runs).
REFERENCE = {
    "warp_theta": -1.124e7,        # kontraksi depan, /detik
    "warp_energy": 1.086e45,       # energi total dinding, Joule
    "fm_mult_100": 2.55,          # Force Multiplier pada adopsi 100%
    "pm_energy": 162.0,           # energi total, MJ
    "pm_recovery": 92.0,          # recovery massa, %
    "pb_baseline_2046": 90.3,     # Indeks Peradaban Baseline 2046
    "tk_before": 57.8,            # Indeks Tata Kelola sebelum
    "tk_after": 75.1,             # Indeks Tata Kelola sesudah
}

# --------------------------------------------------------------------------
# Inti matematika Warp (disalin dari warp_drive_sim.py, rumus yang sama)
# Warp core maths (same formulas as warp_drive_sim.py)
# --------------------------------------------------------------------------
C = 299792458.0
G = 6.67430e-11
V_MAX = 1.5 * C


def _dshape(r_s, R, sigma):
    """df/dr_s analitik untuk fungsi bentuk Alcubierre."""
    r_s = np.asarray(r_s, dtype=float)
    denom = 2.0 * np.tanh(sigma * R)
    t1 = np.tanh(sigma * (r_s + R))
    t2 = np.tanh(sigma * (r_s - R))
    return sigma * ((1.0 - t1**2) - (1.0 - t2**2)) / denom


def warp_theta_peak(R, sigma):
    """Puncak kontraksi depan (nilai theta paling negatif), /detik."""
    x = np.linspace(-250, 250, 2000)
    r = np.abs(x)
    r = np.where(r < 1e-9, 1e-9, r)
    theta = V_MAX * _dshape(r, R, sigma) * (x / r)
    return float(np.min(theta))


def warp_energy_total(R, sigma):
    """Perkiraan energi total dinding (Joule), metode yang sama seperti
    warp_drive_sim.py: puncak |T00| pada v=1, y=R/2, dikali v^2 dan
    volume dinding 4*pi*R^2/sigma."""
    r_grid = np.linspace(1, 250, 1000)
    dfdr = _dshape(r_grid, R, sigma)
    geom = (R / 2.0) ** 2 / np.maximum(r_grid, 1e-9) ** 2
    t00_unit = -(C**2 / (8.0 * np.pi * G)) * (1.0 / 4.0) * dfdr**2 * geom
    peak = float(np.min(t00_unit))  # paling negatif
    wall_vol = 4.0 * np.pi * R**2 / sigma
    return abs(peak) * V_MAX**2 * wall_vol


# Aturan Warp Challenge / Warp Challenge rules
WARP_R_MIN, WARP_R_MAX = 20.0, 200.0
WARP_SIGMA_MIN, WARP_SIGMA_MAX = 0.01, 0.10
WARP_MIN_SIGMA_R = 1.0        # dinding harus terbentuk baik / wall must be well-formed
WARP_MIN_THETA = 2.0e6        # |theta| minimal, /detik (harus benar-benar melengkung)
_WARP_OPT = None              # cache hasil grid search / cached grid-search result


def warp_evaluate(R, sigma):
    """Nilai satu entri Warp Challenge. Kembalikan dict dengan
    feasible, energi, theta, dan skor (0-100, relatif terhadap optimum)."""
    R, sigma = float(R), float(sigma)
    if not (WARP_R_MIN <= R <= WARP_R_MAX):
        return {"feasible": False, "alasan": f"R={R} di luar [{WARP_R_MIN}, {WARP_R_MAX}]"}
    if not (WARP_SIGMA_MIN <= sigma <= WARP_SIGMA_MAX):
        return {"feasible": False, "alasan": f"sigma={sigma} di luar [{WARP_SIGMA_MIN}, {WARP_SIGMA_MAX}]"}
    if sigma * R < WARP_MIN_SIGMA_R:
        return {"feasible": False, "alasan": f"sigma*R={sigma*R:.2f} < {WARP_MIN_SIGMA_R} (dinding tidak terbentuk)"}
    theta = warp_theta_peak(R, sigma)
    if abs(theta) < WARP_MIN_THETA:
        return {"feasible": False, "alasan": f"|theta|={abs(theta):.2e} < {WARP_MIN_THETA:.0e} (lengkungan terlalu lemah)"}
    energy = warp_energy_total(R, sigma)
    e0, e_opt, _, _, _ = warp_optimum()
    skor = 100.0 * (e0 - energy) / (e0 - e_opt) if e0 > e_opt else 0.0
    return {"feasible": True, "R": R, "sigma": sigma, "theta": theta,
            "energy": energy, "skor": float(np.clip(skor, 0.0, 100.0))}


def warp_optimum():
    """Grid search optimum Warp Challenge (R 20-200 langkah 5,
    sigma 0,01-0,10 langkah 0,005). Kembalikan (E_opt, R, sigma, theta)."""
    global _WARP_OPT
    if _WARP_OPT is not None:
        return _WARP_OPT
    e0 = warp_energy_total(100.0, 0.05)  # baseline / baseline energy
    best = None
    for R in np.arange(20.0, 201.0, 5.0):
        for sigma in np.arange(0.01, 0.101, 0.005):
            if sigma * R < WARP_MIN_SIGMA_R:
                continue
            theta = warp_theta_peak(float(R), float(sigma))
            if abs(theta) < WARP_MIN_THETA:
                continue
            energy = warp_energy_total(float(R), float(sigma))
            if best is None or energy < best[0]:
                best = (energy, float(R), float(sigma), theta)
    _WARP_OPT = (e0, best[0], best[1], best[2], best[3])
    return _WARP_OPT  # (E_baseline, E_opt, R_opt, sigma_opt, theta_opt)


# --------------------------------------------------------------------------
# Inti Force Multiplier (rumus yang sama seperti force_multiplier.py)
# Force Multiplier core (same formulas as force_multiplier.py)
# --------------------------------------------------------------------------
FM_EFF0 = np.array([0.62, 0.71, 0.48, 0.58, 0.66, 0.78,
                    0.55, 0.45, 0.69, 0.60, 0.82, 0.52])
FM_BEBAN = np.array([100, 80, 90, 85, 70, 75, 80, 60, 65, 95, 70, 60], dtype=float)
FM_NAMA = ["Energi", "Air", "Transport", "Kesehatan", "Pendidikan", "Komunikasi",
           "Pangan", "Limbah", "Keamanan", "Ekonomi", "Data", "Pemerintahan"]
FM_OUT0 = float(np.sum(FM_BEBAN * FM_EFF0))   # 577.45 satuan/hari
FM_BUDGET = 1.5  # total adopsi 150% dibagi ke 12 sistem / total adoption 150% split over 12 systems


def fm_multiplier_alloc(alloc):
    """Multiplier untuk alokasi adopsi per sistem (list 12 angka 0..1).
    Efek langsung linear per sistem + sinergi jaringan dari adopsi rata-rata:
    S = 1 + 0.9 * (mean a)^2 (sama seperti model asli)."""
    a = np.asarray(alloc, dtype=float)
    eff = FM_EFF0 + (0.95 - FM_EFF0) * 0.65 * a
    langsung = float(np.sum(FM_BEBAN * eff)) / FM_OUT0
    sinergi = 1.0 + 0.9 * float(np.mean(a)) ** 2
    return langsung * sinergi, langsung, sinergi


def fm_greedy_optimum():
    """Alokasi optimal: isi sistem dengan keuntungan marjinal terbesar dulu.
    Keuntungan marjinal per unit adopsi = beban * (0.95 - eff) * 0.65.
    Optimal karena tujuan linear dan sinergi hanya bergantung pada total."""
    marginal = FM_BEBAN * (0.95 - FM_EFF0) * 0.65
    alloc = np.zeros(12)
    sisa = FM_BUDGET
    for i in np.argsort(-marginal):
        ambil = min(1.0, sisa)
        alloc[i] = ambil
        sisa -= ambil
        if sisa <= 1e-9:
            break
    mult, _, _ = fm_multiplier_alloc(alloc)
    return alloc, mult


def fm_evaluate(alloc):
    """Nilai satu entri Force Multiplier Challenge."""
    try:
        a = [float(x) for x in alloc]
    except (TypeError, ValueError):
        return {"feasible": False, "alasan": "alokasi harus list 12 angka"}
    if len(a) != 12:
        return {"feasible": False, "alasan": f"alokasi harus 12 angka, dapat {len(a)}"}
    if any(x < 0.0 or x > 1.0 for x in a):
        return {"feasible": False, "alasan": "setiap alokasi harus 0..1"}
    if sum(a) > FM_BUDGET + 1e-9:
        return {"feasible": False, "alasan": f"total adopsi {sum(a):.2f} > anggaran {FM_BUDGET}"}
    mult, langsung, sinergi = fm_multiplier_alloc(a)
    _, mult_opt = fm_greedy_optimum()
    skor = 100.0 * (mult - 1.0) / (mult_opt - 1.0) if mult_opt > 1.0 else 0.0
    return {"feasible": True, "alokasi": a, "multiplier": mult,
            "langsung": langsung, "sinergi": sinergi,
            "skor": float(np.clip(skor, 0.0, 100.0))}


# --------------------------------------------------------------------------
# Inti Tata Kelola (rumus yang sama seperti tata_kelola.py)
# Governance core (same formulas as tata_kelola.py)
# --------------------------------------------------------------------------
TK_SKOR0 = np.array([52.0, 57.0, 63.0, 59.0])
TK_FAKTOR = np.array([0.55, 0.65, 0.75, 0.60])
TK_NAMA = ["Tata Kelola", "Infrastruktur Fisik", "Sintesis Pengetahuan", "Evolusi Kognitif"]
TK_BUDGET = 2.0   # total adopsi 200% dibagi ke 4 pilar / total adoption 200% split over 4 pillars
TK_IDX0 = float(np.mean(TK_SKOR0))  # 57.75


def tk_index_alloc(alloc):
    """Indeks gabungan untuk alokasi adopsi per pilar (list 4 angka 0..1)."""
    a = np.asarray(alloc, dtype=float)
    skor = TK_SKOR0 + (100.0 - TK_SKOR0) * a * TK_FAKTOR
    return float(np.mean(skor)), [float(x) for x in skor]


def tk_greedy_optimum():
    """Alokasi optimal: isi pilar dengan keuntungan marjinal terbesar dulu:
    (100 - skor) * faktor. Tujuan linear -> greedy optimal."""
    marginal = (100.0 - TK_SKOR0) * TK_FAKTOR
    alloc = np.zeros(4)
    sisa = TK_BUDGET
    for i in np.argsort(-marginal):
        ambil = min(1.0, sisa)
        alloc[i] = ambil
        sisa -= ambil
        if sisa <= 1e-9:
            break
    idx, _ = tk_index_alloc(alloc)
    return alloc, idx


def tk_evaluate(alloc):
    """Nilai satu entri Tata Kelola Challenge."""
    try:
        a = [float(x) for x in alloc]
    except (TypeError, ValueError):
        return {"feasible": False, "alasan": "alokasi harus list 4 angka"}
    if len(a) != 4:
        return {"feasible": False, "alasan": f"alokasi harus 4 angka, dapat {len(a)}"}
    if any(x < 0.0 or x > 1.0 for x in a):
        return {"feasible": False, "alasan": "setiap alokasi harus 0..1"}
    if sum(a) > TK_BUDGET + 1e-9:
        return {"feasible": False, "alasan": f"total adopsi {sum(a):.2f} > anggaran {TK_BUDGET}"}
    idx, skor_pilar = tk_index_alloc(a)
    _, idx_opt = tk_greedy_optimum()
    skor = 100.0 * (idx - TK_IDX0) / (idx_opt - TK_IDX0) if idx_opt > TK_IDX0 else 0.0
    return {"feasible": True, "alokasi": a, "indeks": idx,
            "skor_pilar": skor_pilar, "skor": float(np.clip(skor, 0.0, 100.0))}

# --------------------------------------------------------------------------
# Menjalankan simulasi asli + memeriksa referensi
# Running the original simulations + checking references
# --------------------------------------------------------------------------
def run_sim(name):
    """Jalankan satu script simulasi asli, kembalikan stdout-nya.
    Run one original simulation script, return its stdout."""
    script = SIMS[name]
    proc = subprocess.run([sys.executable, str(script)],
                          cwd=str(SIM_DIRS[name]),
                          capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError(f"simulasi {name} gagal (exit {proc.returncode}):\n{proc.stderr[-2000:]}")
    return proc.stdout


def _cari(out, pola, grup=1):
    """Cari angka pertama yang cocok dengan regex, atau None."""
    m = re.search(pola, out)
    return float(m.group(grup)) if m else None


def reference_checks():
    """Jalankan 5 simulasi, periksa 8 angka kunci. Kembalikan
    (daftar_cek, skor_total_0_100). Tiap simulasi bernilai 20 poin."""
    print("=== HAICK BENCHMARK — Pemeriksaan Referensi / Reference Checks ===")
    print("Menjalankan 5 simulasi asli... / Running the 5 original simulations...")
    print()

    # (sim, label ID / EN, pola regex, nilai referensi, toleransi, jenis, poin)
    # jenis: "rel" = toleransi relatif, "abs" = toleransi absolut
    hasil = {}
    try:
        out = run_sim("warp")
        hasil["warp_theta"] = _cari(out, r"Puncak kontraksi depan\s*:\s*([-\d.e+]+)")
        hasil["warp_energy"] = _cari(out, r"Perkiraan energi total dinding:\s*([-\d.e+]+)")
    except Exception as e:  # noqa: BLE001 - laporkan sebagai gagal, jangan crash
        print(f"  [ERROR] warp: {e}")
    try:
        out = run_sim("force-multiplier")
        hasil["fm_mult_100"] = _cari(out, r"Adopsi\s+100%\s*:\s*multiplier\s*([\d.]+)x")
    except Exception as e:  # noqa: BLE001
        print(f"  [ERROR] force-multiplier: {e}")
    try:
        out = run_sim("perakitan-mundur")
        hasil["pm_energy"] = _cari(out, r"Energi total\s*:\s*([\d.]+) MJ")
        hasil["pm_recovery"] = _cari(out, r"Massa dipulihkan\s*:\s*[\d.]+ kg \((\d+)%")
    except Exception as e:  # noqa: BLE001
        print(f"  [ERROR] perakitan-mundur: {e}")
    try:
        out = run_sim("peradaban-20-tahun")
        m = re.search(r"Baseline\s*:\s*2026\s*=\s*([\d.]+)\s*\|\s*2046\s*=\s*([\d.]+)", out)
        hasil["pb_baseline_2046"] = float(m.group(2)) if m else None
    except Exception as e:  # noqa: BLE001
        print(f"  [ERROR] peradaban-20-tahun: {e}")
    try:
        out = run_sim("tata-kelola")
        m = re.search(r"Indeks gabungan\s*:\s*([\d.]+)\s*->\s*([\d.]+)", out)
        if m:
            hasil["tk_before"] = float(m.group(1))
            hasil["tk_after"] = float(m.group(2))
    except Exception as e:  # noqa: BLE001
        print(f"  [ERROR] tata-kelola: {e}")

    cek = [
        ("warp", "Kontraksi depan / Front contraction (/detik)",
         "warp_theta", REFERENCE["warp_theta"], 0.01, "rel", 10),
        ("warp", "Energi total / Total energy (Joule)",
         "warp_energy", REFERENCE["warp_energy"], 0.02, "rel", 10),
        ("force-multiplier", "Multiplier adopsi 100% / Multiplier at 100% adoption",
         "fm_mult_100", REFERENCE["fm_mult_100"], 0.02, "abs", 20),
        ("perakitan-mundur", "Energi total / Total energy (MJ)",
         "pm_energy", REFERENCE["pm_energy"], 1.0, "abs", 10),
        ("perakitan-mundur", "Recovery massa / Mass recovery (%)",
         "pm_recovery", REFERENCE["pm_recovery"], 0.5, "abs", 10),
        ("peradaban-20-tahun", "Indeks Baseline 2046 / Baseline index 2046",
         "pb_baseline_2046", REFERENCE["pb_baseline_2046"], 0.5, "abs", 20),
        ("tata-kelola", "Indeks sebelum / Index before",
         "tk_before", REFERENCE["tk_before"], 0.2, "abs", 10),
        ("tata-kelola", "Indeks sesudah / Index after",
         "tk_after", REFERENCE["tk_after"], 0.2, "abs", 10),
    ]

    daftar, skor_total = [], 0
    for sim, label, kunci, ref, tol, jenis, poin in cek:
        aktual = hasil.get(kunci)
        if aktual is None:
            lolos = False
            ket = "tidak ditemukan di output / not found in output"
        elif jenis == "rel":
            lolos = abs(aktual - ref) <= tol * abs(ref)
            ket = f"aktual {aktual:.3e} vs ref {ref:.3e} (tol ±{tol*100:.0f}%)"
        else:
            lolos = abs(aktual - ref) <= tol
            ket = f"aktual {aktual} vs ref {ref} (tol ±{tol})"
        if lolos:
            skor_total += poin
        status = "PASS" if lolos else "FAIL"
        print(f"  [{status}] {sim:18s} {label}: {ket}")
        daftar.append({"simulasi": sim, "cek": label, "aktual": aktual,
                       "referensi": ref, "lolos": lolos, "poin": poin if lolos else 0})
    print()
    print(f"Skor total referensi / Total reference score: {skor_total}/100")
    return daftar, skor_total


# --------------------------------------------------------------------------
# Contoh tantangan (dihitung, bukan ditebak) / Worked challenge examples
# --------------------------------------------------------------------------
def challenge_examples():
    """Hitung contoh tiap tantangan: optimum (skor 100) dan contoh dasar
    (naif) supaya rentang skor terlihat. Kembalikan dict hasil."""
    print("=== Contoh Tantangan / Challenge Examples (dihitung / computed) ===")

    e0, e_opt, r_opt, s_opt, th_opt = warp_optimum()
    contoh_warp_opt = warp_evaluate(r_opt, s_opt)
    contoh_warp_dasar = warp_evaluate(100.0, 0.05)  # baseline = skor 0
    print(f"  Warp optimum (grid): R={r_opt:.0f} m, sigma={s_opt:.3f} -> "
          f"E={e_opt:.3e} J (hemat {100*(e0-e_opt)/e0:.1f}% vs baseline), "
          f"skor {contoh_warp_opt['skor']:.1f}")
    print(f"  Warp baseline (R=100, sigma=0,05): E={e0:.3e} J, "
          f"skor {contoh_warp_dasar['skor']:.1f}")

    alloc_fm_opt, mult_opt = fm_greedy_optimum()
    contoh_fm_opt = fm_evaluate(list(alloc_fm_opt))
    contoh_fm_dasar = fm_evaluate([0.125] * 12)  # adopsi merata 12,5% per sistem
    print(f"  Force Multiplier optimum (greedy): multiplier {mult_opt:.4f}x, "
          f"skor {contoh_fm_opt['skor']:.1f} "
          f"(alokasi: Transport=1,0, Ekonomi=0,5, sisanya 0)")
    print(f"  Force Multiplier merata (0,125 tiap sistem): "
          f"multiplier {contoh_fm_dasar['multiplier']:.4f}x, "
          f"skor {contoh_fm_dasar['skor']:.1f}")

    alloc_tk_opt, idx_opt = tk_greedy_optimum()
    contoh_tk_opt = tk_evaluate(list(alloc_tk_opt))
    contoh_tk_dasar = tk_evaluate([0.5] * 4)  # adopsi merata 0,5 per pilar
    print(f"  Tata Kelola optimum (greedy): indeks {idx_opt:.2f}, "
          f"skor {contoh_tk_opt['skor']:.1f} "
          f"(alokasi: Infrastruktur=1,0, Pengetahuan=1,0, sisanya 0)")
    print(f"  Tata Kelola merata (0,5 tiap pilar): indeks "
          f"{contoh_tk_dasar['indeks']:.2f}, skor {contoh_tk_dasar['skor']:.1f}")
    print()
    return {
        "warp": {"optimum": contoh_warp_opt, "dasar": contoh_warp_dasar,
                 "E_baseline": e0, "E_optimum": e_opt},
        "force-multiplier": {"optimum": contoh_fm_opt, "dasar": contoh_fm_dasar,
                             "multiplier_optimum": mult_opt},
        "tata-kelola": {"optimum": contoh_tk_opt, "dasar": contoh_tk_dasar,
                        "indeks_optimum": idx_opt},
    }


# --------------------------------------------------------------------------
# Menilai pengiriman / Scoring a submission
# --------------------------------------------------------------------------
def nilai_submission(data):
    """Nilai satu pengiriman JSON. Format (lihat CHALLENGE.md):
    {"nama": str, "tantangan": "warp"|"force-multiplier"|"tata-kelola",
     "parameter": {...}, "skor_klaim": float}
    Kembalikan dict hasil penilaian."""
    nama = data.get("nama", "(tanpa nama)")
    tantangan = data.get("tantangan")
    param = data.get("parameter", {})
    klaim = data.get("skor_klaim")
    if tantangan == "warp":
        hasil = warp_evaluate(param.get("R"), param.get("sigma"))
    elif tantangan == "force-multiplier":
        hasil = fm_evaluate(param.get("alokasi"))
    elif tantangan == "tata-kelola":
        hasil = tk_evaluate(param.get("alokasi"))
    else:
        return {"nama": nama, "tantangan": tantangan, "terverifikasi": False,
                "alasan": f"tantangan tidak dikenal: {tantangan!r} "
                          f"(pilih: warp, force-multiplier, tata-kelola)"}
    if not hasil.get("feasible", False):
        return {"nama": nama, "tantangan": tantangan, "terverifikasi": False,
                "alasan": hasil.get("alasan", "tidak feasible"), "hasil": hasil}
    skor = hasil["skor"]
    if klaim is None:
        return {"nama": nama, "tantangan": tantangan, "terverifikasi": False,
                "alasan": "skor_klaim tidak ada", "skor_dihitung": skor, "hasil": hasil}
    cocok = abs(float(klaim) - skor) <= 0.5
    return {"nama": nama, "tantangan": tantangan, "terverifikasi": cocok,
            "skor_klaim": float(klaim), "skor_dihitung": skor,
            "selisih": abs(float(klaim) - skor), "hasil": hasil}


# --------------------------------------------------------------------------
# CLI / main
# --------------------------------------------------------------------------
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--help" in argv or "-h" in argv:
        print("Penggunaan / Usage:")
        print("  python3 benchmark.py                              # cek + contoh")
        print("  python3 benchmark.py --submission hasil.json     # nilai pengiriman")
        print("  python3 benchmark.py --save                      # simpan benchmark-results.json")
        return 0

    mode_submission = None
    if "--submission" in argv:
        i = argv.index("--submission")
        try:
            mode_submission = argv[i + 1]
        except IndexError:
            print("ERROR: --submission butuh nama file / --submission needs a file")
            return 2

    print("=== HAICK BENCHMARK ===")
    print("Benchmark sukarela & transparan / Voluntary, transparent benchmark")
    print("Semua angka dihitung ulang dari simulasi asli — bukan ditebak.")
    print("All numbers are recomputed from the original simulations.")
    print()

    # 1. Cek referensi (quality gate utama / main quality gate)
    daftar, skor_total = reference_checks()
    semua_lolos = all(c["lolos"] for c in daftar)

    # 2. Contoh tantangan (harus terhitung semua / all must compute)
    contoh = challenge_examples()
    contoh_ok = all(
        contoh[k]["optimum"].get("feasible", False) and
        contoh[k]["dasar"].get("feasible", False)
        for k in ("warp", "force-multiplier", "tata-kelola")
    )
    print(f"Contoh tantangan terhitung semua / All challenge examples computed: "
          f"{'YA / YES' if contoh_ok else 'TIDAK / NO'}")
    print()

    hasil_akhir = {"reference_checks": daftar, "skor_total": skor_total,
                   "semua_cek_lolos": semua_lolos, "contoh_tantangan": contoh,
                   "contoh_ok": contoh_ok}

    # 3. Mode submission (opsional / optional)
    if mode_submission:
        print(f"=== Menilai Pengiriman / Scoring Submission: {mode_submission} ===")
        try:
            with open(mode_submission, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            print(f"ERROR: tidak bisa membaca file: {e}")
            return 2
        penilaian = nilai_submission(data)
        hasil_akhir["submission"] = penilaian
        print(f"  Nama / Name: {penilaian.get('nama')}")
        print(f"  Tantangan / Challenge: {penilaian.get('tantangan')}")
        if "skor_dihitung" in penilaian:
            print(f"  Skor klaim / Claimed score: {penilaian.get('skor_klaim')}")
            print(f"  Skor dihitung / Computed score: {penilaian['skor_dihitung']:.1f}")
        if penilaian.get("terverifikasi"):
            print("  Hasil / Result: TERVERIFIKASI / VERIFIED ✓")
        else:
            print(f"  Hasil / Result: TIDAK TERVERIFIKASI / NOT VERIFIED — "
                  f"{penilaian.get('alasan', '')}")
        print()
        if "--save" in argv:
            out_path = BENCH / "benchmark-results.json"
            out_path.write_text(json.dumps(hasil_akhir, indent=2, default=str),
                                encoding="utf-8")
            print(f"Hasil disimpan / Results saved: {out_path}")
        return 0 if penilaian.get("terverifikasi") else 1

    # 4. Ringkasan akhir / final summary
    siap = semua_lolos and contoh_ok
    print("=== RINGKASAN / SUMMARY ===")
    print(f"  Cek referensi: {sum(c['lolos'] for c in daftar)}/{len(daftar)} PASS, "
          f"skor {skor_total}/100")
    print(f"  3 tantangan terhitung: {'YA / YES' if contoh_ok else 'TIDAK / NO'}")
    print(f"  Quality gate: {'LOLOS / PASS — siap untuk push GitHub' if siap else 'GAGAL / FAIL — perbaiki dulu sebelum push GitHub'}")
    if "--save" in argv:
        out_path = BENCH / "benchmark-results.json"
        out_path.write_text(json.dumps(hasil_akhir, indent=2, default=str),
                            encoding="utf-8")
        print(f"  Hasil disimpan / Results saved: {out_path}")
    return 0 if siap else 1


if __name__ == "__main__":
    raise SystemExit(main())
