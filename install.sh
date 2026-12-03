#!/bin/bash
# HAICK — install.sh (AMAN & TRANSPARAN / SAFE & TRANSPARENT)
#
# Yang dilakukan script ini — dan TIDAK ADA yang lain:
#   1. Mengecek python3, numpy, dan matplotlib sudah ada atau belum.
#   2. Menjelaskan apa yang akan dijalankan.
#   3. Meminta konfirmasi eksplisit dari pengguna (ketik y) SEBELUM
#      menjalankan simulasi apa pun.
#   4. Menjalankan kelima simulasi secara berurutan dan melaporkan hasilnya.
#
# Yang TIDAK dilakukan script ini:
#   - Tidak ada koneksi jaringan, tidak ada unduhan.
#   - Tidak ada instalasi paket otomatis (tidak ada pip install di sini).
#   - Tidak ada perubahan sistem di luar folder paket ini
#     (hanya grafik PNG yang ditulis ulang oleh masing-masing simulasi).
#   - Tidak ada eksekusi tanpa persetujuan pengguna.
#
# Kalau dependensi belum ada, script berhenti dan memberi tahu cara
# memasangnya secara manual. Pemasangan itu pun hanya terjadi kalau
# pengguna sendiri yang menjalankannya.
set -u
cd "$(dirname "$0")"

echo "=== HAICK — Instalasi Terbuka ==="
echo ""
echo "Script ini HANYA akan:"
echo "  1. Mengecek python3, numpy, dan matplotlib."
echo "  2. Menjalankan 5 simulasi di folder simulations/ secara berurutan."
echo "  3. Melaporkan hasil tiap simulasi."
echo ""
echo "Script ini TIDAK akan mengunduh apa pun, TIDAK memakai jaringan,"
echo "dan TIDAK mengubah sistem Anda di luar folder paket ini."
echo ""

# --- 1. Cek dependensi (hanya cek, tidak menginstal) ---
echo "--- Cek dependensi ---"
if ! command -v python3 >/dev/null 2>&1; then
  echo "TIDAK DITEMUKAN: python3 belum terpasang."
  echo "Pasang Python 3 secara manual, lalu jalankan lagi ./install.sh"
  exit 1
fi
echo "OK: python3 = $(python3 --version 2>&1)"

if ! python3 -c "import numpy" 2>/dev/null; then
  echo "TIDAK DITEMUKAN: numpy belum terpasang."
  echo "Pasang secara manual dengan:  pip install numpy matplotlib"
  echo "Lalu jalankan lagi ./install.sh"
  exit 1
fi
echo "OK: numpy tersedia."

if ! python3 -c "import matplotlib" 2>/dev/null; then
  echo "TIDAK DITEMUKAN: matplotlib belum terpasang."
  echo "Pasang secara manual dengan:  pip install numpy matplotlib"
  echo "Lalu jalankan lagi ./install.sh"
  exit 1
fi
echo "OK: matplotlib tersedia."
echo ""
echo "Semua dependensi terpenuhi."
echo ""

# --- 2. Minta konfirmasi eksplisit ---
echo "Yang akan dijalankan, secara berurutan:"
echo "  1. simulations/01-warp-drive/warp_drive_sim.py"
echo "  2. simulations/02-force-multiplier/force_multiplier.py"
echo "  3. simulations/03-perakitan-mundur/perakitan_mundur.py"
echo "  4. simulations/04-peradaban-20-tahun/peradaban_20_tahun.py"
echo "  5. simulations/05-tata-kelola/tata_kelola.py"
echo ""
echo "Setiap simulasi hanya menghitung di komputer Anda dan menyimpan"
echo "ulang grafik PNG di foldernya sendiri."
echo ""
printf "Lanjutkan? Ketik y lalu Enter untuk lanjut, atau apa pun selain y untuk batal: "
read -r JAWABAN
if [ "$JAWABAN" != "y" ] && [ "$JAWABAN" != "Y" ]; then
  echo "Dibatalkan oleh pengguna. Tidak ada simulasi yang dijalankan."
  exit 0
fi
echo ""
echo "Konfirmasi diterima. Menjalankan simulasi..."
echo ""

# --- 3. Jalankan semua simulasi ---
./run-all.sh
STATUS=$?
if [ "$STATUS" -eq 0 ]; then
  echo ""
  echo "=== Instalasi selesai: semua 5 simulasi berhasil dijalankan. ==="
  echo "Buka dashboard di: dashboard/index.html"
else
  echo ""
  echo "=== Selesai dengan masalah: ada simulasi yang gagal (kode $STATUS). ==="
  echo "Lihat pesan di atas untuk detailnya."
  exit "$STATUS"
fi
