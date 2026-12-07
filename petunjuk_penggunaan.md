<!-- Repositori: jivimuz/G1_Pro_Trial_Stacker -->
# Google AI Pro Uji Coba Gratis Terpadu · Versi Ringkas

Satu pintu masuk, satu skrip penggerak, dua berkas pustaka, satu modul penagihan, satu adb. Sepenuhnya mandiri secara offline (frida-server diunduh otomatis jika tidak ada).
Telah teruji dan berhasil dijalankan pada MuMu (x86_64 / Android 15 / root) + akun wilayah JP: **Kasir Rp 0 → 18 Bulan Uji Coba Google AI Pro (5 TB)**.

---

## Prasyarat

| Item | Persyaratan |
|---|---|
| Sistem | Windows 10/11 + Python 3.10+ (centang opsi "Add python.exe to PATH" saat memasang) |
| Perangkat | MuMu / LDPlayer atau emulator lainnya, **Wajib ROOT, Wajib mengaktifkan ADB** |
| Perangkat | Sudah login akun Google, terpasang Play Store + Google One, dapat mengakses Google dengan normal |
| Akun | Sebaiknya tidak memiliki langganan Google One yang aktif (jika ada, uji coba baru mungkin ditolak atau ditimpa) |

> Perangkat tidak harus Android 12; Android 15 teruji berhasil berjalan.
> Jika emulator berjalan di mesin lain, gunakan `--serial IP:Port` untuk menentukan, contohnya `run.py --serial 192.168.31.1:5555`.

---

## Tiga Langkah Mudah

```
1) Klik dua kali  hanya_pemindaian.bat
   Melihat uji coba apa saja yang bisa didapat akun ini beserta durasinya. Tidak menghasilkan pesanan apa pun.

2) Klik dua kali  aktivasi_satu_klik.bat
   Membuat venv otomatis, memasang frida 16.5.9, menyambungkan perangkat, menjalankan frida-server, mendorong modul penagihan,
   memeriksa 19 SKU kandidat, menyaring uji coba dengan harga awal Rp 0, mengurutkannya berdasarkan durasi, dan memunculkan kasir sekaligus.

3) Konfirmasi manual di dalam emulator (kasir memiliki pencegahan tangkapan layar, layar akan menjadi hitam, ini normal):
   • Periksa "Tagihan hari ini" adalah 0 (JP¥0 / US$0.00)
   • Ketuk [Langganan]
   • Di halaman konfirmasi, ketuk [Langganan] sekali lagi
   • Selama 15 detik tulisan "Sedang memproses" jangan putus internet
```

Setelah berhasil, beranda Google One "Paket Saat Ini" akan berubah menjadi **Google AI Pro (5 TB)**, dan halaman paket tertulis "N bulan masa uji coba, ¥0/bulan".

---

## Apa yang Sebenarnya Dilakukannya

```
run.py
 ├─ tools\adb.exe            Menghubungkan perangkat (--serial, atau otomatis mencoba port 16384/7555/16416/16448/62001/21503)
 ├─ lib\perangkat_rencana_a.py Cek root, jalankan frida-server (jika tidak ada akan mengunduh versi 16.5.9 sesuai ABI), buka Play/One
 └─ lib\multibaris_ultra.py  Menyuntikkan lib\modules\modul_910.apk (Play Billing 9.1.0) ke dalam proses Google One
 └─ run.py              queryProductDetailsAsync memindai 19 SKU → Hanya menyisakan phases[0] dengan harga 0
                             → Mengurutkan berdasarkan durasi uji coba secara menaik → Memasukkan semuanya ke dalam sekali launchBillingFlow
```

Kriteria penentu (tertulis mati di dalam run.py):

- Uji coba = offer memiliki **dua** phase, `phases[0].micros == 0`; jika ditulis sebagai "satu phase" maka tidak ada satupun yang lolos penyaringan.
- Varian 15 bulan (`g1.2tb.ai.15months_eft`) akan gagal saat kasir dimunculkan, sehingga langsung disingkirkan.
- Memasukkan beberapa `ProductDetailsParams` ke dalam sekali `launchBillingFlow` diizinkan oleh Play, total harga 0, beberapa uji coba berlaku secara bersamaan.
- Setiap uji coba **memperbarui langganannya secara mandiri**, tanggal berakhir berbeda; batas hak mengambil durasi terpanjang.

---

## Kendala Umum

| Gejala | Penyebab / Penanganan |
|---|---|
| `Billing service unavailable on device` | Proses Play belum berjalan. Skrip akan mencoba membuka sekali; jika masih gagal, buka Play Store secara manual lalu jalankan ulang. |
| `等待 Frida 事件超时：ready` | Versi frida host tidak konsisten dengan `/data/local/tmp/frida-server-*` di perangkat. Paket ini mengunci versi 16.5.9, jangan mencampur dengan versi lain. |
| Tidak ada perangkat | Emulator belum mengaktifkan ADB / Tidak berada di mesin lokal. Gunakan `--serial IP:Port`, atau jalankan `adb connect` terlebih dahulu. |
| Banyak perangkat di satu mesin | Tentukan dengan `--serial`; jika tidak, mengambil perangkat pertama di `adb devices`. |
| Kasir menampilkan "serta N lainnya" | Tampilan dilipat, bukan item yang terlewat. |
| Setelah mengetuk langganan muncul "Langganan" lagi | Itu adalah halaman konfirmasi akhir, ketuk sekali lagi. |
| "Sedang memproses" → "Tidak terhubung ke internet" | Koneksi terputus saat transaksi, pesanan dibatalkan, harus mengulang dari awal. |
| `没有可用免费试用` | Uji coba akun ini sudah habis / Memiliki langganan aktif / Negara penagihan tidak didukung. |
| Layar menjadi hitam total dan tidak bisa ditangkap layarnya | Kasir memiliki `FLAG_SECURE`, normal; gunakan `adb shell uiautomator dump` untuk membaca struktur kontrol. |

---

## Manajemen Lanjutan

- Sebelum masa uji coba berakhir, langganan akan otomatis beralih ke harga normal (Mulai dari ¥2,900/bulan untuk wilayah JP), jika tidak ingin melanjutkan, silakan batalkan di **Play → Pembayaran dan Langganan → Langganan**.
- Membatalkan langganan ≠ langsung kehilangan hak istimewa, Anda tetap dapat menggunakannya hingga tanggal berakhir paket tersebut.
- Jika ingin menambahkan paket baru yang lain, tunggu hingga paket lama habis atau dibatalkan, lalu jalankan `hanya_pemindaian.bat` untuk melihat sisa penawaran yang ada.

---

## Struktur Direktori

```
G1ProTrial\
  aktivasi_satu_klik.bat    Pintu masuk utama (buat venv + pasang frida + jalankan run.py)
  hanya_pemindaian.bat      Hanya melihat uji coba yang tersedia
  run.py               Satu-satunya skrip penggerak
  petunjuk_penggunaan.md
  panduan_prompt.md         Prompt yang digunakan untuk menjalankan alat ini (untuk model)
  lib\
    multibaris_ultra.py     Jembatan penagihan Frida (Injeksi / Cek produk / Memunculkan kasir)
    perangkat_rencana_a.py  adb / root / frida-server / pemanggilan aplikasi
    modules\modul_910.apk   classes.dex dari Play Billing 9.1.0 (Wajib)
  tools\
    adb.exe, AdbWinApi.dll, AdbWinUsbApi.dll
```

`frida-server` tidak disertakan dalam paket (113 MB), saat pertama kali dijalankan akan mengunduh versi 16.5.9 secara otomatis sesuai ABI perangkat.
