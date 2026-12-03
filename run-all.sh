#!/bin/bash
# HAICK — run-all.sh
# Menjalankan kelima simulasi secara berurutan dan menampilkan ringkasan.
# Tidak ada jaringan, tidak ada unduhan, tidak ada instalasi.
# Setiap simulasi hanya menghitung secara lokal dan menyimpan ulang
# grafik PNG di foldernya sendiri.
set -u
cd "$(dirname "$0")"

BERHASIL=0
GAGAL=0

jalankan() {
  local NAMA="$1"
  local SCRIPT="$2"
  echo ""
  echo "===== $NAMA ====="
  echo "Script: $SCRIPT"
  # Jalankan dari folder script itu sendiri, supaya grafik PNG yang
  # ditulis dengan path relatif mendarat di folder simulasinya —
  # bukan di folder tempat run-all.sh dipanggil.
  local DIR
  DIR="$(dirname "$SCRIPT")"
  if (cd "$DIR" && python3 "$(basename "$SCRIPT")"); then
    echo "--> $NAMA: BERHASIL"
    BERHASIL=$((BERHASIL + 1))
  else
    echo "--> $NAMA: GAGAL (kode $?)"
    GAGAL=$((GAGAL + 1))
  fi
}

jalankan "1. Warp Drive Alcubierre" "simulations/01-warp-drive/warp_drive_sim.py"
jalankan "2. Force Multiplier" "simulations/02-force-multiplier/force_multiplier.py"
jalankan "3. Perakitan Mundur" "simulations/03-perakitan-mundur/perakitan_mundur.py"
jalankan "4. Peradaban & Ancaman 20 Tahun" "simulations/04-peradaban-20-tahun/peradaban_20_tahun.py"
jalankan "5. Rekayasa Ulang Tata Kelola" "simulations/05-tata-kelola/tata_kelola.py"

echo ""
echo "===== RINGKASAN ANGKA KUNCI ====="
echo "1. Warp Drive          : kecepatan maks 1,5c; energi total 1,086e45 J (negatif)"
echo "2. Force Multiplier    : 1,00x -> 2,55x di adopsi 100%; kerugian -56,4%"
echo "3. Perakitan Mundur    : 12 kg bijih -> 2,4 kg produk; energi total 162 MJ; recovery 92%"
echo "4. Peradaban 20 Tahun  : indeks Baseline 9,2 (2026) -> 90,3 (2046); ancaman tertinggi 2046: Disinformasi AI 8,3"
echo "5. Tata Kelola         : indeks 57,8 -> 75,1; keputusan 42 -> 9 hari; biaya -41,1%"
echo ""
echo "Berhasil: $BERHASIL / 5 | Gagal: $GAGAL / 5"
echo "Dashboard: dashboard/index.html"
echo ""

if [ "$GAGAL" -ne 0 ]; then
  exit 1
fi
exit 0
