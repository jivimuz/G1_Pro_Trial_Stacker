# Repositori: jivimuz/G1_Pro_Trial_Stacker
# -*- coding: utf-8 -*-
"""Claude Subscription / Trial Stacker · Skrip Penggerak Utama

    python run_claude.py                  # Pindai dan muat kasir langganan Claude
    python run_claude.py --scan           # Hanya pindai SKU Claude
"""

import os
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE / "tools"
LIB = HERE / "lib"
if platform.system() == "Darwin":
    ADB = "adb"
else:
    ADB = str(TOOLS / "adb.exe") if (TOOLS / "adb.exe").is_file() else "adb"

CLAUDE_SKUS = [
    "claude.pro.monthly", "claude.pro.annual", "claude.subscription",
    "com.anthropic.claude.pro", "com.anthropic.claude.monthly",
    "claude.ai.pro", "anthropic.claude.pro",
]
PORTS = ("16384", "7555", "16416", "16448", "62001", "21503")


def sh(*args, timeout=60):
    try:
        p = subprocess.run([ADB] + list(args), capture_output=True, timeout=timeout)
        return (p.stdout or b"").decode("utf-8", "ignore").strip()
    except Exception:
        return ""


def online():
    out = sh("devices")
    return [l.split("\t")[0].strip() for l in out.splitlines()[1:] if "\tdevice" in l]


def connect(serial):
    if serial:
        sh("connect", serial, timeout=15)
    if online():
        return True
    for port in PORTS:
        sh("connect", "127.0.0.1:%s" % port, timeout=10)
        if online():
            return True
    return bool(online())


def main():
    argv = sys.argv[1:]
    scan_only = "--scan" in argv
    serial = os.environ.get("CLAUDE_SERIAL", "")
    if "--serial" in argv:
        i = argv.index("--serial")
        if i + 1 < len(argv):
            serial = argv[i + 1]

    os.environ["ADB_PATH"] = ADB if ADB != "adb" else ""
    print("adb    : %s" % ADB, flush=True)
    if not connect(serial):
        sys.exit("[X] Perangkat tidak ditemukan: Nyalakan emulator, aktifkan ROOT + ADB; atau gunakan --serial IP:Port")

    sys.path.insert(0, str(LIB))
    import perangkat_claude as dev
    dev.ensure_network = lambda: None

    import multibaris_claude as MC
    with MC.ClaudeFridaBridge() as bridge:
        print("[1/2] Memindai SKU Claude (%d SKU) …" % len(CLAUDE_SKUS), flush=True)
        offers = bridge.query(CLAUDE_SKUS)
        print("      Mengembalikan %d penawaran Claude" % len(offers), flush=True)

        if not offers:
            print("[!] Tidak ada SKU Claude yang merespons dari Google Play Billing. Pastikan aplikasi Claude (com.anthropic.claude) terpasang dan akun memiliki akses penawaran.")
            if scan_only:
                return 0

        if scan_only:
            print("\n=== Hasil Pemindaian Claude SKU ===")
            for row in offers:
                print("  Product : %s" % row.get("product"))
                print("  Offer ID: %s" % row.get("id"))
                print("  Phases  : %s" % row.get("phases"))
            return 0

        items = [{"product": t["product"], "offerToken": t["token"]} for t in offers if t.get("token")]
        if not items:
            sys.exit("[X] Tidak ditemukan token penawaran yang valid untuk Claude.")

        print("\n[2/2] Memunculkan kasir pembayaran Claude …", flush=True)
        bridge.launch({"action": "launch", "stage": "claude-sub", "items": items})

        print("""
---------------------------------------------------------------
Kasir Claude (Google Play Billing):
  • Periksa detail langganan Claude Pro / Claude Sub
  • Konfirmasi pembayaran / uji coba di kasir Play Store
---------------------------------------------------------------""")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
