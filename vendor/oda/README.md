# ODA File Converter (opsional)

Folder ini untuk paket Linux ODA File Converter, agar Tool **CAD ke PDF/Gambar** bisa menerima berkas DWG di image Docker.

1. Unduh paket `.deb` untuk Linux x64 dari https://www.opendesign.com/guestfiles/oda_file_converter
2. Taruh berkasnya di folder ini (mis. `vendor/oda/ODAFileConverter_QT6_lnxX64_8.3dll_25.12.deb`).
3. Bangun ulang: `docker compose up -d --build`

Berkas `.deb` tidak di-commit (lihat `.gitignore`), karena lisensi ODA membatasi penyebaran ulang. Jangan push image yang berisi ODA ke registry publik.

Tanpa paket di sini, image tetap jadi: DXF diproses seperti biasa, DWG ditolak dengan pesan yang menjelaskan cara memasang ODA.
