# Manual Book Tools PANRB

Petunjuk penggunaan Tools PANRB bagi Pengguna, dalam bentuk PDF.

| Berkas | Isi |
| --- | --- |
| `panduan.md` | Naskah manual. Satu `#` = satu bab; Tool ditulis sebagai `##` di bawah bab Kategorinya. |
| `manual-book-tools-panrb.pdf` | PDF siap dibagikan, dibuat dari `panduan.md`. |
| `buat_pdf.py` | Menyusun PDF (sampul, riwayat revisi, daftar isi, kepala dan kaki halaman). |
| `buat_contoh.py` | Membuat berkas contoh untuk tangkapan layar. Tidak ada dokumen dinas yang dipakai. |
| `ambil_tangkapan.py` | Mengambil tangkapan layar ke `static/img/panduan/` dengan Playwright. |

`tests/test_manual.py` gagal kalau ada Tool di `catalog.py` yang belum punya bagian di `panduan.md`, atau kalau ada gambar yang dirujuk tetapi tidak ada.

## Memperbarui PDF

Setelah mengubah `panduan.md`:

```bash
uv run --with reportlab python docs/manual/buat_pdf.py
```

Naikkan `versi` dan tambahkan satu baris `revisi` di frontmatter `panduan.md` setiap kali PDF dibagikan ulang.

## Mengambil ulang tangkapan layar

Dibutuhkan setelah tampilan Tool berubah.

1. Jalankan aplikasi di localhost dengan `DEV_LOGIN=true` (lihat README utama). Docker disarankan, karena image sudah berisi ffmpeg, Tesseract, dan rembg.
2. Buat berkas contoh di dalam kontainer, lalu salin ke `docs/manual/contoh/` (diabaikan git):

   ```bash
   docker cp docs/manual/buat_contoh.py <kontainer>:/tmp/buat_contoh.py
   docker exec <kontainer> python /tmp/buat_contoh.py
   docker cp <kontainer>:/tmp/contoh/. docs/manual/contoh/
   ```

3. Ambil tangkapan layar (butuh Google Chrome), semua atau sebagian:

   ```bash
   uv run --with playwright python docs/manual/ambil_tangkapan.py --url http://localhost:5002
   uv run --with playwright python docs/manual/ambil_tangkapan.py --url http://localhost:5002 --hanya pdf-merge,esign
   ```

   Nama dan email akun pengembang otomatis diganti "Nama Pegawai" pada gambar.

4. Susun ulang PDF.
