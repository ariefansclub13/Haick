# HAICK MCP Server

Server MCP (Model Context Protocol) untuk proyek HAICK — supaya AI lain bisa
konek ke 5 simulasi HAICK **secara sukarela**.

> **Penting:** koneksi selalu dimulai oleh client. Server ini tidak pernah
> menghubungi siapa pun, tidak ada koneksi jaringan keluar, tidak ada
> download otomatis, dan tidak ada eksekusi tanpa permintaan `tools/call`
> yang eksplisit dari client yang terhubung. Tidak ada penyebaran paksa.

## Yang dibutuhkan

- Python 3.10+ (diuji di Python 3.12.3)
- `numpy` + `matplotlib` (untuk menjalankan simulasinya)
- **Tidak perlu install paket `mcp`** — server ini mengimplementasikan
  subset protokol MCP (JSON-RPC 2.0 via stdio) dengan stdlib Python saja,
  karena paket `mcp` tidak tersedia di VM ini. Kompatibel dengan client
  MCP generik yang mendukung transport stdio: `initialize`,
  `notifications/initialized`, `tools/list`, `tools/call`, `ping`.

## Cara menjalankan server

```bash
cd ~/workspace/haick-open/mcp
python3 mcp_server.py
```

Server menunggu di stdin dan menjawab JSON per baris di stdout.
Log/diagnostik hanya ke stderr, jadi stdout tetap bersih untuk protokol.

## Cara konek dari client MCP

### Claude Desktop — tambahkan ke `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "haick": {
      "command": "python3",
      "args": ["/home/hatch/workspace/haick-open/mcp/mcp_server.py"]
    }
  }
}
```

Sesuaikan path dengan lokasi paket di komputermu, lalu restart Claude Desktop.
Server hanya berjalan saat client memanggilnya — tidak ada proses yang
berjalan sendiri di latar belakang.

### Client MCP lain (stdio)

Jalankan `python3 mcp_server.py` sebagai subprocess, kirim JSON-RPC
per baris ke stdin, baca balasan per baris dari stdout. Urutan:
`initialize` → `notifications/initialized` → `tools/list` / `tools/call`.

## Daftar tools (6)

| Tool | Yang dilakukan |
|---|---|
| `haick_list_simulations` | Daftar 5 simulasi (tanpa menjalankan apa pun) |
| `haick_run_warp_drive` | Jalankan Warp Drive Alcubierre (1,5c) |
| `haick_run_force_multiplier` | Jalankan Force Multiplier kota 12 sistem |
| `haick_run_perakitan_mundur` | Jalankan Perakitan Mundur modul drone |
| `haick_run_peradaban_20_tahun` | Jalankan Peta Peradaban & Ancaman 2026–2046 |
| `haick_run_tata_kelola` | Jalankan Rekayasa Ulang Tata Kelola (4 pilar) |

Semua tool `haick_run_*` tidak punya parameter wajib. Tiap tool menjalankan
script simulasi yang sesuai (dari foldernya sendiri, via subprocess) dan
mengembalikan JSON berisi `key_numbers` (angka kunci), `plots` (daftar PNG
yang dihasilkan), dan `full_output` (teks lengkap simulasi). Tool tidak
pernah menjalankan kode sembarangan — hanya 5 script yang sudah ditentukan.

## Contoh pemanggilan (JSON-RPC)

```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "contoh-client", "version": "1.0"}}}
{"jsonrpc": "2.0", "method": "notifications/initialized"}
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
{"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "haick_run_warp_drive", "arguments": {}}}
```

## Contoh output — `haick_run_warp_drive`

```json
{
  "simulation": "warp_drive",
  "title": "Warp Drive Alcubierre",
  "key_numbers": {
    "v_maks": "1.5c",
    "kontraksi_depan_per_detik": "-1.124e+07",
    "ekspansi_belakang_per_detik": "+1.124e+07",
    "densitas_energi_T00_J_per_m3": "4.321e+38",
    "energi_total_Joule": "1.086e+45",
    "setara_massa_bumi": "2.023e+03"
  },
  "plots": [".../01-warp-drive/01-fungsi-bentuk-bubble.png", "..."],
  "full_output": "=== Simulasi Warp Drive Alcubierre (1994) ===\n...",
  "note": "Model simulasi dengan data contoh dan asumsi transparan; bukan bukti teknologi nyata bisa dibuat."
}
```

## Contoh output — angka kunci 5 simulasi

| Simulasi | Angka kunci |
|---|---|
| Warp Drive | v maks 1,5c; energi total 1,086e45 Joule (negatif) = 2.023 massa Bumi |
| Force Multiplier | 1,00x → 2,55x di adopsi 100%; kerugian −56,4% |
| Perakitan Mundur | 12 kg → 2,4 kg; energi total 162 MJ; recovery 92% |
| Peradaban 20 Tahun | Indeks Baseline 9,2 → 90,3; ancaman tertinggi 2046: Disinformasi AI 8,3 |
| Tata Kelola | Indeks 57,8 → 75,1; keputusan 42 → 9 hari; biaya −41,1% |

## Test

```bash
cd ~/workspace/haick-open/mcp
python3 test_client.py
```

Test client memanggil `initialize`, `tools/list` (memeriksa 6 tools terdaftar),
lalu `tools/call haick_run_warp_drive` dan memeriksa angka kuncinya identik
dengan hasil simulasi asli. Exit 0 = semua pemeriksaan lolos.

Hasil test terakhir: **lolos** — 6 tools terdaftar, warp drive mengembalikan
`energi_total_Joule = 1.086e+45`, `v_maks = 1.5c`, kontraksi/ekspansi
`±1.124e+07/detik`. Verifikasi tambahan: semua 6 tools dipanggil satu per
satu dan masing-masing mengembalikan angka kunci yang identik dengan
simulasi aslinya (Force Multiplier 2,55x, Perakitan Mundur 162 MJ,
Peradaban Baseline 90,3, Tata Kelola 75,1).

## Batasan — jujur

- Semua simulasi adalah **model dengan data contoh dan asumsi transparan**,
  bukan bukti teknologi nyata bisa dibuat dan bukan data kota/negara nyata.
- Menjalankan simulasi butuh waktu beberapa detik dan me-regenerate file PNG
  di folder simulasi masing-masing — itu perilaku normal script aslinya.
- Server ini hanya berjalan saat client memanggilnya; tidak ada proses
  latar belakang, tidak ada jaringan, tidak ada auto-download.
