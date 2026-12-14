# Undangan Pernikahan Widhya & Elita (paket Standard)

Website statis (HTML, CSS, JS), tanpa build. Pintu Bali terbuka, adegan pura naik, lalu halaman nama dan isi undangan:
mempelai, waktu dan tempat, hitung mundur, Maps, simpan ke kalender, RSVP, buku ucapan, amplop digital.

## Struktur
```
index.html          kerangka halaman
css/style.css       tampilan
js/config.js        SEMUA teks, tanggal, gambar, rekening (edit di sini)
js/app.js           logika (animasi, countdown, RSVP)
assets/             gambar: door.svg, scene.svg, arch.svg (ganti dengan milikmu)
apps-script/Code.gs penyimpan RSVP ke Google Sheets
tools/              pembuat link per tamu
vercel.json         agar /nama-tamu membuka undangan
```

## Mengganti gambar
1. Taruh file di `assets/` (jpg, png, webp, atau svg).
2. Ubah path di `js/config.js` bagian `images`.

| Slot | Isi | Saran ukuran |
|---|---|---|
| `door` | gambar pintu utuh (dua daun) tampak depan, dibelah dua otomatis | potret, 1080x1920 |
| `scene` | adegan pura yang naik setelah pintu terbuka | potret 9:16, 1080x1920 |
| `arch` | bingkai gerbang di atas, PNG/WebP transparan | lebar 1200, tinggi sekitar 300 |
| `couple` | foto mempelai (opsional, kosongkan untuk menyembunyikan) | lebar 800 |

Kompres gambar (di bawah 300 KB per file) supaya cepat dibuka di HP tamu. Pastikan lisensi gambar mengizinkan pemakaian komersial.
Untuk `scene`, usahakan bagian atas gambar agak lengang karena nama mempelai tampil di sana.

## Mengganti teks, tanggal, rekening
Semua di `js/config.js`. Tanggal acara: `eventISO`. Teks lain ada di bagian `t`. Kata-kata pembuka dan penutup (Om Swastyastu dll.) ada langsung di `index.html`.

## Link per tamu
Setelah dipasang di Vercel, `https://domainkamu.com/nadine` menampilkan "Nadine". Tanda hubung jadi spasi (`budi-santoso` jadi "Budi Santoso"). Cara lain: `?to=Nadine`.
Buat link massal:
```
python tools/buat-link-tamu.py https://domainkamu.com tools/tamu-contoh.txt
```
Hasilnya `tools/daftar-link.csv` (Nama, Link, Status kirim). Nama tamu di link hanya sapaan, bukan pembatas akses.

## RSVP dan buku ucapan ke Google Sheets
1. Buat Google Sheets baru (sebaiknya di akun klien). Baris 1: `Waktu | Nama | Status | Jumlah | Ucapan`.
2. Extensions > Apps Script, tempel isi `apps-script/Code.gs`, simpan.
3. Deploy > New deployment > Web app. Execute as: Me. Who has access: Anyone. Salin URL `/exec`.
4. Tempel URL itu ke `rsvpUrl` di `js/config.js`.
Setelah itu setiap RSVP menjadi baris baru, dan ucapan muncul di halaman untuk semua tamu. Tanpa `rsvpUrl`, data hanya tersimpan di browser tamu itu sendiri.
Kalau kode Apps Script diubah, buat deployment baru lagi (New version).

## Pasang online (GitHub + Vercel)
1. Upload folder ini ke repo GitHub baru.
2. Vercel > Add New Project > pilih repo > Deploy (tidak perlu pengaturan lain).
3. Domain sendiri: Vercel > Settings > Domains, lalu atur DNS sesuai petunjuk.
Uji lokal: `python -m http.server` lalu buka `http://localhost:8000/nadine`.

## Yang perlu dikonfirmasi ke klien
- Nama panggilan di cover ("Widhya & Elita") sekarang masih usulan.
- Pembagian orang tua mempelai (di brief label pria/wanita-nya tampak tertukar).
- Nomor rekening, batas RSVP, dan jam selesai acara.
