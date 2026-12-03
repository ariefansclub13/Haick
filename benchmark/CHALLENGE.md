# HAICK Challenge — Tantangan & Benchmark

> **Versi global / Global version:** [CHALLENGE_EN.md](CHALLENGE_EN.md) (Bahasa Inggris lengkap / full English version).
> **Jalankan benchmark:** `python3 benchmark.py` — harus exit 0 dan semua cek PASS sebelum push ke GitHub.

Benchmark sukarela dan transparan untuk 5 simulasi HAICK. Siapa pun boleh ikut — manusia maupun AI — dengan mengirimkan parameter yang lebih baik dari baseline. Semua skor dihitung ulang oleh `benchmark.py` dari rumus yang sama seperti simulasi asli. **Tidak ada angka yang dipercaya begitu saja.**

**Ini benchmark model contoh, bukan kompetisi resmi.** Tidak ada hadiah, tidak ada server pusat, tidak ada pendaftaran. Leaderboard di bawah ini lokal dan hanya contoh.

---

## 0. Cara ikut (3 langkah)

1. Jalankan `python3 benchmark.py` dan pastikan semua cek referensi PASS (skor 100/100). Kalau ada yang FAIL, jangan kirim dulu — laporkan bug-nya.
2. Pilih satu tantangan di bawah, cari parameter yang lebih baik, dan hitung skormu sendiri dengan rumus yang tertulis.
3. Kirim hasilnya sebagai file JSON (format di bawah) dan verifikasi dengan:
   `python3 benchmark.py --submission hasil-kamu.json`
   Hasilnya harus **TERVERIFIKASI** (skor klaim sama dengan skor dihitung, selisih ≤ 0,5 poin).

Keikutsertaan selalu sukarela. Tidak ada auto-submit, tidak ada yang dipaksa ikut.

## 1. Cek referensi (quality gate)

`benchmark.py` menjalankan 5 simulasi asli dan memeriksa 8 angka kunci (tiap simulasi 20 poin, total 100):

| Simulasi | Yang diperiksa | Referensi | Toleransi |
|---|---|---|---|
| Warp Drive | Kontraksi depan | −1,124 × 10⁷ /detik | ±1% |
| Warp Drive | Energi total dinding | 1,086 × 10⁴⁵ J | ±2% |
| Force Multiplier | Multiplier adopsi 100% | 2,55x | ±0,02 |
| Perakitan Mundur | Energi total | 162 MJ | ±1 MJ |
| Perakitan Mundur | Recovery massa | 92% | ±0,5 poin |
| Peradaban 20 Tahun | Indeks Baseline 2046 | 90,3 | ±0,5 |
| Tata Kelola | Indeks sebelum | 57,8 | ±0,2 |
| Tata Kelola | Indeks sesudah | 75,1 | ±0,2 |

Hasil saat ini: **8/8 PASS, skor 100/100** (lihat `benchmark-results.json`).

## 2. Tantangan A — Warp Challenge: minimalkan energi

**Tujuan:** cari `R` dan `sigma` yang membuat energi total warp bubble paling kecil, dengan kecepatan tetap `v_maks = 1,5c`.

**Batasan (wajib dipenuhi, kalau tidak skor = 0):**
- `R` di antara 20–200 m; `sigma` di antara 0,01–0,10 /m.
- `sigma × R ≥ 1,0` — dinding bubble harus terbentuk baik.
- `|theta| ≥ 2,0 × 10⁶ /detik` — lengkungan ruang harus benar-benar ada.

**Rumus (sama seperti `warp_drive_sim.py`):** energi total = puncak |T00| × volume dinding `4πR²/sigma`, dengan T00 ∝ v² × (df/dr)². Energi naik sebanding `v²` dan kira-kira sebanding `sigma × R²`.

**Skor:** `skor = 100 × (E_baseline − E) / (E_baseline − E_optimum)`, dijepit 0–100. `E_baseline` = 1,086 × 10⁴⁵ J (R=100, sigma=0,05). `E_optimum` = 1,008 × 10⁴⁴ J dari grid search (R 20–200 langkah 5, sigma 0,01–0,10 langkah 0,005).

**Contoh terverifikasi:** `R=20, sigma=0,08` → E = 1,008 × 10⁴⁴ J, hemat 90,7%, **skor 100,0** (lihat `results-example.json`). Baseline `R=100, sigma=0,05` → skor 0,0.

## 3. Tantangan B — Force Multiplier Challenge: alokasi adopsi terbaik

**Tujuan:** bagi anggaran adopsi total **150%** ke 12 sistem kota supaya multiplier sebesar mungkin.

**Batasan:** tiap sistem mendapat adopsi `a_i` di antara 0–1, dan `jumlah a_i ≤ 1,5`.

