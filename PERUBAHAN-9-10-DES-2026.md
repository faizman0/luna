# Buka Luna dari HP di Wi-Fi yang sama — 10 Des 2026

Dua masalah berurutan, dua perbaikan. Setelah mengubah `app.py`, restart Luna
(`Ctrl+C`, lalu jalankan lagi seperti di bawah).

## Masalah 1: HP tidak bisa nyambung sama sekali (`luna/start.py`)

- Penyebab: `HOST` di-hardcode `"127.0.0.1"` (localhost saja), jadi Luna hanya
  bisa dibuka dari laptop itu sendiri, walau HP satu Wi-Fi.
- Perbaikan: `HOST` sekarang dibaca dari environment variable `LUNA_HOST`
  (default tetap `127.0.0.1` kalau tidak diisi):

```python
HOST = os.getenv("LUNA_HOST", "127.0.0.1").strip() or "127.0.0.1"
```

- Ditambah helper `_lan_ip()` (socket UDP, tidak mengirim traffic apa pun) dan,
  kalau `HOST == "0.0.0.0"`, startup mencetak alamat Wi-Fi-nya:
  `Also on this Wi-Fi: http://<LAN-IP>:9000 — open this on your phone.`
- Cara menjalankan:

```sh
LUNA_HOST=0.0.0.0 ./start.sh
```

- Lalu di HP (satu Wi-Fi dengan laptop), buka alamat yang muncul di terminal itu,
  contoh `http://192.168.1.5:9000`.
- `luna/__main__.py` sudah mendukung `LUNA_HOST` dari sebelumnya, tidak diubah.

## Masalah 2: "Invalid host header" di HP (`luna/app.py`)

- Penyebab: `TrustedHostMiddleware` dengan `allowed_hosts()` yang hanya berisi
  `localhost`, `127.0.0.1`, `[::1]`, plus `LUNA_ALLOWED_HOSTS`. Host header dari
  HP (`192.168.x.x`) tidak ada di daftar itu, jadi request ditolak.
- Perbaikan di `allowed_hosts()`: kalau `LUNA_HOST=0.0.0.0`, IP LAN mesin yang
  terdeteksi otomatis ditambahkan ke daftar (pakai helper `_lan_ip()` yang sama
  seperti di `start.py`). Daftar yang sama juga dipakai untuk mengizinkan Origin
  request POST dari HP, jadi tombol/Generate dari HP tetap jalan.
- Alternatif manual (tanpa perubahan code): jalankan dengan
  `LUNA_ALLOWED_HOSTS=192.168.x.x`, tapi IP bisa berubah tiap reconnect Wi-Fi.

## Catatan

- Laptop harus tetap nyala dan Luna tetap jalan selama dibuka dari HP.
- Saat pertama kali, macOS biasanya bertanya apakah Python boleh menerima koneksi
  masuk → pilih Allow (kalau Deny, HP tidak bisa nyambung).
- Hanya di Wi-Fi rumah yang dipercaya: Luna tidak ada login, siapa pun yang satu
  Wi-Fi bisa membukanya. Jangan dipakai di Wi-Fi umum/kafe.
- Kalau mau balik ke laptop saja, jalankan `./start.sh` biasa (tanpa `LUNA_HOST`).
