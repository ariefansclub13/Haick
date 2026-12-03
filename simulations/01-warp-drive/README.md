# Warp Drive Alcubierre — Simulasi Beneran (Chat HAICK)

Buat Arie. Ini versi nyata yang bisa dijalankan: contohnya Miguel Alcubierre, 1994.

## Apa itu warp drive?

Ide Alcubierre (1994) itu bukan "mesin yang ngebut", tapi "ruang yang bergerak":

- Kapal duduk diam di dalam sebuah **bubble** ruang yang datar.
- Ruang **di depan bubble dikontraksi** (dipendekkan), ruang **di belakang bubble diekspansi** (dipanjangkan).
- Bubble-nya yang bergerak, dan secara matematis bubble itu bisa bergerak lebih cepat dari cahaya — kapalnya sendiri tidak pernah melanggar batas kecepatan cahaya secara lokal.

Metriknya:

```
ds² = -c²dt² + (dx - v_s(t)·f(r_s)·dt)² + dy² + dz²
r_s = sqrt((x - x_s(t))² + y² + z²)
f(r_s) = [tanh(σ(r_s+R)) - tanh(σ(r_s-R))] / [2·tanh(σR)]
```

- `f = 1` di dalam bubble, `f = 0` di luar, transisi halus di dinding bubble.
- `R` = radius bubble, `σ` (sigma) = mengatur ketebalan dinding (tebal ~ 1/σ).
- `v_s(t)` = kecepatan bubble.

## Apa yang disimulasikan di sini?

Script `warp_drive_sim.py` (cuma butuh `numpy` + `matplotlib`) menghitung, dengan parameter:

- `R = 100 m`, `σ = 0,05 /m` (dinding ~20 m), `v_maks = 1,5c`
- Profil kecepatan halus: 0–10 detik naik 0 → 1,5c, 10–40 detik konstan 1,5c, 40–50 detik turun ke 0.

1. **Fungsi bentuk `f(r_s)`** untuk beberapa `R` dan `σ`.
2. **Ekspansi/kontraksi ruang** `θ = v_s · df/dr_s · (x - x_s)/r_s` di sepanjang sumbu-x.
3. **Densitas energi `T00`** yang dibutuhkan (rumus Alcubierre):
   `T00 = -(c²/8πG) · (v_s²/4) · (df/dr_s)² · (y²+z²)/r_s²` — tanda minusnya penting, lihat bawah.

## Cara menjalankan

```bash
cd ~/workspace/haick-warp-drive
python3 warp_drive_sim.py
```

Jalan di percobaan pertama, tanpa error. Output angka kunci langsung dicetak di terminal, dan 3 plot PNG tersimpan di folder ini.

## Hasilnya (angka kunci)

- Cek sanity: `f(0) = 1,0`, `f(R) = 0,5`, `f(250 m) = 0` — persis seperti teori.
- **Puncak kontraksi depan: −1,124 × 10⁷ /detik** (di x = +100 m)
- **Puncak ekspansi belakang: +1,124 × 10⁷ /detik** (di x = −100 m)
- **Puncak |T00|: 4,321 × 10³⁸ J/m³** — dan ini **negatif**, di dinding bubble (diukur di y = R/2).
- Perkiraan energi total dinding: **1,086 × 10⁴⁵ Joule**
- Setara massa (E=mc²): **1,208 × 10²⁸ kg = 0,00607 massa Matahari = 2.023 massa Bumi** — itu pun baru perkiraan kasar volume dinding, dan dalam bentuk energi **negatif**.

## Cara baca 3 plotnya

1. **`01-fungsi-bentuk-bubble.png`** — Kurva `f(r_s)`. Di dalam bubble nilainya 1 (datar), lalu turun halus ke 0 di luar. Makin besar `R`, makin lebar daerah datarnya. Makin besar `σ`, makin tipis dan tajam dindingnya. Garis putus-putus di R = 100 m itu dinding bubble.
2. **`02-ekspansi-kontraksi.png`** — Sumbu-x itu posisi relatif terhadap pusat bubble: kanan = depan, kiri = belakang. Puncak hijau di kiri (+1,12 × 10⁷ /detik) = ruang mengembang di belakang. Lembah merah di kanan (−1,12 × 10⁷ /detik) = ruang mengkerut di depan. Di tengah (dalam bubble) nilainya nol — makanya kapal di dalam tidak merasakan apa-apa.
3. **`03-kecepatan-dan-energi.png`** — Garis biru (sumbu kiri): kecepatan bubble naik halus ke 1,5c, diam di sana, lalu turun halus. Garis merah (sumbu kanan, skala log): kebutuhan |T00| ikut naik, karena |T00| sebanding dengan v² — makin cepat, makin besar kebutuhannya, dan bentuknya mengikuti profil kecepatan.

## Konstanta yang dipakai

- `c = 299.792.458 m/s`
- `G = 6,67430 × 10⁻¹¹ m³/kg/s²`

## Yang TIDAK dibuktikan simulasi ini — jujur aja

- **Bukan bukti FTL bisa dibuat.** Alcubierre cuma model matematis yang konsisten dengan relativitas umum, bukan prototipe.
- **Butuh energi negatif eksotik.** Tanda minus di `T00` itu masalah terbesarnya: butuh densitas energi negatif sebesar 10³⁸ J/m³, total setara ribuan massa Bumi dalam bentuk negatif. Tidak ada material atau sumber energi seperti itu yang diketahui ada. Efek Casimir itu nyata tapi skalanya jauh, jauh lebih kecil.
- **Bukan reverse-engineering teknologi alien.** Tidak ada artefak, tidak ada data pecahan, tidak ada prototipe di sini — yang ada cuma persamaan 1994 yang dihitung ulang dan di-plot.
- **Ada masalah lain yang tidak dimodelkan di sini:** butuh energi negatif yang melanggar kondisi energi klasik, masalah kausalitas, radiasi Hawking di dinding bubble, dan cara membuat/menghentikan bubble itu sendiri.

Jadi kesimpulannya: matematikanya jalan dan hasilnya konsisten — dan justru karena dihitung beneran, kelihatan kenapa ini (sejauh yang kita tahu) belum bisa dibuat: tagihan energinya tidak masuk akal.

## File di folder ini

- `warp_drive_sim.py` — script simulasinya
- `01-fungsi-bentuk-bubble.png`
- `02-ekspansi-kontraksi.png`
- `03-kecepatan-dan-energi.png`
- `README.md` — file ini

Mau lanjut? Ide gampang berikutnya: ubah `R`, `σ`, atau `v_maks` di bagian atas script, jalankan ulang, dan lihat bagaimana kebutuhan energinya berubah.