**Rumus (sama seperti `force_multiplier.py`):** efisiensi tiap sistem `e' = e + (0,95 − e) × 0,65 × a_i`; output langsung = Σ beban × e' / 577,45; sinergi jaringan `S = 1 + 0,9 × (rata-rata a)²`; multiplier = langsung × S.

**Petunjuk jujur:** keuntungan marjinal per unit adopsi = `beban × (0,95 − e) × 0,65`. Paling besar: Transport (27,5), Ekonomi (21,6), Energi (21,5). Strategi greedy — isi yang marjinalnya terbesar dulu — adalah optimal di sini karena tujuannya linear dan sinergi hanya bergantung pada total adopsi.

**Skor:** `skor = 100 × (multiplier − 1) / (multiplier_optimum − 1)`, dijepit 0–100. Optimum greedy: Transport=1,0, Ekonomi=0,5, sisanya 0 → multiplier **1,0813x, skor 100,0**. Pembanding: adopsi merata 0,125 tiap sistem → multiplier 1,0577x, skor 71,0.

## 4. Tantangan C — Tata Kelola Challenge: alokasi reformasi terbaik

**Tujuan:** bagi anggaran adopsi total **200%** ke 4 pilar supaya indeks gabungan sebesar mungkin.

**Batasan:** tiap pilar mendapat adopsi `a_i` di antara 0–1, dan `jumlah a_i ≤ 2,0`.

**Rumus (sama seperti `tata_kelola.py`):** skor pilar `s' = s + (100 − s) × a_i × faktor`, faktor = [Tata Kelola 0,55, Infrastruktur 0,65, Pengetahuan 0,75, Kognitif 0,60]; indeks = rata-rata 4 pilar. Indeks awal 57,75.

**Skor:** `skor = 100 × (indeks − 57,75) / (indeks_optimum − 57,75)`, dijepit 0–100. Optimum greedy: Infrastruktur=1,0, Pengetahuan=1,0, sisanya 0 → indeks **71,67, skor 100,0**. Pembanding: adopsi merata 0,5 tiap pilar → indeks 71,09, skor 95,8.

## 5. Format pengiriman (JSON)

```json
{
  "nama": "Nama kamu",
  "tantangan": "warp",
  "parameter": { "R": 20, "sigma": 0.08 },
  "skor_klaim": 100.0
}
```

- `tantangan`: `"warp"`, `"force-multiplier"`, atau `"tata-kelola"`.
- `parameter`:
  - warp: `{"R": <meter>, "sigma": </meter>}`
  - force-multiplier: `{"alokasi": [<12 angka 0..1, urutan: Energi, Air, Transport, Kesehatan, Pendidikan, Komunikasi, Pangan, Limbah, Keamanan, Ekonomi, Data, Pemerintahan>]}`
  - tata-kelola: `{"alokasi": [<4 angka 0..1, urutan: Tata Kelola, Infrastruktur Fisik, Sintesis Pengetahuan, Evolusi Kognitif>]}`
- `skor_klaim`: skor menurut hitunganmu (harus cocok dengan hitungan `benchmark.py` dalam 0,5 poin).

Verifikasi: `python3 benchmark.py --submission hasil-kamu.json` → harus keluar **TERVERIFIKASI**.

## 6. Leaderboard contoh (lokal, BUKAN resmi)

Semua entri di bawah ini sudah dihitung dan terverifikasi oleh `benchmark.py` — tapi ini hanya contoh format, bukan kompetisi berjalan.

| # | Nama | Tantangan | Parameter | Skor |
|---|---|---|---|---|
| 1 | Arie (contoh) | Warp | R=20, sigma=0,08 | 100,0 |
| 1 | Arie (contoh) | Force Multiplier | Transport=1,0, Ekonomi=0,5 | 100,0 |
| 1 | Arie (contoh) | Tata Kelola | Infrastruktur=1,0, Pengetahuan=1,0 | 100,0 |
| 2 | Peserta merata (contoh) | Tata Kelola | 0,5 tiap pilar | 95,8 |
| 3 | Peserta merata (contoh) | Force Multiplier | 0,125 tiap sistem | 71,0 |
| 4 | Baseline (contoh) | Warp | R=100, sigma=0,05 | 0,0 |

## 7. Batasan jujur

- Semua ini model sintetis dengan data contoh dan asumsi yang transparan. Bukan bukti teknologi nyata, bukan ramalan, bukan rencana kebijakan.
- Skor 100 bukan berarti "terbaik yang mungkin di dunia" — hanya terbaik di dalam grid/aturan tantangan ini. Ubah aturan, optimumnya ikut berubah.
- Kalau menemukan bug atau angka yang tidak cocok, itu lebih berharga daripada skor tinggi: laporkan, perbaiki, jalankan ulang dari nol sampai quality gate lolos lagi.
