# HAICK — Paket Simulasi Terbuka

HAICK adalah kumpulan lima simulasi Python yang bisa dijalankan ulang, plus satu dashboard gabungan dalam satu halaman HTML. Paket ini dibagikan secara **terbuka dan sukarela**: siapa pun boleh mengunduh, membaca, menjalankan, dan mengubahnya — tidak ada instalasi tersembunyi, tidak ada unduhan otomatis, dan tidak ada kode yang berjalan tanpa persetujuan pengguna.

> **HAICK is an open collection of five re-runnable Python simulations, plus a single-page dashboard. It is shared openly and voluntarily: anyone may download, read, run, and modify it — no hidden installs, no automatic downloads, and no code runs without the user's explicit consent.**

## Isi paket / Contents

| # | Simulasi / Simulation | Satu kalimat / One sentence | Angka kunci / Key numbers |
|---|---|---|---|
| 1 | Warp Drive Alcubierre — `simulations/01-warp-drive/` | Simulasi metrik Alcubierre 1994: gelembung warp mengontraksi ruang di depan dan mengekspansi ruang di belakang. | Kecepatan maks 1,5c (R = 100 m); kontraksi/ekspansi ±1,124 × 10⁷/detik; energi total 1,086 × 10⁴⁵ J (negatif, setara 2.023 massa Bumi). |
| 2 | Force Multiplier — `simulations/02-force-multiplier/` | Model kota sintetis 12 sistem: AI memetakan inefisiensi dan mengintegrasikan sistem sehingga output naik non-linear. | Multiplier 1,00x → 2,55x di adopsi 100% (1,44x di 50%); kerugian inefisiensi 352,6 → 153,6/hari (−56,4%). |
| 3 | Perakitan Mundur — `simulations/03-perakitan-mundur/` | Model pembalikan urutan proses: modul sensor drone dirakit 7 tahap dari bijih logam, lalu diurai kembali tahap demi tahap. | 12 kg bijih → 2,4 kg produk; energi total 162 MJ (maju 120 MJ + bongkar 42 MJ); massa dipulihkan 92%. |
| 4 | Peradaban & Ancaman 20 Tahun — `simulations/04-peradaban-20-tahun/` | Futurologi 2026–2046 berbasis kurva logistik untuk 6 domain, dengan 3 skenario dan peta ancaman jangka panjang. | Indeks Peradaban Baseline 9,2 → 90,3; AI tumbuh paling cepat 0,11 → 0,99; ancaman tertinggi 2046: Disinformasi AI 8,3. |
| 5 | Rekayasa Ulang Tata Kelola — `simulations/05-tata-kelola/` | Rekayasa ulang 4 pilar (tata kelola, infrastruktur fisik, sintesis pengetahuan, evolusi kognitif) dengan biaya dan risiko transisi. | Indeks gabungan 57,8 → 75,1 (+30%); waktu keputusan 42 → 9 hari (−78,6%); biaya birokrasi −41,1%; transparansi 38 → 78. |

Dashboard gabungan: `dashboard/index.html` — 5 tahap, 15 grafik, bisa dibuka langsung di browser tanpa server dan tanpa internet.

## Cara membuka dashboard / Opening the dashboard

Buka file `dashboard/index.html` dengan browser apa pun (klik dua kali, atau seret ke jendela browser). Semua grafik tersimpan lokal di `dashboard/assets/`.

> Open `dashboard/index.html` in any browser (double-click, or drag it into a browser window). All charts are stored locally in `dashboard/assets/`.

## Cara menjalankan simulasi / Running the simulations

Persyaratan / Requirements: Python 3 + `numpy` + `matplotlib`. Tidak perlu paket lain.

```bash
# Jalankan semuanya sekaligus (dengan konfirmasi dulu):
./install.sh

# Atau jalankan semuanya tanpa cek instalasi:
./run-all.sh

# Atau jalankan satu simulasi saja:
python3 simulations/01-warp-drive/warp_drive_sim.py
python3 simulations/02-force-multiplier/force_multiplier.py
python3 simulations/03-perakitan-mundur/perakitan_mundur.py
python3 simulations/04-peradaban-20-tahun/peradaban_20_tahun.py
python3 simulations/05-tata-kelola/tata_kelola.py
```

Setiap script mencetak angka kuncinya di terminal dan menyimpan ulang grafik PNG di foldernya sendiri.

## Cara instalasi yang aman / Safe installation

`install.sh` hanya melakukan ini, dan tidak ada yang lain:

1. Mengecek `python3`, `numpy`, dan `matplotlib` sudah ada atau belum.
2. Menjelaskan apa yang akan dijalankan.
3. Meminta konfirmasi eksplisit — ketik `y` lalu Enter — sebelum menjalankan apa pun.
4. Menjalankan kelima simulasi secara berurutan dan melaporkan hasilnya.

Tidak ada koneksi jaringan, tidak ada unduhan, tidak ada perubahan sistem, dan tidak ada eksekusi tanpa persetujuan. Kalau dependensi belum ada, `install.sh` berhenti dan memberi tahu cara memasangnya secara manual (`pip install numpy matplotlib`) — instalasi itu pun hanya terjadi kalau pengguna sendiri yang menjalankannya.

> `install.sh` only checks for `python3`, `numpy`, and `matplotlib`, explains what it will run, asks for explicit confirmation (type `y` and press Enter) before running anything, and then runs the five simulations in order. No network access, no downloads, no system changes, and no execution without consent.

## Batasan jujur / Honest limitations

Semua yang ada di paket ini adalah **model simulasi dengan data contoh dan asumsi yang transparan** di masing-masing script. Ini bukan bukti teknologi nyata bisa dibuat, bukan prediksi pasti masa depan, dan bukan rencana kebijakan nyata. Ubah asumsi di script, hasilnya ikut berubah.

> Everything in this package is a **simulation model with example data and transparent assumptions**. It is not proof that a real technology can be built, not a certain prediction of the future, and not a real policy plan. Change an assumption in a script, and the result changes with it.

## Lisensi / License

MIT — lihat `LICENSE`. Bebas dipakai, diubah, dan dibagikan, dengan tetap mencantumkan lisensi ini.
