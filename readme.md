<h1 align="center">G1 Pro Trial Stacker</h1>

<p align="center">
  <b>Gabungkan semua uji coba gratis Google AI Pro yang masih tersedia di akun, langsung ke dalam satu kasir (checkout) secara bersamaan.</b><br>
  Alat minimalis untuk emulator Android: Sambungkan perangkat → Injeksi Play Billing → Pindai 19 SKU kandidat → Hanya ambil yang uji coba bulan pertama Rp 0 → Tarik halaman kasir sekaligus.<br>
  Hari ini bayar 0, durasi uji coba mengambil yang paling panjang.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/package-4.2_MB-1BA9F5" alt="Ukuran paket 4.2 MB">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/frida-16.5.9-00BFB3" alt="frida 16.5.9">
  <img src="https://img.shields.io/badge/Play_Billing-9.1.0-005571?logo=googleplay&logoColor=white" alt="Play Billing 9.1.0">
  <img src="https://img.shields.io/badge/device-MuMu_%7C_LDPlayer_%7C_BlueStacks-2496ED" alt="Emulator Android">
  <img src="https://img.shields.io/badge/license-local_research-343741" alt="Penelitian lokal saja">
</p>

<p align="center">
  <b>Bahasa Indonesia</b> · <a href="petunjuk_penggunaan.md">Petunjuk Penggunaan</a> · <a href="panduan_prompt.md">Panduan Prompt</a> · <a href="run.py">run.py</a>
</p>

<p align="center">
  <img src="assets/rencana-18-bulan.png" alt="Halaman Paket Google One: 18 bulan masa uji coba, Google AI Pro (5 TB), JP¥0/bulan" width="46%">
  <img src="assets/langganan_play.png" alt="Halaman Langganan Play" width="46%">
</p>

## Mengapa Menggunakannya

- **Satu pintu, tanpa konfigurasi.** Klik dua kali `aktivasi_satu_klik.bat`: membuat venv, memasang frida 16.5.9, menyambungkan emulator, menjalankan frida-server, mendorong modul penagihan, memindai SKU, memunculkan kasir, tanpa perlu memasukkan nomor seri.
- **Mandiri secara offline.** `tools\adb.exe` dan `lib\modules\modul_910.apk` sudah ada di dalam paket; `frida-server` tidak dibungkus di dalam (113 MB), saat pertama kali dijalankan akan diunduh otomatis sesuai ABI perangkat, memperkecil ukuran paket hingga 4.2 MB.
- **Logika penentuan tertulis di dalam kode, tidak perlu menebak.** Uji coba = offer memiliki dua phase dan `phases[0].micros == 0`; varian 15 bulan akan gagal saat ditarik, langsung disingkirkan; diurutkan menaik berdasarkan durasi ke dalam **satu kali** `launchBillingFlow`.
- **Pembayaran di tangan Anda.** Alat ini hanya bertugas memunculkan kasir dan mencocokkan nominal, dua ketukan terakhir pada tombol [Langganan] selamanya ditekan oleh manusia.

## Mulai Cepat

Membutuhkan Windows 10/11, Python 3.10+, emulator yang sudah mengaktifkan ROOT dan ADB, di dalam emulator sudah masuk (login) akun Google serta terpasang Play Store + Google One, dan dapat mengakses Google dengan normal.

```cmd
G1ProTrial\
  1) Klik dua kali  hanya_pemindaian.bat        Melihat uji coba apa saja yang bisa didapat akun ini beserta durasinya (tanpa membuat pesanan)
  2) Klik dua kali  aktivasi_satu_klik.bat      Pemindaian + memunculkan kasir Rp 0
  3) Di dalam emulator: Periksa tagihan hari ini 0 → Ketuk [Langganan] → Di halaman konfirmasi ketuk lagi [Langganan] → "Sedang memproses" selama 15 detik jangan putus internet
```

Jika ingin menggunakan baris perintah atau emulator di mesin lain:

```cmd
aktivasi_satu_klik.bat --serial 192.168.31.1:5555
.venv\Scripts\python.exe run.py --scan --serial 192.168.31.1:5555
```

Jika `--serial` tidak ditentukan, alat akan mencari adb melalui `ADB_PATH`/PATH, lalu mencoba port `16384 / 7555 / 16416 / 16448 / 62001 / 21503`.

Setelah berhasil, beranda Google One "Paket Saat Ini" akan berubah menjadi **Google AI Pro (5 TB)**, dan halaman paket tertulis "N bulan masa uji coba, ¥0/bulan".

## Apa yang Dilakukannya

<p align="center">
  <img src="assets/rencana-18-bulan.png" alt="Halaman paket uji coba 18 bulan" width="46%">
</p>

```
run.py
 ├─ tools\adb.exe            Menghubungkan perangkat (--serial, atau otomatis mendeteksi port)
 ├─ lib\perangkat_rencana_a.py Cek root → jalankan frida-server (jika kurang akan mengunduh ABI terkait) → Buka Play / Google One
 ├─ lib\multibaris_ultra.py  Menyuntikkan lib\modules\modul_910.apk ke dalam proses Google One,
 │                           menggunakan BillingClient untuk memeriksa produk & memunculkan kasir
 └─ run.py              queryProductDetailsAsync memindai 19 SKU
                             → Hanya menyisakan phases[0] dengan harga 0
                             → Menyingkirkan varian 15 bulan
                             → Urutkan menaik berdasarkan durasi, masukkan semua sekaligus ke launchBillingFlow
```

