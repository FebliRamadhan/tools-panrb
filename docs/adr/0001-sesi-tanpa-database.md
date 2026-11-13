# 0001: Sesi tanpa database

Status: diterima (2026-11-12)

Catatan (2026-11-13): aturan "login SSO untuk semua Tool" kini punya pengecualian, Tool Publik. Lihat ADR 0002.

Catatan (2026-11-13): ada satu peran, Pengelola, yang ditentukan lewat daftar email di konfigurasi (`ADMIN_EMAILS`), tetap tanpa database. Pengelola hanya dapat membuka halaman Pemakaian, yang membaca berkas Catatan Pemakaian. Konsekuensi "tidak ada peran admin" dan "statistik diperoleh dengan mengolah log" di bawah tetap berlaku dalam arti itu: tidak ada tabel peran, dan halaman Pemakaian adalah pengolahan log yang dilakukan aplikasi. Mengganti Pengelola berarti mengubah konfigurasi dan menyalakan ulang aplikasi.

## Konteks

Tools PANRB mewajibkan login SSO untuk semua Tool. Aplikasi rujukan kami, linkhub, memakai SSO yang sama tetapi menyimpan setiap Pengguna ke database (tabel user, peran, penonaktifan per orang, audit log) dan menerbitkan token JWT sendiri.

Tools PANRB berbeda sifatnya: Tool tidak menyimpan apa pun milik Pengguna, semua Pengguna setara, dan aplikasi ini sebelumnya tidak punya penyimpanan sama sekali.

## Keputusan

Identitas Pengguna hanya hidup di cookie sesi bertanda tangan (nama, email, `sub`, batas waktu mutlak 8 jam). Tidak ada database, tidak ada tabel Pengguna, tidak ada token penyegaran.

Siapa yang boleh masuk ditentukan oleh dua hal di luar aplikasi: SSO, dan daftar domain email di konfigurasi. Catatan Pemakaian ditulis ke log, bukan ke tabel.

## Alternatif yang ditolak

- **Database Pengguna seperti linkhub.** Memberi laporan, peran, dan penonaktifan per orang, tetapi menambah database, migrasi, dan backup untuk aplikasi yang tidak punya data lain untuk disimpan.
- **Sesi di sisi server (Redis atau berkas).** Memungkinkan pencabutan sesi seketika, tetapi menambah komponen yang harus dijalankan dan dijaga.

## Konsekuensi

- Pemasangan tetap satu proses tanpa layanan pendukung.
- Sesi tidak bisa dicabut satu per satu dari sisi aplikasi. Mencabut akses seseorang dilakukan di SSO, dan berlaku paling lambat saat sesinya habis (8 jam). Mengganti `SECRET_KEY` mengeluarkan semua Pengguna sekaligus.
- Tidak ada peran admin. Kalau kelak dibutuhkan peran, penonaktifan per orang, atau laporan pemakaian di dalam aplikasi, keputusan ini harus ditinjau ulang dan database ditambahkan.
- Statistik pemakaian diperoleh dengan mengolah log, bukan dari kueri.
