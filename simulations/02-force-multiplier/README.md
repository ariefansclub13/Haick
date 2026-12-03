# Pemetaan AI / Force Multiplier — HAICK Tahap 2

Model sintetis yang beneran bisa dijalankan. Lanjutan dari Tahap 1
(simulasi Warp Drive Alcubierre di `../haick-warp-drive/`).

## Force Multiplier itu apa, di sini?

Definisi operasional yang dipakai di script ini, bukan jargon:

> **Force Multiplier = Output dengan AI / Output tanpa AI**

Kalau multiplier = 1.00x, artinya tidak ada perubahan.
Kalau 2.55x, artinya output model naik 2,55 kali lipat dari baseline
**di dalam model ini** — dengan asumsi-asumsi di bawah.

## Apa yang dimodelkan?

Kota sintetis dengan 12 sistem, masing-masing punya efisiensi awal
(0,45–0,85) dan beban (satuan output per hari):

| Sistem | Efisiensi awal | Beban |
|---|---|---|
| Energi | 0,62 | 100 |
| Air | 0,71 | 80 |
| Transport | 0,48 | 90 |
| Kesehatan | 0,58 | 85 |
| Pendidikan | 0,66 | 70 |
| Komunikasi | 0,78 | 75 |
| Pangan | 0,55 | 80 |
| Limbah | 0,45 | 60 |
| Keamanan | 0,69 | 65 |
| Ekonomi | 0,60 | 95 |
| Data | 0,82 | 70 |
| Pemerintahan | 0,52 | 60 |

Total beban 930 satuan/hari, output tanpa AI 577,5 satuan/hari.
Sistem-sistem ini dihubungkan 20 koneksi (Energi dan Data jadi hub).

Rumusnya transparan, semua ada di `force_multiplier.py`:

1. **Output satu sistem** = beban × efisiensi.
2. **Efisiensi dengan AI** pada adopsi `a` (0–1):
   `e' = e + (0,95 − e) × 0,65 × a`
   AI menutup 65% jarak menuju efisiensi 0,95. Efisiensi tidak
   pernah mencapai 1,0.
3. **Efek jaringan** (terinspirasi Metcalfe, versi sederhana):
   `S(a) = 1 + 0,9 × a²`
   Nilai jaringan tumbuh dengan jumlah pasangan sistem yang
   terhubung, jadi non-linear. Angka 0,9 adalah **asumsi model** —
   ubah angka itu, hasilnya ikut berubah.
4. **Multiplier(a)** = (output langsung(a) / output awal) × S(a)

## Hasil simulasi (sudah dijalankan, exit 0)

**Tiga skenario:**

- (a) Tanpa AI: **1,00x** (baseline)
- (b) AI parsial, hanya di Energi (beban terbesar): **1,04x**
  — satu sistem saja tidak banyak mengubah kota.
- (c) AI terintegrasi, semua sistem terhubung:

| Adopsi AI | Multiplier | Efek langsung | Sinergi jaringan |
|---|---|---|---|
| 25% | **1,15x** | 1,09x | 1,06x |
| 50% | **1,44x** | 1,17x | 1,23x |
| 75% | **1,90x** | 1,26x | 1,51x |
| 100% | **2,55x** | 1,34x | 1,90x |

Pola naiknya makin curam karena sinergi memakai `a²`. Di adopsi
rendah, yang dominan efek langsung; di adopsi tinggi, yang
dominan efek jaringan. Output dengan AI 100% = 1.475,1 satuan/hari.

**5 sistem paling tidak efisien (diurutkan dari efisiensi terendah):**

| Sistem | Efisiensi | Kerugian |
|---|---|---|
| Limbah | 0,45 | 33,0 /hari |
| Transport | 0,48 | 46,8 /hari |
| Pemerintahan | 0,52 | 28,8 /hari |
| Pangan | 0,55 | 36,0 /hari |
| Kesehatan | 0,58 | 35,7 /hari |

Catatan: Transport kerugiannya paling besar (46,8) walau
efisiensinya bukan yang terendah, karena bebannya besar.
Total kerugian awal 352,6/hari → sesudah AI 100% tinggal
153,6/hari. **Yang bisa dihemat: 198,9 satuan/hari (56,4%).**

## Cara menjalankan

```bash
cd ~/workspace/haick-force-multiplier
python3 force_multiplier.py
```

Hanya butuh `numpy` + `matplotlib` (keduanya sudah tersedia,
tidak perlu install). `networkx` tidak dipakai — peta jaringan
digambar manual dengan matplotlib supaya tidak ada dependensi
tambahan.

## Cara baca 3 plot

1. **01-peta-jaringan-kota.png** — peta jaringan 12 sistem,
   kiri sebelum AI, kanan sesudah AI 100%. Warna simpul =
   efisiensi (merah rendah, hijau tinggi), ukuran simpul = beban.
   Sesudah AI semua simpul jadi hijau: efisiensi naik dari
   0,45–0,82 menjadi 0,66–0,91.
2. **02-force-multiplier-vs-adopsi.png** — kurva biru = multiplier
   total, garis oranye putus-putus = efek langsung saja tanpa
   sinergi. Jarak keduanya adalah kontribusi efek jaringan.
   Makin ke kanan, jaraknya makin lebar.
3. **03-kerugian-inefisiensi.png** — batang merah = kerugian
   sebelum AI, hijau = sesudah AI 100%, diurutkan dari kerugian
   terbesar. Transport, Ekonomi, dan Energi paling banyak
   berkurang secara absolut.

## Apa yang TIDAK dibuktikan

Jujur saja, ini penting:

- Ini **model sintetis dengan data contoh**. Bukan data kota nyata,
  bukan data Cimahi, bukan data negara mana pun.
- Ini **bukan bukti** AI bisa melipatgandakan kekuatan negara
  secara otomatis, dan bukan bukti AI bisa "merekayasa ulang
  total tata kelola dan infrastruktur" di dunia nyata.
- Angka 2,55x sepenuhnya bergantung pada asumsi di atas
  (0,65 dan 0,9). Ganti asumsinya, ganti hasilnya.
- Yang dibuktikan di sini hanya: **kalau** efisiensi tiap sistem
  naik seperti rumus di atas **dan** ada efek jaringan seperti
  rumus di atas, **maka** multiplier-nya non-linear seperti kurva
  di plot 2. Itu demonstrasi model, bukan ramalan.

## Kalau mau lanjut

- Ubah `0.65` atau `0.9` di fungsi `eff_ai` / `sinergi`, lalu
  jalankan ulang dan lihat seberapa sensitif hasilnya.
- Ganti efisiensi awal / beban di tabel `SISTEM` dengan data
  nyata satu RT / satu usaha kecil, lalu lihat ranking
  inefisiensinya berubah seperti apa.
- Langkah berikut yang masuk akal: terapkan pola
  yang sama ke satu sistem nyata yang kecil (misalnya alur
  kerja konten / katering), bukan langsung ke "negara".
