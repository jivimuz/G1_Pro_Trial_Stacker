<!-- Repositori: jivimuz/G1_Pro_Trial_Stacker -->
# G1_Pro_Trial_Stacker - Panduan & Instruksi Claude Code

Repositori ini adalah alat minimalis untuk menumpuk (stack) uji coba gratis Google AI Pro di Google One pada emulator Android (MuMu, LDPlayer, BlueStacks via ADB) dan iOS Simulator (StoreKit).

## Struktur Proyek

- `run.py` / `run_win.py` - Skrip penggerak utama untuk Android (menghubungkan adb, root, frida-server, injeksi Play Billing 9.1.0, dan memunculkan kasir).
- `run_ios.py` - Skrip penggerak untuk iOS Simulator (macOS + xcrun simctl + StoreKit).
- `run_mac.sh` - Skrip pembantu shell untuk macOS (Android).
- `run_win.bat` - Skrip pembantu batch untuk Windows (Android).
- `lib/` - Modul pustaka inti:
  - `multibaris_ultra.py` - Jembatan Frida & BillingClient (injeksi APK, kueri penawaran, peluncuran kasir).
  - `perangkat_rencana_a.py` - Pengelola adb, root, dan frida-server Android.
  - `perangkat_rencana_ios.py` - Pengelola iOS Simulator (`xcrun simctl`).
  - `multibaris_ios.py` - Jembatan StoreKit / Frida iOS.
- `tools/` - Berkas biner ADB bawaan.
- `assets/` - Tangkapan layar dokumentasi.

## Perintah Eksekusi

### Windows (Android Emulator)
```cmd
run_win.bat
```

### macOS (Android Emulator)
```bash
./run_mac.sh
```

### macOS (iOS Simulator)
```bash
python3 run_ios.py
```

---
*Dikembangkan dari repositori [jivimuz/G1_Pro_Trial_Stacker](https://github.com/jivimuz/G1_Pro_Trial_Stacker).*
