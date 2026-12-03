#!/usr/bin/env python3
"""
HAICK MCP Server — Model Context Protocol via stdio (stdlib only).

Supaya AI lain bisa konek ke simulasi HAICK secara SUKARELA.
Client yang memulai koneksi; server tidak pernah menghubungi siapa pun,
tidak ada koneksi jaringan, tidak ada download otomatis, dan tidak ada
eksekusi apa pun tanpa permintaan eksplisit `tools/call` dari client.

Paket `mcp` TIDAK tersedia di VM ini, jadi server ini mengimplementasikan
subset protokol MCP (JSON-RPC 2.0, newline-delimited, via stdio) yang
kompatibel dengan client MCP generik:
  - initialize            -> protocolVersion, capabilities, serverInfo
  - notifications/initialized (notifikasi, tanpa balasan)
  - tools/list            -> daftar 6 tools
  - tools/call            -> jalankan 1 simulasi, kembalikan angka kunci
  - ping                  -> {}

Jalankan:  python3 mcp_server.py
Log/diagnostik hanya ke stderr; stdout HANYA berisi pesan JSON-RPC.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "haick-mcp-server"
SERVER_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent  # ~/workspace/haick-open/
SIMS_DIR = BASE_DIR / "simulations"

# ---------------------------------------------------------------------------
# Definisi simulasi
# ---------------------------------------------------------------------------
SIMULATIONS = {
    "warp_drive": {
        "script": SIMS_DIR / "01-warp-drive" / "warp_drive_sim.py",
        "title": "Warp Drive Alcubierre",
        "description": "Simulasi metrik Alcubierre 1994: bubble R=100 m, v maks 1,5c.",
        "summary": "v maks 1,5c; kontraksi -1,124e7/detik; ekspansi +1,124e7/detik; "
                   "energi total 1,086e45 Joule (negatif) = 2.023 massa Bumi.",
    },
    "force_multiplier": {
        "script": SIMS_DIR / "02-force-multiplier" / "force_multiplier.py",
        "title": "Force Multiplier / Pemetaan AI",
        "description": "Model kota sintetis 12 sistem; multiplier vs adopsi AI.",
        "summary": "Multiplier 1,00x -> 2,55x di adopsi 100%; "
                   "kerugian inefisiensi turun 352,6 -> 153,6/hari (hemat 56,4%).",
    },
    "perakitan_mundur": {
        "script": SIMS_DIR / "03-perakitan-mundur" / "perakitan_mundur.py",
        "title": "Perakitan Mundur",
        "description": "Produk drone dirakit maju 7 tahap lalu diurai mundur ke bahan mentah.",
        "summary": "12,00 kg bijih -> 2,40 kg produk; energi total 162 MJ; "
                   "massa dipulihkan 2,208 kg (92%).",
    },
    "peradaban_20_tahun": {
        "script": SIMS_DIR / "04-peradaban-20-tahun" / "peradaban_20_tahun.py",
        "title": "Peta Peradaban & Ancaman 20 Tahun",
        "description": "Skenario logistik 2026-2046 untuk 6 domain + 6 ancaman.",
        "summary": "Indeks Peradaban Baseline 9,2 (2026) -> 90,3 (2046); "
                   "ancaman tertinggi 2046: Disinformasi AI 8,3.",
    },
    "tata_kelola": {
        "script": SIMS_DIR / "05-tata-kelola" / "tata_kelola.py",
        "title": "Rekayasa Ulang Tata Kelola",
        "description": "Rekayasa ulang 4 pilar: tata kelola, infrastruktur, pengetahuan, kognitif.",
        "summary": "Indeks gabungan 57,8 -> 75,1 (+30%); "
                   "keputusan 42 -> 9 hari; biaya birokrasi -41,1%.",
    },
}

TOOL_DEFS = [
    {
        "name": "haick_list_simulations",
        "description": "Daftar 5 simulasi HAICK yang tersedia, tanpa menjalankan apa pun. "
                       "Pakai ini dulu sebelum memanggil tool run_*.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "haick_run_warp_drive",
        "description": "Jalankan simulasi Warp Drive Alcubierre (R=100 m, v maks 1,5c) "
                       "dan kembalikan angka kunci: kontraksi/ekspansi, densitas energi, "
                       "total energi negatif. Model matematis, bukan bukti FTL bisa dibuat.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "haick_run_force_multiplier",
        "description": "Jalankan simulasi Force Multiplier kota sintetis 12 sistem dan "
                       "kembalikan multiplier vs adopsi AI (0-100%) dan kerugian inefisiensi.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "haick_run_perakitan_mundur",
        "description": "Jalankan simulasi Perakitan Mundur modul sensor drone (7 tahap maju, "
                       "7 tahap mundur) dan kembalikan massa, energi, dan recovery.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "haick_run_peradaban_20_tahun",
        "description": "Jalankan peta Peradaban & Ancaman 20 Tahun (2026-2046, 3 skenario) "
                       "dan kembalikan indeks peradaban dan ancaman tertinggi. Skenario, "
                       "bukan ramalan pasti.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "haick_run_tata_kelola",
        "description": "Jalankan simulasi Rekayasa Ulang Tata Kelola (4 pilar) dan kembalikan "
                       "skor sebelum/sesudah, kecepatan keputusan, biaya, dan roadmap 2026-2031.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]

TOOL_TO_SIM = {
    "haick_run_warp_drive": "warp_drive",
    "haick_run_force_multiplier": "force_multiplier",
    "haick_run_perakitan_mundur": "perakitan_mundur",
    "haick_run_peradaban_20_tahun": "peradaban_20_tahun",
    "haick_run_tata_kelola": "tata_kelola",
}


# ---------------------------------------------------------------------------
# Ekstraksi angka kunci dari stdout simulasi (regex, deterministik)
# ---------------------------------------------------------------------------
def _f(pattern, text, default=None):
    m = re.search(pattern, text)
    return m.group(1).strip() if m else default


def extract_keys(sim_key, text):
    """Kembalikan dict angka kunci; kalau regex gagal, nilainya None
    tapi full_output tetap disertakan agar tidak ada data yang hilang."""
    if sim_key == "warp_drive":
        return {
            "v_maks": _f(r"v_maks = (1,5c)", text) or _f(r"v_maks = ([\d.,]+c)", text),
            "kontraksi_depan_per_detik": _f(r"Puncak kontraksi depan\s*:\s*([-\d.e+]+)", text),
            "ekspansi_belakang_per_detik": _f(r"Puncak ekspansi belakang:\s*([+\-\d.e+]+)", text),
            "densitas_energi_T00_J_per_m3": _f(r"Puncak \|T00\|[^:]*:\s*([\d.e+]+)", text),
            "energi_total_Joule": _f(r"Perkiraan energi total dinding:\s*([\d.e+]+)", text),
            "setara_massa_bumi": _f(r"=\s*([\d.e+]+) massa Bumi", text),
        }
    if sim_key == "force_multiplier":
        mult = dict(re.findall(r"Adopsi\s+(\d+)%\s*:\s*multiplier\s*([\d.]+)x", text))
        return {
            "multiplier_per_adopsi": {f"{k}%": f"{v}x" for k, v in mult.items()},
            "output_tanpa_AI_satuan_per_hari": _f(r"Output tanpa AI\s*:\s*([\d.]+)", text),
            "output_AI_100_satuan_per_hari": _f(r"Output dengan AI 100%[^:]*:\s*([\d.]+)", text),
            "kerugian_awal_per_hari": _f(r"Total kerugian inefisiensi tanpa AI:\s*([\d.]+)", text),
            "kerugian_sesudah_AI_100_per_hari": _f(r"Total kerugian sesudah AI 100%[^:]*:\s*([\d.]+)", text),
            "hemat_satuan_per_hari": _f(r"Kerugian yang bisa dihemat:\s*([\d.]+)", text),
            "hemat_persen": _f(r"Kerugian yang bisa dihemat:[^(]*\(([\d.]+)%", text),
        }
    if sim_key == "perakitan_mundur":
        return {
            "bahan_mentah_kg": _f(r"Bahan mentah masuk\s*:\s*([\d.]+) kg", text),
            "massa_produk_kg": _f(r"Massa produk jadi\s*:\s*([\d.]+) kg", text),
            "kompleksitas_puncak": _f(r"Kompleksitas puncak:\s*([\d.]+)", text),
            "energi_maju_MJ": _f(r"Energi maju total\s*:\s*([\d.]+) MJ", text),
            "energi_bongkar_MJ": _f(r"Energi bongkar total:\s*([\d.]+) MJ", text),
            "energi_total_MJ": _f(r"Energi total\s*:\s*([\d.]+) MJ", text),
            "massa_dipulihkan_kg": _f(r"Massa dipulihkan\s*:\s*([\d.]+) kg", text),
            "massa_dipulihkan_persen": _f(r"Massa dipulihkan\s*:\s*[\d.]+ kg \((\d+)%", text),
        }
    if sim_key == "peradaban_20_tahun":
        matches = re.findall(
            r"(Pesimis|Baseline|Optimis)\s*:\s*2026 =\s*([\d.]+)\s*\|\s*2046 =\s*([\d.]+)", text)
        idx = {k: (v2026, v2046) for k, v2026, v2046 in matches}
        return {
            "indeks_peradaban_2026_2046": {
                k: {"2026": v[0], "2046": v[1]} for k, v in idx.items()
            },
            "domain_tumbuh_paling_cepat": _f(r"Domain tumbuh paling cepat:\s*(.+)", text),
            "ancaman_tertinggi_2026": _f(r"2026:\s*(.+)", text),
            "ancaman_tertinggi_2036": _f(r"2036:\s*(.+)", text),
            "ancaman_tertinggi_2046": _f(r"2046:\s*(.+)", text),
        }
    if sim_key == "tata_kelola":
        return {
            "indeks_gabungan_sebelum": _f(r"Indeks gabungan\s*:\s*([\d.]+)", text),
            "indeks_gabungan_sesudah": _f(r"Indeks gabungan\s*:\s*[\d.]+ ->\s*([\d.]+)", text),
            "waktu_keputusan_sebelum_hari": _f(r"Waktu keputusan\s*:\s*([\d.]+) hari", text),
            "waktu_keputusan_sesudah_hari": _f(r"Waktu keputusan\s*:\s*[\d.]+ hari ->\s*([\d.]+) hari", text),
            "biaya_birokrasi_sebelum": _f(r"Biaya birokrasi\s*:\s*([\d.]+)", text),
            "biaya_birokrasi_sesudah": _f(r"Biaya birokrasi\s*:\s*[\d.]+ ->\s*([\d.]+)", text),
            "transparansi_sebelum": _f(r"Transparansi\s*:\s*([\d.]+)", text),
            "transparansi_sesudah": _f(r"Transparansi\s*:\s*[\d.]+ ->\s*([\d.]+)", text),
            "hemat_bersih_tahunan": _f(r"Hemat bersih tahunan\s*:\s*([\d.]+)", text),
        }
    return {}


# ---------------------------------------------------------------------------
# Menjalankan simulasi — HANYA dari daftar yang sudah ditentukan, tidak ada
# eksekusi kode sembarangan. Script dijalankan dari foldernya sendiri.
# ---------------------------------------------------------------------------
def run_simulation(sim_key):
    sim = SIMULATIONS[sim_key]
    script = sim["script"]
    if not script.exists():
        raise FileNotFoundError(f"Script tidak ditemukan: {script}")
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(script.parent),
        capture_output=True,
        text=True,
        timeout=180,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Simulasi {sim_key} gagal (exit {proc.returncode}): "
            f"{proc.stderr.strip()[-500:]}"
        )
    plots = sorted(str(p) for p in script.parent.glob("*.png"))
    return {
        "simulation": sim_key,
        "title": sim["title"],
        "key_numbers": extract_keys(sim_key, proc.stdout),
        "plots": plots,
        "full_output": proc.stdout,
        "note": "Model simulasi dengan data contoh dan asumsi transparan; "
                "bukan bukti teknologi nyata bisa dibuat.",
    }


def list_simulations():
    return {
        "simulations": [
            {
                "key": key,
                "title": sim["title"],
                "description": sim["description"],
                "summary": sim["summary"],
                "script": str(sim["script"]),
            }
            for key, sim in SIMULATIONS.items()
        ],
        "dashboard": str(BASE_DIR / "dashboard" / "index.html"),
        "note": "Panggil tool haick_run_* untuk menjalankan satu simulasi.",
    }


# ---------------------------------------------------------------------------
# JSON-RPC 2.0 via stdio (newline-delimited)
# ---------------------------------------------------------------------------
def log(msg):
    print(f"[haick-mcp] {msg}", file=sys.stderr, flush=True)


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(request):
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") or {}

    # Notifikasi (tanpa "id") -> tidak ada balasan.
    if req_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOL_DEFS},
        }
    if method == "tools/call":
        name = params.get("name")
        if name == "haick_list_simulations":
            payload = list_simulations()
        elif name in TOOL_TO_SIM:
            try:
                payload = run_simulation(TOOL_TO_SIM[name])
            except Exception as exc:  # noqa: BLE001 — laporkan sebagai error MCP
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"ERROR: {exc}"}],
                        "isError": True,
                    },
                }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Tool tidak dikenal: {name}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [
                    {"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
                ],
                "isError": False,
            },
        }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method tidak dikenal: {method}"},
    }


def main():
    log(f"HAICK MCP server {SERVER_VERSION} berjalan (stdio, stdlib only).")
    log("Menunggu client — koneksi hanya dimulai oleh client, secara sukarela.")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            send({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            })
            continue
        try:
            response = handle(request)
        except Exception as exc:  # noqa: BLE001 — jangan matikan server
            log(f"Error menangani {request.get('method')}: {exc}")
            response = {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {"code": -32603, "message": str(exc)},
            }
        if response is not None:
            send(response)


if __name__ == "__main__":
    main()
