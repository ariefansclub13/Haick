# Peta Peradaban & Ancaman 20 Tahun (2026–2046)

HAICK Tahap 4. Model skenario, bukan ramalan.

## Intinya apa?

Idenya: jangan cuma menganalisis ancaman
setahun ke depan, tapi puluhan tahun ke depan, dan jangan cuma
memetakan ancaman — petakan peradabannya sendiri.

Simulasi ini melakukan versi nyatanya, dengan cara yang jujur:
ambil perkembangan dunia saat ini, pasang asumsi yang transparan,
lalu lihat apa yang terjadi kalau asumsi itu benar.

## Yang dimodelkan

**Horizon:** 2026–2046 (20 tahun).

**6 domain peradaban**, masing-masing dengan kurva adopsi
berbentuk S (logistik):

| Domain | Bobot | Laju (r) | Titik belok |
|---|---|---|---|
| AI / Komputasi | 0,25 | 0,35 | 2032 |
| Energi | 0,20 | 0,22 | 2036 |
| Transport / Antariksa | 0,15 | 0,25 | 2038 |
| Biotek / Kesehatan | 0,15 | 0,27 | 2035 |
| Material / Manufaktur | 0,15 | 0,20 | 2037 |
| Tata Kelola / Keamanan | 0,10 | 0,15 | 2040 |

Rumus logistiknya: `A(t) = 1 / (1 + exp(-r * (t - t_mid)))`.
Adopsi 0 = belum dipakai sama sekali, 1 = dipakai penuh.

**Indeks Peradaban** = rata-rata terbobot adopsi 6 domain × 100.

**3 skenario**, bedanya cuma geser titik belok:
- Pesimis: titik belok 4 tahun lebih lambat
- Baseline: seperti tabel di atas
- Optimis: titik belok 4 tahun lebih cepat

Sengaja cuma geser titik belok. Mengubah laju `r` saja ternyata
membuat Pesimis malah lebih tinggi di tahun awal (ekor kurva
logistik yang lebih datar) — itu cacat, jadi tidak dipakai.

**6 ancaman**, skor risiko = Probabilitas (0–1) × Dampak (1–10),
skala 0–10. Probabilitasnya berubah seiring adopsi domain pemicunya,
misalnya Disinformasi AI naik kalau adopsi AI naik, Risiko Tata
Kelola turun kalau tata kelola membaik.

## Cara menjalankan

```bash
cd ~/workspace/haick-peradaban-20-tahun
python3 peradaban_20_tahun.py
```

Hanya butuh `numpy` + `matplotlib`. Tidak perlu install apa-apa lagi.

## Angka kunci (Baseline, kecuali disebut lain)

- Indeks Peradaban 2026 → 2046:
  - Pesimis: 3,7 → 80,8
  - Baseline: 9,2 → 90,3
  - Optimis: 22,2 → 95,2
- Domain tumbuh paling cepat: **AI / Komputasi**, 0,11 → 0,99 (+0,88).
  Paling lambat: Tata Kelola / Keamanan, 0,11 → 0,71 (+0,60).
- 3 ancaman tertinggi di 2046 (Baseline):
  1. Disinformasi AI — 8,3
  2. Kesenjangan teknologi — 7,2
  3. Ketimpangan akses — 6,2
- Perbandingan: di 2026 ancaman tertinggi masih Risiko Tata Kelola
  (5,0). Di 2036 sudah bergeser ke Disinformasi AI (7,4).
- Dua ancaman justru turun: Ketergantungan Energi 4,2 → 2,5 dan
  Risiko Tata Kelola 5,0 → 2,6, karena domain pemicunya membaik.

## Cara baca plot

- **01-adopsi-6-domain.png** — kurva S tiap domain (Baseline).
  AI naik paling dulu dan paling tinggi, Tata Kelola paling lambat.
- **02-heatmap-risiko.png** — peta panas 6 ancaman × 5 tahun
  (2026, 2031, 2036, 2041, 2046). Makin merah = makin berisiko.
  Baris Disinformasi AI makin merah ke kanan, baris Ketergantungan
  Energi dan Risiko Tata Kelola makin pucat ke kanan.
- **03-indeks-3-skenario.png** — indeks gabungan untuk Pesimis,
  Baseline, dan Optimis. Ketiganya naik, tapi Optimis sudah jauh
  di depan sejak awal karena titik beloknya lebih cepat.

## Yang TIDAK dibuktikan simulasi ini

- Ini **bukan prediksi pasti** dan **bukan data resmi**. Ini skenario
  dengan data contoh dan asumsi S-curve yang transparan.
- Kurva logistik adalah tebakan bentuk yang masuk akal untuk adopsi
  teknologi, tapi sejarah sering mematahkannya: teknologi bisa
  mandek, dilarang, atau justru meledak lebih cepat.
- Skor risiko ancaman itu buatan: probabilitas awal, dampak, dan
  koefisiennya dipilih penulis, bukan diukur dari data dunia nyata.
- Ubah `r`, `t_mid`, atau koefisien ancaman di script, hasilnya
  ikut berubah. Itulah gunanya model yang transparan: kamu bisa
  melihat asumsi mana yang paling menentukan hasil.

## Kalau mau lanjut

- Ubah `t_mid` satu domain di bagian atas script dan jalankan ulang,
  lihat bagaimana indeks dan ranking ancaman bergeser.
- Tambah domain ke-7 atau ancaman ke-7 dengan pola yang sama.
- Tahap HAICK berikutnya yang belum dikerjakan: Rekayasa Ulang
  Tata Kelola, atau gabung Tahap 1–4 jadi satu dashboard.
