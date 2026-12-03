# HAICK — Demo Interaktif

Demo tiga simulasi HAICK yang bisa dibuka langsung di browser, tanpa install apa pun.
Buka `index.html` dengan double-click — tidak perlu server, tidak perlu internet,
tidak ada data yang dikirim ke mana pun.

## Cara membuka

1. Buka file `index.html` di browser (Chrome, Firefox, Edge, Safari).
2. Geser slider di tiap panel — angka dan grafik dihitung ulang langsung di browser.

## Yang bisa dicoba

### 1. Warp Drive Alcubierre
Slider: radius bubble R (10–200 m), sigma (0,01–0,10 /m), kecepatan maks (0,5c–2,0c).
Yang tampil: kontraksi maks di depan bubble, ekspansi maks di belakang,
puncak |T00|, perkiraan energi total, dan setara massa Bumi.
Default (R = 100 m, sigma = 0,05, v = 1,5c) harus menghasilkan kontraksi
−1,124×10⁷ /detik dan energi total 1,086×10⁴⁵ Joule — sama seperti
`simulations/01-warp-drive/warp_drive_sim.py`.

### 2. Force Multiplier
Slider: adopsi AI 0–100%.
Yang tampil: Force Multiplier total, efek langsung, sinergi jaringan,
output kota, kerugian inefisiensi, dan 5 sistem paling boros.
Default (adopsi 100%) harus menghasilkan 2,55x — sama seperti
`simulations/02-force-multiplier/force_multiplier.py`.

### 3. Peradaban 20 Tahun
Pilihan skenario (Pesimis / Baseline / Optimis) + slider tahun 2026–2046.
Yang tampil: Indeks Peradaban, domain tumbuh tercepat, dan ranking ancaman.
Default (Baseline, 2046) harus menghasilkan indeks 90,3 — sama seperti
`simulations/04-peradaban-20-tahun/peradaban_20_tahun.py`.

## Rumus

Semua rumus ditampilkan di bawah tiap panel di `index.html`, dan sama persis
dengan script Python aslinya. Tidak ada yang disembunyikan.

## Batasan — baca dulu

- Ini **model contoh** dengan data sintetis dan asumsi transparan.
- Warp drive butuh energi negatif sebesar 10³⁸ J/m³ — tidak ada material
  seperti itu yang diketahui ada. Demo ini bukan bukti warp drive bisa dibuat.
- Force Multiplier dan peta peradaban bukan data kota atau negara nyata.
- Demo hanya berjalan kalau kamu membukanya secara sukarela. Tidak ada
  auto-download, tidak ada koneksi jaringan, tidak ada penyebaran ke sistem lain.