- Proses injeksi memilih Google One (`com.google.android.apps.subscriptions.red`), identitas penagihan ditentukan olehnya.
- Pembelian bundel beberapa uji coba diizinkan oleh Play sendiri: `BillingFlowParams.setProductDetailsParamsList()` menerima banyak entri dengan total harga 0.
- Setiap uji coba **memperbarui langganannya masing-masing secara independen**, tanggal berakhirnya berbeda; batas hak istimewa mengambil durasi yang paling panjang, bukan dijumlahkan.
- Kasir dilengkapi `FLAG_SECURE`, tangkapan layar akan menjadi hitam sepenuhnya, hal ini normal; untuk membaca isinya gunakan `adb shell uiautomator dump`.

## Fitur

- **Pemindaian baca-saja**: Menampilkan SKU, ID penawaran, dan durasi uji coba yang tersedia tanpa menghasilkan pesanan apa pun.
- **Tumpukan sekali klik**: Penyaringan + Pengurutan + Pemanggilan tunggal, judul kasir berbentuk seperti "Google AI Pro (5 TB) + Konten Tambahan".
- **Pemulihan lingkungan otomatis**: Pembuatan venv otomatis jika kurang, pemasangan frida otomatis, pengunduhan frida-server otomatis sesuai ABI lalu didorong ke perangkat, membuka Play Store otomatis jika belum berjalan.
- **Pemilihan perangkat**: Deteksi otomatis port lokal, atau tentukan emulator jaringan lokal menggunakan `--serial IP:Port`.
- **Ramah proksi**: Proses penyiapan perangkat bawaan tidak akan menghapus `http_proxy` (skrip asli menghapusnya, yang dalam mode NAT sama saja dengan memutuskan internet).

## Cakupan Dukungan

| Komponen | Dukungan |
|---|---|
| Sistem | Windows 10 / 11, Python 3.10+ |
| Perangkat | MuMu 12, LDPlayer 9, BlueStacks, dll., **Wajib ROOT + ADB**; teruji Android 15 dan Android 12 dapat berjalan |
| Host frida | Tetap versi 16.5.9 (terisolasi di venv), server sisi perangkat menggunakan versi yang sama |
| Modul penagihan | Play Billing 9.1.0 (`lib\modules\modul_910.apk`, didistribusikan bersama paket) |
| Akun | Akun yang dapat menemukan penawaran uji coba gratis; jika ada langganan Google One yang aktif, pesanan baru mungkin ditolak atau ditimpa |

<details>
<summary><b>Panduan Pemecahan Masalah</b></summary>

| Gejala | Penyebab / Penanganan |
|---|---|
| `Billing service unavailable on device` | Proses Play belum berjalan. Buka Play Store secara manual lalu jalankan kembali. |
| `等待 Frida 事件超时：ready` (Timeout menunggu event Frida: ready) | Versi frida host tidak konsisten dengan `frida-server` di perangkat; paket ini mengunci versi 16.5.9, jangan dicampur. |
| Tidak ada perangkat | Emulator tidak mengaktifkan ADB, atau tidak berada di mesin lokal; tambahkan `--serial IP:Port`. |
| `没有可用免费试用` (Tidak ada uji coba gratis yang tersedia) | Uji coba telah digunakan / Memiliki langganan aktif / Negara penagihan tidak ada dalam daftar dukungan. |
| Kasir menampilkan "serta N lainnya" | Tampilan dilipat, bukan item yang terlewat. |
| Setelah mengetuk langganan muncul "Langganan" lagi | Itu adalah halaman konfirmasi akhir, ketuk sekali lagi. |
| "Sedang memproses" → "Tidak terhubung ke internet" | Koneksi terputus saat detik transaksi, pesanan dibatalkan, harus mengulang dari awal. |
| Halaman paket masih kuota lama | Cache aplikasi One; hentikan paksa lalu buka kembali, atau tunggu beberapa menit. |

</details>

## Manajemen Lanjutan

- Setiap uji coba akan otomatis berubah menjadi harga normal saat masa berjalannya habis (Mulai dari ¥2,900/bulan untuk wilayah JP), jika tidak ingin melanjutkan, batalkan secara terpisah di **Play → Pembayaran dan Langganan → Langganan**.
- Membatalkan langganan ≠ langsung kehilangan hak istimewa, Anda tetap bisa menggunakannya hingga tanggal berakhir paket tersebut.
- Jika ingin menambahkan yang baru, tunggu hingga yang lama habis atau dibatalkan, lalu jalankan kembali `hanya_pemindaian.bat`.

## Dukungan

- Penggunaan & kendala: Baca [petunjuk_penggunaan.md](petunjuk_penggunaan.md) terlebih dahulu.
- Mengubah logika: Hanya ada satu skrip penggerak [run.py](run.py), lapisan jembatan ada di `lib\`, jangan ubah `modul_910.apk`.
- Prompt untuk model: [panduan_prompt.md](panduan_prompt.md).

## Pernyataan

Alat ini hanya melakukan satu hal: mengambil uji coba gratis yang **memang berhak didapat** oleh sebuah akun, lalu memasukkannya ke dalam kasir yang sama secara bersamaan. Alat ini tidak memalsukan pembayaran, tidak melewati harga, tidak mengubah nominal pesanan; jadi atau tidaknya transaksi dan berapa jumlah potongan harga sepenuhnya ditampilkan oleh kasir Play dan dikonfirmasi langsung oleh operator sendiri.

Harap gunakan hanya pada akun Anda sendiri dan metode pembayaran yang tersedia, serta perhatikan tanggal berakhir dan harga perpanjangan masing-masing uji coba. Kebijakan platform dapat berubah sewaktu-waktu, dan deskripsi dalam dokumen ini mengacu pada perilaku pengujian aktual pada waktu tertentu.

"Google", "Google One", "Google Play", dan "Google AI Pro" adalah merek dagang dari Google LLC. Proyek ini adalah alat independen, tidak berafiliasi dengan Google, serta tidak didukung atau disponsori oleh Google.

MIT License · 2026
