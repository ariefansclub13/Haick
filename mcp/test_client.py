#!/usr/bin/env python3
"""
Test client MCP untuk HAICK — memanggil server via stdio.

Alur: initialize -> notifications/initialized -> tools/list
       -> tools/call haick_run_warp_drive
Lalu mencetak hasilnya dan memeriksa (assert):
  - 6 tools terdaftar dengan nama yang benar
  - tool warp drive mengembalikan angka kunci yang sama dengan
    hasil simulasi asli (energi total 1,086e45 Joule, v maks 1,5c)

Jalankan:  python3 test_client.py
Exit 0 = semua pemeriksaan lolos.
"""

import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "mcp_server.py"

EXPECTED_TOOLS = [
    "haick_list_simulations",
    "haick_run_warp_drive",
    "haick_run_force_multiplier",
    "haick_run_perakitan_mundur",
    "haick_run_peradaban_20_tahun",
    "haick_run_tata_kelola",
]


def main():
    proc = subprocess.Popen(
        [sys.executable, str(SERVER)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    def send(obj):
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()

    def recv():
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("Server menutup stdout tanpa balasan")
        return json.loads(line)

    try:
        # 1. initialize
        send({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "haick-test-client", "version": "1.0.0"},
            },
        })
        init = recv()
        print("initialize ->", init["result"]["serverInfo"])
        assert init["result"]["protocolVersion"] == "2024-11-05"

        # 2. notifikasi initialized (tanpa balasan)
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})

        # 3. tools/list
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools_resp = recv()
        names = [t["name"] for t in tools_resp["result"]["tools"]]
        print(f"tools/list -> {len(names)} tools: {names}")
        assert names == EXPECTED_TOOLS, f"Tools tidak sesuai: {names}"

        # 4. tools/call haick_run_warp_drive
        send({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "haick_run_warp_drive", "arguments": {}},
        })
        call_resp = recv()
        assert not call_resp["result"].get("isError"), call_resp
        payload = json.loads(call_resp["result"]["content"][0]["text"])
        print("tools/call haick_run_warp_drive -> key_numbers:")
        print(json.dumps(payload["key_numbers"], indent=2, ensure_ascii=False))

        # Angka kunci harus identik dengan hasil simulasi asli
        keys = payload["key_numbers"]
        assert keys["v_maks"] == "1.5c", keys  # sama persis seperti output simulasi asli
        assert keys["energi_total_Joule"] == "1.086e+45", keys
        assert keys["kontraksi_depan_per_detik"] == "-1.124e+07", keys
        assert keys["ekspansi_belakang_per_detik"] == "+1.124e+07", keys
        assert keys["setara_massa_bumi"] == "2.023e+03", keys
        assert payload["title"] == "Warp Drive Alcubierre"
        print("\nSEMUA PEMERIKSAAN LOLOS (exit 0)")
        return 0
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        err = proc.stderr.read()
        if err.strip():
            print("--- stderr server ---", file=sys.stderr)
            print(err, file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
