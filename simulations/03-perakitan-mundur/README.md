# Perakitan Mundur — HAICK Tahap 3

Simulasi pembalikan **urutan proses** (reverse process) untuk satu produk
konkret: **Modul Sensor Navigasi Drone**.

Tahap 1 sudah jadi (Warp Drive Alcubierre di `../haick-warp-drive/`),
tahap 2 sudah jadi (Force Multiplier di `../haick-force-multiplier/`).
Tahap 3 ini mengambil ide yang berbunyi:

> "Teknologi tersebut diekstraksi di dalam simulasi AI yang membalikkan
> panah waktu termodinamika lokal... Para [artefak] tersebut 'terurai
> kembali' menjadi bahan mentah secara perlahan saat waktu di dalam
> simulasi AI diputar mundur. Setiap tahap pengelasan, pemrograman, dan
> sintesis material terekam secara terbalik dari produk jadi hingga
> menjadi bijih logam dan kode dasar."

## Cara menjalankan

```bash
cd ~/workspace/haick-perakitan-mundur
python3 perakitan_mundur.py
```

Hanya butuh `numpy` + `matplotlib`. Tidak perlu install apa-apa lagi.
Script akan mencetak angka kunci dan menghasilkan 3 plot PNG di folder
yang sama.

## Produk dan 7 tahapnya

| Tahap | Durasi | Energi | Massa terakit | Kompleksitas |
|---|---|---|---|---|
| 1. Bijih logam | 10 hari | 5 MJ | 0,00 kg | 2 / 100 |
| 2. Pemurnian material | 15 hari | 18 MJ | 0,30 kg | 10 / 100 |
| 3. Sintesis komponen | 15 hari | 25 MJ | 0,90 kg | 28 / 100 |
| 4. Fabrikasi sirkuit | 20 hari | 40 MJ | 1,60 kg | 55 / 100 |
| 5. Pengelasan / perakitan | 15 hari | 22 MJ | 2,20 kg | 78 / 100 |
| 6. Pemrograman / firmware | 15 hari | 8 MJ | 2,40 kg | 95 / 100 |
| 7. Produk jadi | 10 hari | 2 MJ | 2,40 kg | 100 / 100 |

Bahan mentah yang masuk: **12,00 kg bijih logam** → produk jadi
**2,40 kg** (efisiensi massa 20%, sisanya limbah proses). Informasi
yang terkandung di produk jadi: **13.800 bit**.

Maju: t = 0 → 100 hari. Mundur: t = 100 → 200 hari, tahap dibalik
7 → 1 (firmware dihapus dulu, lalu lasan dilepas, sirkuit dibongkar,
dan seterusnya sampai kembali ke bijih logam dan kode dasar).

## Angka kunci hasil simulasi

- Durasi maju: **100 hari**, durasi mundur: **100 hari**
- Energi maju: **120 MJ**
- Energi bongkar (mundur): **42 MJ** (6 MJ × 7 tahap)
- Energi total: **162 MJ**
- Kompleksitas puncak: **100 / 100** di t = 100, kembali ke **0** di t = 200
- Massa terakit puncak: **2,40 kg** di t = 100, kembali ke **0** di t = 200
- Massa yang bisa dipulihkan: **2,208 kg (92%)**, hilang/rusak **0,192 kg**
- Entropi proses: **naik terus**, maju maupun mundur

## Cara baca 3 plot

1. **`01-timeline-tahap.png`** — Diagram alir 7 tahap. Atas: maju
   (t 0–100, bijih → produk jadi). Bawah: mundur (t 100–200, produk
   jadi → bijih + kode dasar). Angka di dalam bar adalah nomor tahap,
   pemetaan nomor → nama ada di bawah grafik.
2. **`02-kompleksitas-massa.png`** — Kurva biru: kompleksitas naik
   0 → 100 saat maju, turun 100 → 0 saat mundur. Kurva merah: massa
   terakit naik 0 → 2,40 kg, lalu turun kembali ke 0. Titik baliknya
   di t = 100.
3. **`03-energi-entropi.png`** — Kurva hijau: energi kumulatif
   (120 MJ di titik balik, 162 MJ di akhir). Garis ungu putus-putus:
   entropi proses. Keduanya **terus naik, bahkan saat mundur** — ini
   poin terpenting dari simulasi ini.

## Yang TIDAK dibuktikan simulasi ini (baca dulu, penting)

- **Bukan pembalikan waktu fisik.** Yang dibalik di sini adalah
  urutan proses di dalam model, bukan waktu itu sendiri.
- **Simetri-T mikroskopis ≠ memutar mundur waktu makroskopik.**
  Simetri-T berlaku untuk hukum gerak partikel yang reversibel.
  Membongkar mesin nyata tidak terjadi otomatis hanya karena
  "waktu diputar mundur" di simulasi.
- **Membongkar butuh kerja tambahan.** Di model ini membongkar
  menghabiskan 42 MJ ekstra dan entropi tetap naik. Tidak ada
  yang gratis.
- **Bukan bukti artefak alien bisa diurai otomatis.** Produknya
  adalah modul drone fiktif dengan angka contoh yang transparan
  di `perakitan_mundur.py`. Ubah angka di tabel tahap, hasilnya
  ikut berubah — dan memang begitu cara kerja model yang jujur.

## Kalau mau coba-coba

Ubah tabel `TAHAP` di bagian atas `perakitan_mundur.py` (durasi,
energi, massa, kompleksitas tiap tahap), atau ubah
`RECOVERY_MUNDUR` (0,92) dan `ENERGI_BONGKAR_PER_TAHAP_MJ` (6,0),
lalu jalankan ulang dan lihat bagaimana angka totalnya berubah.
