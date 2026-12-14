// ====== EDIT FILE INI UNTUK MENGGANTI ISI UNDANGAN ======
window.CONFIG = {
  // Waktu acara (format ISO, zona waktu WITA = +08:00) dan lama acara untuk "Simpan ke kalender"
  eventISO: "2026-12-30T10:00:00+08:00",
  durationHours: 4,

  // URL Google Apps Script untuk RSVP (lihat README). Kosongkan kalau belum ada.
  rsvpUrl: "",

  // Gambar. Ganti path ke file kamu sendiri di folder assets/ (jpg/png/webp/svg).
  // Kosongkan "" untuk menyembunyikan (arch dan couple boleh kosong).
  images: {
    door: "assets/door.svg",    // gambar pintu utuh (2 daun), potret
    scene: "assets/scene.svg",  // adegan yang naik setelah pintu terbuka, potret 9:16
    arch: "assets/arch.svg",    // bingkai gerbang di atas, PNG transparan, lebar:tinggi sekitar 4:1
    couple: ""                  // foto mempelai di bagian Mempelai (opsional)
  },

  // Teks. Tanda \n = baris baru.
  t: {
    couple: "Widhya & Elita",
    dateText: "Rabu, 30 Desember 2026",
    timeText: "Pukul 10.00 WITA – selesai",
    groomFull: "Ida Bagus Widhyaadnyana, S.E., M.M.",
    groomParents: "Putra dari\nIda Pedanda Putra Pemayun\ndan Alm. Ida Ayu Putri Setiawati, S.Sos",
    brideFull: "Komang Elita Ananda",
    brideParents: "Putri dari\nWayan Widiada\ndan Tri Rahayu Ning Tiastuti",
    address: "Jl. Raya Buduk No.38, Buduk, Kec. Mengwi, Kabupaten Badung, Bali 80351",
    mapsUrl: "https://share.google/63j1pmf4rZbapmUO4",
    rsvpNote: "Mohon isi sebelum 25 Desember 2026.",
    bankName: "Bank (contoh)",
    bankNo: "0000 0000 00",
    bankOwner: "a.n. (nama pemilik rekening)"
  }
};
