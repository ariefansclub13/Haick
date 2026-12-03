"""
Simulasi Warp Drive Alcubierre (1994) — versi nyata yang bisa dijalankan.
Chat HAICK, untuk Arie.

Metrik Alcubierre:
    ds^2 = -c^2 dt^2 + (dx - v_s(t) f(r_s) dt)^2 + dy^2 + dz^2
    r_s  = sqrt((x - x_s(t))^2 + y^2 + z^2)
    f(r_s) = [tanh(sigma*(r_s+R)) - tanh(sigma*(r_s-R))] / [2*tanh(sigma*R)]

f = 1 di dalam bubble (ruang datar, kapal diam relatif terhadap bubble),
f = 0 di luar bubble, transisi di dinding bubble (ketebalan ~ 1/sigma).

Ekspansi volume (di sepanjang sumbu-x, y=z=0):
    theta = v_s * df/dr_s * (x - x_s)/r_s
    -> depan bubble (x > x_s): theta < 0  = kontraksi ruang
    -> belakang bubble (x < x_s): theta > 0 = ekspansi ruang

Densitas energi yang dibutuhkan (Alcubierre 1994):
    T00 = -(c^2 / 8*pi*G) * (v_s^2 / 4) * (df/dr_s)^2 * (y^2+z^2)/r_s^2
    Tanda minus = butuh densitas energi NEGATIF (massa-energi eksotik).
    Di sumbu-x persis (y=z=0) T00 = 0, jadi dihitung di y != 0.

BATASAN JUJUR: ini HANYA model matematis. Belum ada bukti
materi berenergi negatif sebesar ini ada, belum ada prototipe,
dan simulasi ini TIDAK membuktikan FTL bisa dibuat.
Yang dibuktikan: bagaimana bentuk bubble, kontraksi/ekspansi,
dan seberapa besar (gila) kebutuhan energinya.

Konstanta: c = 299792458 m/s, G = 6.67430e-11 m^3 kg^-1 s^-2
Hanya butuh numpy + matplotlib.
Jalankan:  python3 warp_drive_sim.py
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- konstanta
C = 299792458.0            # m/s, kecepatan cahaya
G = 6.67430e-11            # m^3 kg^-1 s^-2, konstanta gravitasi
HERE = os.path.dirname(os.path.abspath(__file__))

# Parameter bubble (dipilih agar plot mudah dibaca, bukan klaim engineering)
R_BUBBLE = 100.0           # m, radius bubble
SIGMA = 0.05               # 1/m, ketebalan dinding ~ 1/sigma = 20 m
V_MAX = 1.5 * C            # m/s, kecepatan puncak bubble = 1.5c

# ---------------------------------------------------------------- fungsi inti
def shape_function(r_s, R=R_BUBBLE, sigma=SIGMA):
    """f(r_s): 1 di dalam, 0 di luar, transisi halus di dinding."""
    r_s = np.asarray(r_s, dtype=float)
    denom = 2.0 * np.tanh(sigma * R)
    return (np.tanh(sigma * (r_s + R)) - np.tanh(sigma * (r_s - R))) / denom

def dshape_dr(r_s, R=R_BUBBLE, sigma=SIGMA):
    """df/dr_s analitik: turunan dari tanh adalah sech^2 = 1 - tanh^2."""
    r_s = np.asarray(r_s, dtype=float)
    denom = 2.0 * np.tanh(sigma * R)
    t1 = np.tanh(sigma * (r_s + R))
    t2 = np.tanh(sigma * (r_s - R))
    return sigma * ((1.0 - t1**2) - (1.0 - t2**2)) / denom

def smoothstep(u):
    """0 -> 1 halus, u dijepit ke [0, 1]. u=0 di 0, u=1 di 1."""
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)

def bubble_velocity(t, t_ramp=10.0, t_cruise_end=40.0, t_end=50.0, v_max=V_MAX):
    """
    Profil kecepatan halus:
      0-10 dtk  : naik 0 -> 1.5c (smoothstep)
      10-40 dtk : konstan 1.5c
      40-50 dtk : turun 1.5c -> 0 (smoothstep)
    """
    t = np.asarray(t, dtype=float)
    v = np.zeros_like(t)
    up = (t >= 0) & (t < t_ramp)
    v[up] = v_max * smoothstep(t[up] / t_ramp)
    cruise = (t >= t_ramp) & (t <= t_cruise_end)
    v[cruise] = v_max
    down = (t > t_cruise_end) & (t <= t_end)
    v[down] = v_max * (1.0 - smoothstep((t[down] - t_cruise_end) / (t_end - t_cruise_end)))
    return v

def energy_density_T00(v_s, r_s, y, z=0.0, R=R_BUBBLE, sigma=SIGMA):
    """T00 Alcubierre (J/m^3). Negatif = butuh energi eksotik."""
    r_s = np.asarray(r_s, dtype=float)
    dfdr = dshape_dr(r_s, R=R, sigma=sigma)
    geom = (y**2 + z**2) / np.maximum(r_s, 1e-9) ** 2
    return -(C**2 / (8.0 * np.pi * G)) * (np.asarray(v_s, dtype=float) ** 2 / 4.0) * dfdr**2 * geom

# ---------------------------------------------------------------- plot (a): fungsi bentuk
def plot_shape():
    r = np.linspace(0, 250, 1000)
    fig, ax = plt.subplots(figsize=(9, 5))
    for R in (50.0, 100.0, 150.0):
        ax.plot(r, shape_function(r, R=R, sigma=SIGMA),
                label=f"R = {R:.0f} m, sigma = {SIGMA} /m")
    for sig in (0.02, 0.10):
        ax.plot(r, shape_function(r, R=R_BUBBLE, sigma=sig), ls="--",
                label=f"R = {R_BUBBLE:.0f} m, sigma = {sig} /m")
    ax.axvline(R_BUBBLE, color="grey", lw=0.8, ls=":")
    ax.text(R_BUBBLE + 4, 0.55, f"dinding bubble\n(R = {R_BUBBLE:.0f} m)", fontsize=9)
    ax.set_xlabel("r_s  — jarak dari pusat bubble (m)")
    ax.set_ylabel("f(r_s)  — fungsi bentuk (tanpa satuan)")
    ax.set_title("Fungsi Bentuk Warp Bubble Alcubierre\nf = 1 di dalam bubble, f = 0 di luar bubble")
    ax.set_xlim(0, 250)
    ax.set_ylim(-0.05, 1.10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=9, loc="upper right")
    fig.tight_layout()
    path = os.path.join(HERE, "01-fungsi-bentuk-bubble.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path

# ------------------------------------------------- plot (b): ekspansi vs kontraksi
def plot_expansion():
    # Sumbu-x relatif terhadap pusat bubble, v = 1.5c
    x_rel = np.linspace(-250, 250, 2000)   # x - x_s, meter
    r_s = np.abs(x_rel)
    r_s = np.where(r_s < 1e-9, 1e-9, r_s)
    dfdr = dshape_dr(r_s)
    theta = V_MAX * dfdr * (x_rel / r_s)    # 1/detik
    # Titik puncak depan (kontraksi) & belakang (ekspansi)
    i_front = np.argmin(theta)   # paling negatif = kontraksi maks (depan)
    i_back = np.argmax(theta)    # paling positif = ekspansi maks (belakang)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(x_rel, theta, label="theta (laju ekspansi volume, 1/detik)")
    ax.axhline(0, color="black", lw=0.8)
    ax.axvline(0, color="grey", lw=0.8, ls=":")
    ax.fill_between(x_rel, theta, 0, where=(x_rel > 0), alpha=0.25, label="depan bubble: kontraksi (theta < 0)")
    ax.fill_between(x_rel, theta, 0, where=(x_rel < 0), alpha=0.25, label="belakang bubble: ekspansi (theta > 0)")
    ax.plot(x_rel[i_front], theta[i_front], "ro")
    ax.plot(x_rel[i_back], theta[i_back], "go")
    ax.annotate(f"kontraksi maks\n{theta[i_front]:.2e} /detik\nx = {x_rel[i_front]:.0f} m",
                xy=(x_rel[i_front], theta[i_front]), xytext=(60, -0.9 * abs(theta[i_front])),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate(f"ekspansi maks\n+{theta[i_back]:.2e} /detik\nx = {x_rel[i_back]:.0f} m",
                xy=(x_rel[i_back], theta[i_back]), xytext=(-230, 0.7 * theta[i_back]),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("x - x_s  — posisi relatif terhadap pusat bubble (m)  |  kanan = depan, kiri = belakang")
    ax.set_ylabel("theta (1/detik)")
    ax.set_title("Kontraksi di Depan, Ekspansi di Belakang Bubble\nkecepatan bubble v_s = 1.5c, R = 100 m, sigma = 0.05 /m")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=9, loc="upper right")
    fig.tight_layout()
    path = os.path.join(HERE, "02-ekspansi-kontraksi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path, theta[i_front], theta[i_back], x_rel[i_front], x_rel[i_back]

# --------------------------- plot (c): kecepatan & kebutuhan energi vs waktu
def plot_velocity_energy():
    t = np.linspace(0, 50, 1000)
    v = bubble_velocity(t)
    # Energi: nilai puncak |T00| di dinding, diukur di y = R/2, z = 0.
    # Cari r_s di dinding yang memberi |T00| terbesar pada v = 1.5c.
    r_grid = np.linspace(1, 250, 2000)
    t00_peak_unit = np.min(energy_density_T00(1.0, r_grid, y=R_BUBBLE / 2.0))
    # T00 sebanding v^2, jadi T00(t) = T00(v=1) * v(t)^2
    t00_peak = t00_peak_unit * v**2
    # Total energi kasar: |T00| x volume dinding (~ 4*pi*R^2 * tebal 1/sigma)
    wall_vol = 4.0 * np.pi * R_BUBBLE**2 / SIGMA
    e_total_peak = abs(t00_peak) * wall_vol          # Joule
    e_total_mass = e_total_peak / C**2               # kg setara (E = m c^2)

    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax1.plot(t, v / C, color="tab:blue", lw=2, label="v_s / c (kecepatan bubble)")
    ax1.set_xlabel("waktu (detik)")
    ax1.set_ylabel("v_s / c  (kelipatan kecepatan cahaya)", color="tab:blue")
    ax1.tick_params(axis="y", labelcolor="tab:blue")
    ax1.set_ylim(-0.1, 1.8)
    ax1.grid(alpha=0.3)
    ax2 = ax1.twinx()
    ax2.plot(t, np.abs(t00_peak), color="tab:red", lw=2,
             label="|T00| puncak (J/m^3)")
    ax2.set_ylabel("|T00| puncak — densitas energi (J/m^3, skala log)", color="tab:red")
    ax2.tick_params(axis="y", labelcolor="tab:red")
    ax2.set_yscale("log")
    ax1.set_title("Profil Kecepatan Bubble & Kebutuhan Energi vs Waktu\n"
                  "v maks = 1.5c (10-40 dtk) — energi negatif, makin cepat makin besar (|T00| ~ v^2)")
    fig.tight_layout()
    path = os.path.join(HERE, "03-kecepatan-dan-energi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path, float(np.max(np.abs(t00_peak))), float(np.max(e_total_peak)), float(np.max(e_total_mass))

# ---------------------------------------------------------------- main
def main():
    print("=== Simulasi Warp Drive Alcubierre (1994) ===")
    print(f"c = {C:.0f} m/s,  G = {G:.5e} m^3/kg/s^2")
    print(f"R = {R_BUBBLE:.0f} m, sigma = {SIGMA} /m (tebal dinding ~ {1/SIGMA:.0f} m), v_maks = 1.5c = {V_MAX:.3e} m/s")
    print()

    # Sanity check fungsi bentuk
    r_test = np.array([0.0, R_BUBBLE, 250.0])
    print("Cek f(r_s): f(0) =", round(float(shape_function(0.0)), 4),
          "| f(R) =", round(float(shape_function(R_BUBBLE)), 4),
          "| f(250 m) =", round(float(shape_function(250.0)), 6),
          "(harusnya ~1, ~0.5, ~0)")
    print("Cek v_s(t): v(0) =", float(bubble_velocity(0.0)) / C, "c | v(25 dtk) =",
          float(bubble_velocity(25.0)) / C, "c | v(50 dtk) =", float(bubble_velocity(50.0)) / C, "c")
    print()

    p1 = plot_shape()
    p2, th_front, th_back, x_front, x_back = plot_expansion()
    p3, t00_max, e_tot, m_eq = plot_velocity_energy()

    print("--- ANGKA KUNCI ---")
    print(f"Puncak kontraksi depan : {th_front:.3e} /detik  (di x = {x_front:.0f} m)")
    print(f"Puncak ekspansi belakang: +{th_back:.3e} /detik  (di x = {x_back:.0f} m)")
    print(f"Puncak |T00| (densitas energi): {t00_max:.3e} J/m^3  (NEGATIF, di dinding, y = R/2)")
    print(f"Perkiraan energi total dinding: {e_tot:.3e} Joule")
    print(f"Setara massa (E=mc^2)         : {m_eq:.3e} kg")
    print(f"  = {m_eq/1.989e30:.3e} massa Matahari")
    print(f"  = {m_eq/5.972e24:.3e} massa Bumi")
    print()
    print("Artinya: butuh energi negatif sebesar itu — dan tidak ada")
    print("material / sumber energi negatif sebesar itu yang diketahui ada.")
    print("Ini model matematis, bukan bukti warp drive bisa dibuat.")
    print()
    print("Plot tersimpan:")
    for p in (p1, p2, p3):
        print(" -", p)

if __name__ == "__main__":
    main()
