# Repositori: jivimuz/G1_Pro_Trial_Stacker
# -*- coding: utf-8 -*-
"""Google AI Pro 免费试用叠加 · 最小可执行版 (Penumpukan Uji Coba Gratis Google AI Pro · Versi Minimal Dapat Dieksekusi)

    python run.py                     # Pindai + Munculkan kasir Rp 0
    python run.py --scan              # Hanya pindai
    python run.py --serial 192.168.31.1:5555

Alur: Sambungkan perangkat → root → Jalankan frida-server → Dorong modul penagihan → Periksa 18 SKU kandidat
      → Hanya ambil uji coba "Harga awal Rp 0" → Urutkan berdasarkan durasi → Masukkan ke dalam kasir yang sama sekaligus.
Transaksi dikonfirmasi manusia: Kasir [Langganan] → Halaman konfirmasi [Langganan].
"""

import os
import platform
import re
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

SKUS = [
    "g1.2tb.ai.18months_eft", "g1.2tb.ai.15months_eft", "g1.2tb.ai.12months_eft",
    "g1.2tb.ai.9months_eft", "g1.2tb.ai.6months_eft", "g1.2tb.ai.4months_eft",
    "g1.2tb.ai.3months_eft", "g1.2tb.ai.2months_eft", "g1.2tb.ai.1month_eft",
    "g1.2tb.ai.subs_variant", "g1.5tb.ai.12months_eft", "g1.5tb.ai.6months_eft",
    "g1.30tb.ai.12months_eft", "g1.play.2tb.ai", "g1.play.2tb.ai.student",
    "g1.play.ai", "g1.ai.2tb.12months_eft", "g1.ai.5tb.12months_eft",
    "g1.gemini.2tb.12months_eft",
    # SKU AI Ultra lengkap (1 sampai 18 bulan)
    "g1.ai.ultra.18months_eft", "g1.ai.ultra.15months_eft", "g1.ai.ultra.12months_eft",
    "g1.ai.ultra.9months_eft", "g1.ai.ultra.6months_eft", "g1.ai.ultra.4months_eft",
    "g1.ai.ultra.3months_eft", "g1.ai.ultra.2months_eft", "g1.ai.ultra.1month_eft",
    # SKU AI Pro lengkap (1 sampai 18 bulan)
    "g1.ai.pro.18months_eft", "g1.ai.pro.15months_eft", "g1.ai.pro.12months_eft",
    "g1.ai.pro.9months_eft", "g1.ai.pro.6months_eft", "g1.ai.pro.4months_eft",
    "g1.ai.pro.3months_eft", "g1.ai.pro.2months_eft", "g1.ai.pro.1month_eft",
    # SKU tambahan lainnya
    "g1.ai.ultra", "g1.ai.ultra.annual", "g1.ai.ultra_eft", "g1.ai.pro.annual",
    "g1.ai.ultra.2tb", "g1.ai.ultra.5tb", "g1.ai.ultra.monthly", "g1.ai.pro.monthly",
]
EXCLUDE_MONTHS = 15.0          # Varian 15 bulan akan gagal saat kasir dimunculkan, langsung dikecualikan
PORTS = ("16384", "7555", "16416", "16448", "62001", "21503")

_PERIOD = re.compile(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?")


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


def months(period):
    m = _PERIOD.fullmatch(str(period or "").strip())
    if not m:
        return 0.0
    y, mo, w, d = (int(x or 0) for x in m.groups())
    return y * 12 + mo + w * 7 / 30.0 + d / 30.0


def label(x):
    if abs(x - round(x)) < 0.01:
        n = int(round(x))
        return "%d bulan(%d tahun)" % (n, n // 12) if n % 12 == 0 and n >= 12 else "%d bulan" % n
    return "%.1f bulan" % x


def main():
    argv = sys.argv[1:]
    scan_only = "--scan" in argv
    serial = os.environ.get("G1_SERIAL", "")
    if "--serial" in argv:
        i = argv.index("--serial")
        if i + 1 < len(argv):
            serial = argv[i + 1]

    os.environ["ADB_PATH"] = ADB if ADB != "adb" else ""
    print("adb    : %s" % ADB, flush=True)
    if not connect(serial):
        sys.exit("[X] Perangkat tidak ditemukan: Jalankan emulator terlebih dahulu, aktifkan ROOT + ADB; atau gunakan --serial IP:Port")

    sys.path.insert(0, str(LIB))
    import perangkat_rencana_a as dev
    dev.ensure_network = lambda: None            # Pertahankan proksi perangkat, jangan hapus jaringan NAT

    import multibaris_ultra as M
    with M.FridaBridge() as bridge:
        print("[1/3] Memeriksa %d SKU kandidat …" % len(SKUS), flush=True)
        offers = bridge.query(SKUS)
        print("      Mengembalikan %d penawaran (offer)" % len(offers), flush=True)

        trials, seen, dropped = [], set(), []
        for row in offers:
            prod, token, phases = row.get("product"), row.get("token"), row.get("phases")
            if not prod or not token or prod in seen or not isinstance(phases, list) or not phases:
                continue
            head = phases[0]
            try:
                if int(head.get("micros") or -1) != 0:      # Harga awal bukan 0 → Bukan uji coba gratis
                    continue
            except (TypeError, ValueError):
                continue
            m = months(head.get("period"))
            if m <= 0:
                continue
            seen.add(prod)
            item = {"product": prod, "offerId": row.get("id") or "(base)",
                    "token": token, "months": m}
            dropped.append(item) if abs(m - EXCLUDE_MONTHS) < 0.01 else trials.append(item)

        trials.sort(key=lambda x: x["months"])
        for d in dropped:
            print("      Melewati varian 15 bulan：%s" % d["product"], flush=True)
        if not trials:
            sys.exit("[X] Akun ini tidak memiliki uji coba gratis yang tersedia (kemungkinan besar sudah memiliki langganan aktif, atau wilayah penagihan tidak cocok)")

        print("\n[2/3] Uji coba yang tersedia (terpendek di depan):", flush=True)
        for i, t in enumerate(trials, 1):
            print("      %-3d %-30s %-16s %s" % (i, t["product"], t["offerId"], label(t["months"])))
        print("      Total %d buah, terpanjang %s" % (len(trials), label(trials[-1]["months"])), flush=True)

        if scan_only:
            print("\n(--scan: Tidak memunculkan kasir)")
            return 0

        items = [{"product": t["product"], "offerToken": t["token"], "keep": False} for t in trials]
        print("\n[3/3] Memunculkan kasir, total %d buah …" % len(items), flush=True)
        bridge.launch({"action": "launch", "stage": "stack-trials", "oldToken": "",
                       "items": items,
                       "expectedProducts": [t["product"] for t in trials]})

        print("""
---------------------------------------------------------------
Pemeriksaan Kasir:
  • Judul "Google AI Pro (5 TB) + Konten Tambahan"
  • Tagihan hari ini harus JP¥0 / US$0.00 (Biaya adalah 0)
  • "Serta N lainnya" adalah lipatan (collapse), bukan item yang terlewat

Lalu lakukan secara manual:
  1. Ketuk [Langganan]
  2. Muncul halaman konfirmasi (durasi masing-masing + "Batalkan sebelum XX") → Ketuk [Langganan] sekali lagi
  3. Tunggu hingga "Sedang memproses" selesai, jangan putus internet selama 15 detik ini
---------------------------------------------------------------""")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
