# HAICK — Dashboard Simulasi

Dashboard gabungan lima simulasi dalam satu halaman. Buka `index.html` langsung di browser, tidak perlu server dan tidak perlu instalasi tambahan.

## Cara membuka

Buka file `index.html` di folder ini dengan browser apa pun (klik dua kali, atau seret ke jendela browser). Semua grafik tersimpan lokal di folder `assets/`, jadi dashboard tetap tampil tanpa internet.

## Isi dashboard

| Tahap | Topik | Script |
|---|---|---|
| 1 | Warp Drive Alcubierre | `../simulations/01-warp-drive/warp_drive_sim.py` |
| 2 | Force Multiplier | `../simulations/02-force-multiplier/force_multiplier.py` |
| 3 | Perakitan Mundur | `../simulations/03-perakitan-mundur/perakitan_mundur.py` |
| 4 | Peradaban & Ancaman 20 Tahun | `../simulations/04-peradaban-20-tahun/peradaban_20_tahun.py` |
| 5 | Rekayasa Ulang Tata Kelola | `../simulations/05-tata-kelola/tata_kelola.py` |

Total 15 grafik, 3 per tahap, semuanya disalin ke `assets/`.

## Angka kunci gabungan

- Warp Drive: kecepatan maks 1,5c, energi total 1,086 × 10⁴⁵ Joule (negatif).
- Force Multiplier: 1,00x → 2,55x di adopsi 100%, kerugian inefisiensi turun 56,4%.
- Perakitan Mundur: 12 kg bijih → 2,4 kg produk, energi total 162 MJ, recovery 92%.
- Peradaban 20 Tahun: indeks Baseline 9,2 (2026) → 90,3 (2046).
- Tata Kelola: indeks gabungan 57,8 → 75,1, waktu keputusan 42 hari → 9 hari.

## Folder sumber

- `../simulations/01-warp-drive/`
- `../simulations/02-force-multiplier/`
- `../simulations/03-perakitan-mundur/`
- `../simulations/04-peradaban-20-tahun/`
- `../simulations/05-tata-kelola/`
- `dashboard/` (folder ini)

## Catatan jujur

Semua yang ada di dashboard ini adalah model simulasi dengan data contoh dan asumsi yang transparan di masing-masing script. Ini bukan bukti teknologi nyata bisa dibuat, bukan prediksi pasti masa depan, dan bukan rencana kebijakan nyata.
