---
judul: Manual Book Tools PANRB
subjudul: Petunjuk Penggunaan bagi Pengguna
versi: "1.0"
tanggal: Desember 2026
revisi:
  - ["1.0", "Desember 2026", "Terbitan pertama"]
---

# Pendahuluan

## Tentang Tools PANRB

Tools PANRB adalah aplikasi web yang menghimpun 89 utilitas kerja sehari-hari bagi pegawai Kementerian Pendayagunaan Aparatur Negara dan Reformasi Birokrasi. Setiap utilitas disebut **Tool**, dan Tool dikelompokkan ke dalam 11 **Kategori** menurut jenis pekerjaannya: Konversi Dokumen, PDF, Spreadsheet, Gambar, Teks & Data, Kalkulator, QR & Barcode, Keamanan, Utilitas Pengembang, Arsip, serta Audio & Video.

Tools PANRB dapat dibuka melalui peramban (browser) pada komputer maupun ponsel, tanpa perlu memasang aplikasi tambahan.

## Siapa yang Dapat Menggunakan

| Pihak | Hak akses |
| --- | --- |
| **Pengguna**, yaitu pegawai yang telah masuk melalui SSO dengan akun berdomain @menpan.go.id | Seluruh Tool pada Beranda |
| **Pengunjung**, yaitu siapa pun yang belum masuk | Landing Page dan Tool **Verifikasi Esign** |

## Cara Membaca Manual Ini

Manual ini disusun sebagai berikut:

1. Bab 2 sampai Bab 5 menjelaskan hal-hal yang berlaku umum: cara masuk dan keluar, Beranda, alur umum pemakaian Tool, dan keamanan berkas.
2. Bab 6 sampai Bab 16 membahas Tool per Kategori. Tool yang paling sering digunakan dijelaskan **langkah demi langkah** disertai gambar. Tool lainnya dijelaskan dalam bentuk **kartu ringkas** yang memuat kegunaan, berkas masukan, opsi, dan hasilnya.
3. Bab 17 membahas Verifikasi Esign, termasuk arti setiap Hasil Verifikasi.
4. Bab 18 dan Bab 19 memuat tanya jawab, pemecahan masalah, dan kontak bantuan.

Penulisan dalam manual ini mengikuti ketentuan berikut:

- Nama tombol, pilihan, dan isian ditulis **tebal**, persis seperti yang tampil di layar. Sebagian label pada halaman Tool masih berbahasa Inggris. Label tersebut ditulis apa adanya, disertai penjelasan dalam bahasa Indonesia.
- Seluruh berkas pada gambar adalah berkas contoh yang dibuat khusus untuk manual ini dan tidak memuat data dinas.

# Masuk dan Keluar

## Membuka Tools PANRB

Buka alamat **https://tools.menpan.go.id** melalui peramban. Halaman pertama yang tampil adalah **Landing Page**.

![Landing Page Tools PANRB](../../static/img/panduan/umum-landing.png)

## Masuk dengan SSO

1. Pada Landing Page, klik tombol **Masuk dengan SSO**.
2. Pengguna diarahkan ke halaman SSO Kementerian PANRB. Masukkan akun dan kata sandi SSO.
3. Setelah berhasil, Pengguna diarahkan ke **Beranda**.

> Hanya akun berdomain **@menpan.go.id** yang dapat masuk. Akun dengan domain lain akan ditolak.

Apabila Pengguna membuka alamat sebuah Tool sebelum masuk, misalnya dari tautan yang dikirim rekan kerja, aplikasi akan meminta Pengguna masuk terlebih dahulu, lalu membuka Tool tersebut secara otomatis.

## Masa Berlaku Sesi

Sesi berlaku selama **8 jam** sejak Pengguna masuk. Setelah itu Pengguna perlu masuk kembali. Berkas yang sedang diproses saat sesi berakhir perlu diunggah ulang.

## Keluar

Klik tombol **Keluar** di pojok kanan atas. Tombol ini mengakhiri sesi Tools PANRB sekaligus sesi SSO, kemudian mengembalikan Pengguna ke Landing Page. Pengguna disarankan selalu keluar setelah selesai, terutama pada komputer bersama.

![Bagian kanan atas: tema, identitas Pengguna, dan tombol Keluar](../../static/img/panduan/umum-kepala.png)

# Mengenal Beranda

Beranda adalah halaman pertama setelah Pengguna masuk. Beranda menampilkan seluruh Tool, dikelompokkan per Kategori.

![Beranda](../../static/img/panduan/umum-beranda.png)

## Bagian-bagian Halaman

| Bagian | Keterangan |
| --- | --- |
| Menu samping | Daftar Kategori. Klik nama Kategori untuk menampilkan Tool di dalamnya. |
| Kotak pencarian | Mencari Tool berdasarkan nama atau kegunaannya. |
| Kartu Tool | Nama dan uraian singkat setiap Tool. Klik kartu untuk membuka Tool. |
| Tombol tema | Ikon bulan di kanan atas untuk beralih antara tampilan terang dan gelap. |
| Identitas Pengguna | Nama dan email akun yang sedang masuk. |

## Mencari Tool

1. Klik kotak pencarian, atau tekan tombol **/** pada papan ketik.
2. Ketik kata kunci, misalnya `kompres`, `gabung pdf`, atau `excel`. Pencarian mengenali kata dalam bahasa Indonesia maupun bahasa Inggris.
3. Beranda hanya menampilkan Tool yang cocok, beserta jumlahnya.

![Hasil pencarian dengan kata kunci "kompres"](../../static/img/panduan/umum-cari.png)

## Menu Samping

Menu samping tersedia di setiap halaman. Klik nama Kategori untuk membuka daftar Tool di dalamnya, lalu klik nama Tool. Untuk kembali ke Beranda, klik **Beranda** di bagian atas menu atau pada jejak lokasi (breadcrumb) di atas halaman.

![Menu samping dengan Kategori Konversi Dokumen terbuka](../../static/img/panduan/umum-sidebar.png)

# Alur Umum Pemakaian Tool

Sebagian besar Tool yang mengolah berkas memiliki tampilan dan alur yang sama.

![Tampilan umum halaman Tool](../../static/img/panduan/umum-tool.png)

## Langkah Umum

1. **Pilih berkas.** Seret berkas ke kotak bertuliskan **Seret berkas ke sini**, atau klik kotak tersebut untuk memilih berkas dari komputer. Format yang diterima tercantum di bawah kotak. Pada Tool yang menerima lebih dari satu berkas tertulis keterangan *(boleh lebih dari satu)*.
2. **Periksa daftar berkas.** Berkas yang dipilih tampil di bawah kotak, lengkap dengan ukurannya. Klik tanda **×** untuk membatalkan sebuah berkas, atau klik **Tambah berkas lagi** atau **Ganti berkas** untuk mengubah pilihan.
3. **Atur opsi.** Apabila Tool memiliki opsi, isian dan pilihannya tampil di bawah daftar berkas. Nilai bawaan umumnya sudah sesuai untuk keperluan sehari-hari.
4. **Proses.** Klik tombol **Proses**. Pada beberapa Tool tombol ini bernama lain, misalnya **Convert**, **Compress**, atau **Create ZIP**. Selama berkas diproses, tombol menampilkan tulisan **Memproses...**.
5. **Unduh hasil.** Setelah selesai, muncul kotak hijau bertuliskan **Berkas siap!** beserta tombol **Unduh** dan nama berkas hasilnya. Klik tombol tersebut untuk menyimpan hasil.

Tool yang menghasilkan teks, bukan berkas, menampilkan hasilnya di kotak **Hasil**. Klik **Salin** untuk menyalin teks tersebut.

## Apabila Proses Gagal

Apabila proses tidak berhasil, muncul kotak merah bertuliskan **Gagal.** disertai penyebabnya. Pesan penyebab dari sebagian Tool masih berbahasa Inggris. Contoh berikut muncul ketika kata sandi PDF yang dimasukkan salah.

![Contoh pesan gagal](../../static/img/panduan/pdf-unlock-gagal.png)

Perbaiki masukan sesuai pesan tersebut, lalu klik **Proses** kembali. Pesan-pesan yang sering muncul dijelaskan pada Bab 18.

## Batas Ukuran Berkas

Ukuran seluruh berkas dalam satu kali proses paling besar **100 MB**. Verifikasi Esign menerima satu berkas PDF paling besar **20 MB**.

## Tool yang Berjalan di Peramban

Tool pada Kategori Teks & Data, Kalkulator, sebagian Keamanan, dan Utilitas Pengembang tidak memerlukan unggahan berkas. Pengguna cukup mengetik atau menempelkan teks, dan hasilnya langsung tampil di halaman yang sama.

# Keamanan Berkas

Tools PANRB dirancang agar berkas dinas tidak tersimpan di server:

1. Berkas yang diunggah hanya diproses di memori atau di folder sementara, lalu langsung dibuang setelah hasilnya dikirim kepada Pengguna.
2. Tools PANRB tidak menyimpan salinan berkas maupun hasilnya. Hasil yang belum diunduh tidak dapat diambil kembali, sehingga berkas perlu diproses ulang.
3. Aplikasi mencatat **Catatan Pemakaian**, yaitu akun yang memakai Tool, nama Tool, dan waktu pemakaiannya. Catatan Pemakaian **tidak pernah** memuat nama berkas maupun isinya, dan disimpan paling lama satu tahun.
4. Pemakaian Verifikasi Esign oleh Pengunjung dicatat tanpa identitas, yaitu tanpa email dan tanpa alamat IP.
5. Tool yang berjalan di peramban (lihat Bab 4) memproses teks di komputer Pengguna sendiri, tanpa mengirimkannya ke server.

> Walaupun berkas tidak disimpan, Pengguna tetap wajib mematuhi ketentuan klasifikasi informasi yang berlaku di lingkungan Kementerian PANRB sebelum mengolah dokumen.

# Konversi Dokumen

Kategori ini berisi 10 Tool untuk mengubah format dokumen.

## Berkas ke PDF (langkah demi langkah)

Berkas ke PDF menggabungkan gambar, dokumen Word, dan berkas teks menjadi satu berkas PDF. Urutan halaman mengikuti urutan berkas pada daftar.

**Format masukan:** .jpg, .jpeg, .png, .bmp, .tiff, .webp, .txt, .docx

1. Buka **Konversi Dokumen › Berkas ke PDF**.

   ![Halaman Berkas ke PDF](../../static/img/panduan/convert-to-pdf-1.png)

2. Pilih satu atau beberapa berkas. Periksa urutannya pada daftar berkas.

   ![Tiga berkas dipilih: satu dokumen Word dan dua foto](../../static/img/panduan/convert-to-pdf-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh** untuk menyimpan PDF hasilnya.

   ![Hasil Berkas ke PDF siap diunduh](../../static/img/panduan/convert-to-pdf-3.png)

## PDF ke Word (langkah demi langkah)

PDF ke Word mengubah PDF menjadi dokumen Word (.docx) yang dapat disunting.

**Format masukan:** .pdf

1. Buka **Konversi Dokumen › PDF ke Word**.

   ![Halaman PDF ke Word](../../static/img/panduan/convert-pdf-to-word-1.png)

2. Pilih satu berkas PDF.

   ![Berkas PDF dipilih](../../static/img/panduan/convert-pdf-to-word-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![Dokumen Word siap diunduh](../../static/img/panduan/convert-pdf-to-word-3.png)

> Tata letak yang rumit, misalnya tabel bertumpuk atau kolom ganda, mungkin tidak sepenuhnya sama dengan aslinya. Periksa kembali hasilnya sebelum digunakan. PDF hasil pindai perlu diproses dengan **OCR PDF** terlebih dahulu.

## OCR PDF (langkah demi langkah)

OCR PDF membaca teks dari PDF hasil pindai (scan), sehingga PDF dapat dicari dan teksnya dapat disalin.

**Format masukan:** .pdf

1. Buka **Konversi Dokumen › OCR PDF**.

   ![Halaman OCR PDF](../../static/img/panduan/convert-ocr-pdf-1.png)

2. Pilih berkas PDF hasil pindai, lalu atur opsi:
   - **Output**: pilih **Searchable PDF (image + text layer)** untuk mendapatkan PDF yang tampilannya tetap sama tetapi teksnya dapat dicari, atau **Extracted text only** untuk mendapatkan teksnya saja.
   - **Language**: pilih bahasa dokumen. Untuk dokumen berbahasa Indonesia, pilih **Indonesian**.
   - **OCR Resolution (DPI)**: biarkan **200**. Naikkan menjadi 300 apabila hurufnya kecil atau hasilnya kurang tepat.

   ![Opsi OCR PDF untuk dokumen berbahasa Indonesia](../../static/img/panduan/convert-ocr-pdf-2.png)

3. Klik **Proses**. Proses ini dapat memakan waktu beberapa menit untuk dokumen yang tebal. Setelah selesai, klik tombol **Unduh**.

   ![PDF hasil OCR siap diunduh](../../static/img/panduan/convert-ocr-pdf-3.png)

## PDF ke Gambar

- **Kegunaan:** mengubah setiap halaman PDF menjadi gambar.
- **Masukan:** satu berkas .pdf.
- **Opsi:** **Image Format** (PNG atau JPG) dan **Resolution (DPI)**. Semakin tinggi nilai DPI, semakin tajam dan semakin besar ukuran gambarnya.
- **Hasil:** satu gambar apabila PDF hanya satu halaman, atau berkas ZIP berisi gambar setiap halaman.

## PDF ke Teks

- **Kegunaan:** mengambil seluruh teks dari PDF.
- **Masukan:** satu berkas .pdf.
- **Hasil:** teks pada kotak **Hasil** yang dapat disalin.
- **Catatan:** untuk PDF hasil pindai, gunakan **OCR PDF**.

## PDF ke Excel

- **Kegunaan:** mengambil tabel dari PDF menjadi berkas Excel (.xlsx).
- **Masukan:** satu berkas .pdf.
- **Opsi:** **Pages** (halaman yang diambil, kosongkan untuk semua halaman); **Extraction mode** (hanya tabel, tabel dengan cadangan baris teks, atau teks saja); **Sheet organization** (satu lembar per tabel, satu lembar per halaman, atau semua dalam satu lembar).
- **Hasil:** berkas .xlsx.
- **Catatan:** paling baik untuk tabel yang bergaris jelas. PDF hasil pindai perlu diproses dengan OCR PDF terlebih dahulu.

## HTML ke PDF

- **Kegunaan:** mengubah kode HTML menjadi PDF.
- **Masukan:** kode HTML yang ditempelkan pada kotak **HTML Content**.
- **Hasil:** berkas PDF, setelah tombol **Convert to PDF** diklik.

## Markdown ke PDF

- **Kegunaan:** mengubah teks berformat Markdown menjadi PDF yang rapi.
- **Masukan:** teks Markdown yang diketik pada halaman, atau berkas .md melalui tombol **Load .md file**.
- **Opsi:** **Page size** (A4, Letter, Legal, A5), **Base font size**, dan **File name**.
- **Hasil:** berkas PDF, setelah tombol **Convert to PDF** diklik.

## Markdown ke Word

- **Kegunaan:** mengubah teks Markdown menjadi dokumen Word (.docx).
- **Masukan:** teks Markdown atau berkas .md.
- **Opsi:** **File name**.
- **Hasil:** berkas .docx, setelah tombol **Convert to DOCX** diklik.

## CAD ke PDF/Gambar

- **Kegunaan:** mengubah gambar teknik menjadi PDF atau PNG.
- **Masukan:** satu berkas .dxf. Berkas .dwg belum didukung; simpan terlebih dahulu sebagai DXF dari aplikasi CAD.
- **Opsi:** **Output Format** (PDF atau PNG) dan **PNG Resolution (DPI)**.
- **Hasil:** berkas PDF atau PNG.

# PDF

Kategori ini berisi 11 Tool untuk mengolah berkas PDF. Verifikasi Esign dibahas tersendiri pada Bab 17.

## Gabung PDF (langkah demi langkah)

Gabung PDF menyatukan beberapa berkas PDF menjadi satu. Urutan isi berkas hasil mengikuti urutan berkas pada daftar.

**Format masukan:** .pdf, dua berkas atau lebih

1. Buka **PDF › Gabung PDF**.

   ![Halaman Gabung PDF](../../static/img/panduan/pdf-merge-1.png)

2. Pilih berkas-berkas PDF. Berkas dapat ditambahkan bertahap dengan **Tambah berkas lagi**. Apabila urutannya keliru, hapus berkas dengan tanda **×** lalu tambahkan kembali pada urutan yang benar.

   ![Tiga berkas PDF siap digabung](../../static/img/panduan/pdf-merge-2.png)

3. Klik **Proses**, lalu klik **Unduh merged.pdf**.

   ![PDF gabungan siap diunduh](../../static/img/panduan/pdf-merge-3.png)

## Pisah PDF (langkah demi langkah)

Pisah PDF memecah satu PDF menjadi beberapa berkas, per halaman atau per rentang halaman.

**Format masukan:** satu berkas .pdf

1. Buka **PDF › Pisah PDF**.

   ![Halaman Pisah PDF](../../static/img/panduan/pdf-split-1.png)

2. Pilih berkas PDF, lalu isi **Page ranges** dengan halaman yang ingin dipisahkan. Pisahkan setiap bagian dengan koma, misalnya `1-2, 5` untuk menghasilkan satu berkas berisi halaman 1–2 dan satu berkas berisi halaman 5. Kosongkan isian ini untuk memisahkan setiap halaman menjadi berkas tersendiri.

   ![Pengisian rentang halaman](../../static/img/panduan/pdf-split-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**. Apabila hasilnya lebih dari satu berkas, seluruhnya dikemas dalam satu berkas ZIP.

   ![Hasil Pisah PDF siap diunduh](../../static/img/panduan/pdf-split-3.png)

## Kompres PDF (langkah demi langkah)

Kompres PDF memperkecil ukuran berkas PDF, misalnya agar dapat dikirim melalui email atau diunggah ke aplikasi yang membatasi ukuran berkas.

**Format masukan:** satu berkas .pdf

1. Buka **PDF › Kompres PDF**.

   ![Halaman Kompres PDF](../../static/img/panduan/pdf-compress-1.png)

2. Pilih berkas PDF, lalu pilih **Compression Level**:
   - **Medium (good balance)**: seimbang antara ukuran dan mutu. Pilihan ini sesuai untuk sebagian besar keperluan.
   - **Maximum compression**: ukuran paling kecil, tetapi mutu gambar menurun.
   - **Minimal compression**: mutu paling terjaga, tetapi ukuran berkurang sedikit.

   ![Memilih tingkat kompresi](../../static/img/panduan/pdf-compress-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![PDF terkompres siap diunduh](../../static/img/panduan/pdf-compress-3.png)

> Kompresi paling efektif untuk PDF yang banyak memuat foto atau gambar. PDF yang hanya berisi teks biasanya sudah kecil, sehingga ukurannya tidak banyak berubah.

## Tanda Tangan PDF (langkah demi langkah)

Tanda Tangan PDF menempelkan **Gambar Tanda Tangan** (gambar paraf atau tanda tangan) ke halaman PDF.

> **Penting:** Gambar Tanda Tangan **bukan** Tanda Tangan Elektronik (TTE). Gambar tersebut hanya tampilan di halaman, tidak bersertifikat, dan tidak dapat diverifikasi. Dokumen yang memerlukan TTE harus ditandatangani melalui layanan TTE resmi.

**Format masukan:** satu berkas .pdf dan satu Gambar Tanda Tangan (.png atau .jpg)

1. Buka **PDF › Tanda Tangan PDF**.

   ![Halaman Tanda Tangan PDF](../../static/img/panduan/pdf-sign-1.png)

2. Pilih berkas PDF, lalu atur opsi:
   - **Signature image (PNG / JPG)**: pilih Gambar Tanda Tangan. Gunakan PNG berlatar transparan agar hasilnya menyatu dengan halaman. Gambar JPG berlatar putih akan tampak seperti tempelan.
   - **Pages to sign**: halaman yang ditandatangani, misalnya `6` atau `1, 3, 5-7`. Kosongkan untuk semua halaman.
   - **Position**: letak tanda tangan, misalnya **Bottom Right** (kanan bawah).
   - **Signature width (points)**, **Margin from edge (points)**, dan **Opacity (%)**: lebar gambar, jarak dari tepi halaman, dan tingkat ketebalan gambar.

   ![Pengaturan Tanda Tangan PDF](../../static/img/panduan/pdf-sign-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**. Buka hasilnya untuk memastikan letak tanda tangan sudah tepat. Apabila belum tepat, ubah posisi atau margin lalu proses kembali.

   ![PDF bertanda tangan siap diunduh](../../static/img/panduan/pdf-sign-3.png)

## Kunci PDF (langkah demi langkah)

Kunci PDF memasang kata sandi pada PDF, sehingga berkas hanya dapat dibuka oleh orang yang mengetahui kata sandinya.

**Format masukan:** satu berkas .pdf

1. Buka **PDF › Kunci PDF**.

   ![Halaman Kunci PDF](../../static/img/panduan/pdf-protect-1.png)

2. Pilih berkas PDF, lalu isi:
   - **User Password (to open)**: kata sandi untuk membuka berkas.
   - **Owner Password (optional, for editing)**: kata sandi untuk mengubah izin berkas. Kosongkan untuk memakai kata sandi yang sama.

   ![Pengisian kata sandi](../../static/img/panduan/pdf-protect-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![PDF terkunci siap diunduh](../../static/img/panduan/pdf-protect-3.png)

> Catat kata sandi di tempat yang aman. Tools PANRB tidak menyimpan kata sandi tersebut dan tidak dapat memulihkannya. Sampaikan kata sandi kepada penerima melalui saluran yang berbeda dari saluran pengiriman berkas.

## Buka Kunci PDF (langkah demi langkah)

Buka Kunci PDF menghapus kata sandi dari PDF yang kata sandinya **sudah diketahui**. Tool ini tidak dapat membobol PDF yang kata sandinya tidak diketahui.

**Format masukan:** satu berkas .pdf berkata sandi

1. Buka **PDF › Buka Kunci PDF**.

   ![Halaman Buka Kunci PDF](../../static/img/panduan/pdf-unlock-1.png)

2. Pilih berkas PDF, lalu isi **PDF Password** dengan kata sandi berkas tersebut.

   ![Pengisian kata sandi PDF](../../static/img/panduan/pdf-unlock-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**. Apabila kata sandi salah, muncul pesan **Gagal. Incorrect password.**

   ![PDF tanpa kata sandi siap diunduh](../../static/img/panduan/pdf-unlock-3.png)

## Putar PDF

- **Kegunaan:** memutar halaman PDF.
- **Masukan:** satu berkas .pdf.
- **Opsi:** **Rotation Angle** (90° searah jarum jam, 180°, atau 90° berlawanan arah jarum jam) dan **Pages to rotate** (kosongkan untuk semua halaman).
- **Hasil:** berkas PDF.

## Ubah Ukuran PDF

- **Kegunaan:** mengubah ukuran halaman PDF.
- **Masukan:** satu berkas .pdf.
- **Opsi:** **Resize Mode**, yaitu **Scale by percentage** dengan isian **Scale (%)**, atau **Standard paper size** dengan pilihan **Paper Size** (A4, Letter, A3, A5, Legal).
- **Hasil:** berkas PDF.

## Nomor Halaman

- **Kegunaan:** menambahkan nomor halaman ke PDF.
- **Masukan:** satu berkas .pdf.
- **Opsi:** **Position** (letak nomor), **Start number** (nomor awal), dan **Font size** (ukuran huruf).
- **Hasil:** berkas PDF.

## Ambil Gambar

- **Kegunaan:** mengambil semua gambar yang terdapat di dalam PDF.
- **Masukan:** satu berkas .pdf.
- **Hasil:** berkas ZIP berisi gambar-gambar tersebut.

# Spreadsheet

Kategori ini berisi 7 Tool untuk mengolah berkas Excel dan CSV.

## Excel ke PDF (langkah demi langkah)

Excel ke PDF mengubah buku kerja Excel menjadi PDF, dengan satu bagian untuk setiap lembar kerja.

**Format masukan:** .xlsx, .xlsm, .xls

1. Buka **Spreadsheet › Excel ke PDF**.

   ![Halaman Excel ke PDF](../../static/img/panduan/sheet-excel-to-pdf-1.png)

2. Pilih berkas Excel, lalu atur opsi:
   - **Page Size**: ukuran kertas. Pilih **A3 (wide tables)** untuk tabel yang sangat lebar.
   - **Orientation**: **Landscape** (mendatar) atau **Portrait** (tegak).
   - **Font Size**: ukuran huruf. Perkecil apabila kolom terpotong.

   ![Pengaturan Excel ke PDF](../../static/img/panduan/sheet-excel-to-pdf-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![PDF hasil Excel siap diunduh](../../static/img/panduan/sheet-excel-to-pdf-3.png)

## Gabung Buku Kerja (langkah demi langkah)

Gabung Buku Kerja menyatukan beberapa berkas Excel menjadi satu buku kerja. Setiap lembar kerja dari berkas asal menjadi lembar kerja tersendiri pada berkas hasil.

**Format masukan:** .xlsx, .xlsm, .xls, dua berkas atau lebih

1. Buka **Spreadsheet › Gabung Buku Kerja**.

   ![Halaman Gabung Buku Kerja](../../static/img/panduan/sheet-merge-1.png)

2. Pilih berkas-berkas Excel. Centang **Prefix each sheet with its source filename** agar nama setiap lembar diawali nama berkas asalnya. Opsi ini disarankan apabila berkas-berkas memiliki nama lembar yang sama, misalnya "Ringkasan".

   ![Dua berkas Excel dengan opsi awalan nama berkas](../../static/img/panduan/sheet-merge-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![Buku kerja gabungan siap diunduh](../../static/img/panduan/sheet-merge-3.png)

## Excel ke CSV/JSON

- **Kegunaan:** mengekspor lembar kerja Excel menjadi CSV atau JSON.
- **Masukan:** satu berkas .xlsx, .xlsm, atau .xls.
- **Opsi:** **Output Format** (CSV, JSON berupa daftar objek dengan baris pertama sebagai kunci, atau JSON berupa daftar larik) dan **Sheet name** (kosongkan untuk semua lembar).
- **Hasil:** berkas CSV atau JSON. Apabila lembarnya lebih dari satu, hasilnya dikemas dalam ZIP.

## CSV/JSON ke Excel

- **Kegunaan:** menyusun berkas Excel dari CSV atau JSON.
- **Masukan:** satu atau beberapa berkas .csv atau .json. Setiap berkas menjadi satu lembar kerja.
- **Opsi:** **Bold and shade the header row** untuk menebalkan dan mewarnai baris judul.
- **Hasil:** berkas .xlsx.

## Pisah Lembar Kerja

- **Kegunaan:** mengekspor setiap lembar kerja menjadi berkas Excel tersendiri.
- **Masukan:** satu berkas .xlsx, .xlsm, atau .xls.
- **Hasil:** berkas ZIP berisi satu berkas .xlsx untuk setiap lembar.

## Info & Pratinjau Excel

- **Kegunaan:** melihat daftar lembar kerja, jumlah baris, dan pratinjau isinya tanpa membuka Excel.
- **Masukan:** satu berkas .xlsx, .xlsm, atau .xls.
- **Opsi:** **Preview rows per sheet** (jumlah baris yang ditampilkan per lembar).
- **Hasil:** ringkasan pada kotak **Hasil**.

## Perangkat CSV

- **Kegunaan:** menyaring, mengurutkan, dan menghapus baris ganda pada berkas CSV. Urutan pengerjaannya adalah saring, hapus duplikat, lalu urutkan.
- **Masukan:** satu berkas .csv, .tsv, atau .txt.
- **Opsi:** **Header row** (baris pertama sebagai judul kolom); **Delimiter** (pemisah kolom, atau **Auto-detect**); **Filter** dengan operator `=`, `!=`, `contains`, `startswith`, `endswith`, `>`, `>=`, `<`, `<=`, `empty`, dan `notempty` (contoh: `status = Selesai`); **Sort by** dan **Sort direction** (kolom dan arah pengurutan); **Remove duplicates** (menghapus baris ganda berdasarkan seluruh baris atau kolom tertentu).
- **Hasil:** berkas CSV.

# Gambar

Kategori ini berisi 14 Tool untuk mengolah gambar.

## Kompres Gambar (langkah demi langkah)

Kompres Gambar memperkecil ukuran berkas foto atau gambar.

**Format masukan:** .jpg, .jpeg, .png, .bmp, .tiff, .webp

1. Buka **Gambar › Kompres Gambar**.

   ![Halaman Kompres Gambar](../../static/img/panduan/image-compress-1.png)

2. Pilih berkas gambar, lalu geser **Quality**. Nilai 60–75% umumnya sudah cukup untuk dokumen dan surat elektronik. Semakin kecil nilainya, semakin kecil berkasnya, tetapi mutu gambar juga menurun.

   ![Mengatur mutu kompresi](../../static/img/panduan/image-compress-2.png)

3. Klik **Proses**. Pratinjau hasil tampil di bawah tombol **Unduh**. Klik tombol tersebut untuk menyimpan hasilnya.

   ![Gambar terkompres beserta pratinjaunya](../../static/img/panduan/image-compress-3.png)

## Ubah Ukuran Gambar (langkah demi langkah)

Ubah Ukuran Gambar mengubah dimensi gambar, misalnya untuk memenuhi ketentuan unggahan pas foto atau dokumentasi kegiatan.

**Format masukan:** .jpg, .jpeg, .png, .bmp, .tiff, .webp

1. Buka **Gambar › Ubah Ukuran Gambar**.

   ![Halaman Ubah Ukuran Gambar](../../static/img/panduan/image-resize-1.png)

2. Pilih berkas gambar, lalu pilih **Resize Mode**:
   - **By Percentage**: isi **Scale (%)**, misalnya 50 untuk setengah ukuran semula.
   - **By Dimensions**: isi **Width (px)** dan/atau **Height (px)**. Biarkan **Maintain aspect ratio** tercentang agar gambar tidak gepeng; cukup isi salah satu ukuran.

   ![Mengubah lebar gambar menjadi 1280 piksel](../../static/img/panduan/image-resize-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh**.

   ![Gambar hasil perubahan ukuran](../../static/img/panduan/image-resize-3.png)

## Hapus Latar (langkah demi langkah)

Hapus Latar menghapus latar belakang gambar, misalnya untuk pas foto atau logo, dan menghasilkan PNG berlatar transparan.

**Format masukan:** .jpg, .jpeg, .png, .bmp, .tiff, .webp

1. Buka **Gambar › Hapus Latar**.

   ![Halaman Hapus Latar](../../static/img/panduan/image-remove-bg-1.png)

2. Pilih berkas gambar. Tool ini tidak memiliki opsi.

   ![Berkas gambar dipilih](../../static/img/panduan/image-remove-bg-2.png)

3. Klik **Proses**, lalu klik tombol **Unduh** untuk menyimpan PNG hasilnya.

> Hasil terbaik diperoleh dari gambar dengan objek yang jelas dan latar yang kontras. Proses ini lebih lama daripada Tool gambar lainnya.

## Ubah Format

- **Kegunaan:** mengubah gambar ke format lain.
- **Masukan:** satu berkas gambar.
- **Opsi:** **Convert to** (PNG, JPG, WebP, BMP, atau TIFF).
- **Hasil:** gambar dalam format yang dipilih.

## Potong Gambar

- **Kegunaan:** memotong gambar.
- **Masukan:** satu berkas gambar.
- **Opsi:** **Crop Mode**, yaitu **Aspect Ratio (center crop)** untuk memotong bagian tengah sesuai perbandingan (1:1, 4:3, 3:2, 16:9, 9:16), atau **Custom Coordinates** dengan isian **Left**, **Top**, **Right**, dan **Bottom** dalam piksel.
- **Hasil:** gambar terpotong.

## Putar / Balik

- **Kegunaan:** memutar atau membalik gambar.
- **Masukan:** satu berkas gambar.
- **Opsi:** **Action** (putar 90° searah atau berlawanan arah jarum jam, putar 180°, balik mendatar, atau balik tegak).
- **Hasil:** gambar hasil pemutaran.

## Tambah Watermark

- **Kegunaan:** menambahkan tulisan tanda air (watermark) ke gambar, misalnya "DRAFT" atau "UNTUK KALANGAN SENDIRI".
- **Masukan:** satu berkas gambar.
- **Opsi:** **Watermark Text**, **Position** (termasuk **Tiled (repeated)** untuk mengulang tulisan di seluruh gambar), **Opacity**, dan **Font Size**.
- **Hasil:** gambar bertanda air.

## Penampil EXIF

- **Kegunaan:** melihat atau menghapus metadata gambar, misalnya merek kamera, waktu pengambilan, dan lokasi GPS.
- **Masukan:** satu berkas gambar.
- **Opsi:** **Action**, yaitu **View EXIF data** (lihat) atau **Strip EXIF data** (hapus).
- **Hasil:** daftar metadata pada kotak **Hasil**, atau gambar tanpa metadata.
- **Catatan:** hapus metadata sebelum membagikan foto ke publik agar informasi lokasi tidak ikut tersebar.

## Pembuat Favicon

- **Kegunaan:** membuat ikon situs web (.ico) dari gambar.
- **Masukan:** satu berkas gambar, sebaiknya berbentuk persegi.
- **Opsi:** **Sizes to include** (ukuran ikon yang disertakan).
- **Hasil:** berkas favicon.ico, setelah tombol **Generate Favicon** diklik.

## Gambar ke Teks

- **Kegunaan:** mengambil teks dari gambar (OCR), misalnya dari foto dokumen atau tangkapan layar.
- **Masukan:** satu berkas gambar.
- **Hasil:** teks pada kotak **Hasil**.

## WebP/GIF Animasi

- **Kegunaan:** mengubah gambar bergerak antara format WebP dan GIF.
- **Masukan:** satu berkas .gif atau .webp.
- **Opsi:** **Output Format**, **WebP Quality**, **Override FPS** (0 berarti mengikuti aslinya), dan **Lossless**.
- **Hasil:** berkas WebP atau GIF.

## Palet Warna

- **Kegunaan:** mengambil daftar warna utama dari sebuah gambar, misalnya untuk menyelaraskan warna bahan presentasi dengan logo.
- **Masukan:** satu berkas gambar.
- **Opsi:** **Number of colors** dan **Method**.
- **Hasil:** daftar kode warna pada kotak **Hasil**.

## SVG ke PNG

- **Kegunaan:** mengubah gambar vektor SVG menjadi PNG.
- **Masukan:** satu berkas .svg.
- **Opsi:** **Output width** (0 berarti ukuran asli) dan **Background** (transparan atau putih).
- **Hasil:** berkas PNG.

## Optimasi SVG

- **Kegunaan:** memperkecil berkas SVG dengan membuang komentar, metadata, dan spasi berlebih.
- **Masukan:** satu berkas .svg.
- **Opsi:** **Comments**, **Metadata**, **Whitespace**, dan **Max decimal places for numbers**.
- **Hasil:** berkas SVG yang lebih kecil.

# Teks & Data

Kategori ini berisi 12 Tool untuk mengolah teks dan data. Seluruhnya berjalan di peramban: Pengguna cukup mengetik atau menempelkan teks, dan hasilnya langsung tampil.

## Bandingkan Teks (langkah demi langkah)

Bandingkan Teks menampilkan perbedaan antara dua versi teks, misalnya draf naskah sebelum dan sesudah perbaikan.

1. Buka **Teks & Data › Bandingkan Teks**.

   ![Halaman Bandingkan Teks](../../static/img/panduan/text-diff-1.png)

2. Tempelkan teks versi lama pada kotak **Original** dan teks versi baru pada kotak **Modified**, lalu klik **Compare**.
3. Perbedaan tampil di bawah tombol. Baris berlatar **merah** bertanda **-** adalah baris yang dihapus atau diubah dari versi lama. Baris berlatar **hijau** bertanda **+** adalah baris baru atau hasil perubahan. Jumlah penambahan (*additions*) dan penghapusan (*deletions*) tercantum di atasnya.

   ![Hasil perbandingan dua versi teks](../../static/img/panduan/text-diff-2.png)

## JSON Formatter

- **Kegunaan:** merapikan dan memeriksa keabsahan teks JSON.
- **Cara pakai:** tempelkan JSON pada kotak **Input**, lalu klik **Format** untuk merapikan atau **Minify** untuk memadatkan. Salin hasil dengan **Copy**.

## CSV / JSON

- **Kegunaan:** mengubah data CSV menjadi JSON, atau sebaliknya.
- **Cara pakai:** pilih arah **CSV → JSON** atau **JSON → CSV**, tempelkan data, lalu klik **Convert**.

## Base64

- **Kegunaan:** mengubah teks ke bentuk Base64 (**Encode →**) atau mengembalikannya (**← Decode**).

## URL Encode

- **Kegunaan:** mengubah teks menjadi bentuk yang aman untuk alamat web (**Encode →**), atau mengembalikannya (**← Decode**).

## Penghitung Kata

- **Kegunaan:** menghitung jumlah kata, karakter (dengan dan tanpa spasi), kalimat, dan paragraf, serta perkiraan waktu baca.
- **Cara pakai:** ketik atau tempelkan teks; hitungan langsung diperbarui. Tool ini berguna untuk memeriksa batas jumlah kata pada abstrak atau ringkasan.

## Pratinjau Markdown

- **Kegunaan:** melihat tampilan teks Markdown. Hasilnya dapat disalin sebagai HTML dengan **Copy HTML**.

## Ubah Huruf Besar/Kecil

- **Kegunaan:** mengubah gaya huruf teks.
- **Cara pakai:** tempelkan teks, lalu klik gaya yang diinginkan, misalnya **UPPERCASE** (huruf kapital semua), **lowercase** (huruf kecil semua), **Title Case** (huruf awal setiap kata kapital), atau **Sentence case** (huruf awal kalimat kapital).

## Penguji Regex

- **Kegunaan:** menguji pola pencarian teks (regular expression). Tool ini ditujukan bagi Pengguna yang telah memahami regex.

## Pembuat Slug

- **Kegunaan:** mengubah judul menjadi bentuk yang ramah alamat web, misalnya `Rapat Koordinasi 2026` menjadi `rapat-koordinasi-2026`.
- **Opsi:** **Separator**, yaitu tanda hubung (-) atau garis bawah (_).

## JSON / YAML

- **Kegunaan:** mengubah data JSON menjadi YAML, atau sebaliknya.

## Lorem Ipsum

- **Kegunaan:** membuat teks pengisi untuk contoh tata letak dokumen atau desain.
- **Opsi:** **Amount** (jumlah) dan **Type** (paragraf, kalimat, atau kata).

# Kalkulator

Kategori ini berisi 8 Tool hitung. Seluruhnya berjalan di peramban.

## Kalkulator Tanggal (langkah demi langkah)

Kalkulator Tanggal menghitung selisih antara dua tanggal, menambah atau mengurangi sejumlah hari dari suatu tanggal, dan menentukan nama hari dari sebuah tanggal. Tool ini berguna antara lain untuk menghitung masa kerja, tenggat waktu, atau jangka waktu kegiatan.

1. Buka **Kalkulator › Kalkulator Tanggal**.

   ![Halaman Kalkulator Tanggal](../../static/img/panduan/calc-date-1.png)

2. Gunakan bagian yang sesuai. Hasil langsung tampil tanpa perlu menekan tombol.
   - **Difference between two dates**: isi **Start Date** dan **End Date**. Hasilnya berupa jumlah hari, beserta padanannya dalam minggu, bulan, dan tahun.
   - **Add or subtract days from a date**: isi **Date**, pilih **+ Add** (tambah) atau **− Subtract** (kurang), lalu isi **Days**. Hasilnya berupa tanggal beserta nama harinya dalam bahasa Inggris.
   - **What day of the week?**: isi **Date** untuk mengetahui nama harinya.

   ![Contoh perhitungan selisih dan penambahan tanggal](../../static/img/panduan/calc-date-2.png)

> Selisih tanggal dihitung tanpa menyertakan tanggal awal. Contohnya, 2 Januari sampai 31 Desember 2026 menghasilkan 363 hari. Tambahkan satu hari apabila tanggal awal perlu ikut dihitung. Perhitungan ini juga belum memperhitungkan hari libur.

## Kalkulator

- **Kegunaan:** kalkulator dasar dan ilmiah (akar, pangkat dua, trigonometri, logaritma).

## Konversi Satuan

- **Kegunaan:** mengubah satuan panjang, berat, suhu, luas, volume, kecepatan, ukuran data digital, dan waktu.
- **Cara pakai:** pilih **Category**, isi nilai pada **From**, lalu pilih satuan tujuan pada **To**.

## Konversi Warna

- **Kegunaan:** mengubah kode warna antara HEX, RGB, dan HSL, atau memilih warna dengan **Color Picker**.

## Kalkulator Persen

- **Kegunaan:** empat perhitungan persentase: berapa X% dari Y; X adalah berapa persen dari Y; persentase perubahan dari X ke Y; serta menaikkan atau menurunkan nilai sebesar sekian persen.

## Timestamp

- **Kegunaan:** mengubah Unix timestamp menjadi tanggal, atau sebaliknya. Tool ini umumnya digunakan oleh pengelola sistem.

## Basis Bilangan

- **Kegunaan:** mengubah bilangan antara desimal, biner, oktal, dan heksadesimal.

## Timer Pomodoro

- **Kegunaan:** pengatur waktu fokus kerja dengan jeda istirahat. Bawaannya 25 menit kerja, diselingi istirahat pendek dan panjang. Atur durasinya pada **Work (min)**, **Short (min)**, dan **Long (min)**, lalu klik **Start**.

# QR & Barcode

Kategori ini berisi 3 Tool.

## Buat QR (langkah demi langkah)

Buat QR menghasilkan kode QR dari teks atau alamat web, misalnya untuk tautan formulir atau daftar hadir.

1. Buka **QR & Barcode › Buat QR**.

   ![Halaman Buat QR](../../static/img/panduan/qr-generate-1.png)

2. Ketik teks atau alamat web pada kotak **Text or URL**. Apabila perlu, atur **Module size (pixels)** untuk ukuran titik QR, **Border (modules)** untuk lebar tepi, dan **Color** untuk warnanya.

   ![Mengisi alamat web](../../static/img/panduan/qr-generate-2.png)

3. Klik **Generate QR Code**. Kode QR tampil sebagai pratinjau. Klik tombol **Unduh** untuk menyimpannya sebagai gambar PNG.

   ![Kode QR siap diunduh](../../static/img/panduan/qr-generate-3.png)

> Sebelum dicetak, pindai kode QR dengan ponsel untuk memastikan tautannya benar.

## Baca QR

- **Kegunaan:** membaca isi kode QR dari gambar atau tangkapan layar.
- **Masukan:** satu berkas gambar (.jpg, .jpeg, .png, .bmp, .webp, .gif).
- **Hasil:** isi kode QR pada kotak **Hasil**.

## Buat Barcode

- **Kegunaan:** membuat barcode, misalnya untuk label barang atau inventaris.
- **Masukan:** nilai barcode pada isian **Barcode value**.
- **Opsi:** **Barcode type** (Code 128 untuk teks umum, Code 39, EAN-13, EAN-8, UPC-A, ISBN, ISSN, dan lainnya, dengan jumlah digit sesuai keterangan pada setiap jenis); **Output format** (PNG atau SVG); **Show value below bars**; **Bar width (mm)**; dan **Bar height (mm)**.
- **Hasil:** gambar barcode, setelah tombol **Generate Barcode** diklik.

# Keamanan

Kategori ini berisi 3 Tool.

## Pembuat Kata Sandi (langkah demi langkah)

Pembuat Kata Sandi menghasilkan kata sandi acak yang kuat. Kata sandi dibuat di peramban Pengguna dan tidak dikirim ke server.

1. Buka **Keamanan › Pembuat Kata Sandi**. Sebuah kata sandi langsung dibuat ketika halaman dibuka.

   ![Halaman Pembuat Kata Sandi](../../static/img/panduan/security-password-1.png)

2. Atur **Length** (panjang kata sandi; disarankan paling sedikit 16 karakter), lalu pilih jenis karakter: **Uppercase (A-Z)**, **Lowercase (a-z)**, **Digits (0-9)**, dan **Symbols**.
3. Klik **Generate** untuk membuat kata sandi baru, lalu klik **Copy** untuk menyalinnya. Indikator di bawah kata sandi menunjukkan kekuatannya.

   ![Kata sandi 20 karakter](../../static/img/panduan/security-password-2.png)

> Jangan memakai satu kata sandi untuk beberapa akun. Simpan kata sandi di pengelola kata sandi yang diizinkan instansi.

## Pembuat Hash

- **Kegunaan:** menghitung nilai hash MD5, SHA-1, SHA-256, dan SHA-512 dari teks.

## Hash Berkas

- **Kegunaan:** menghitung nilai hash sebuah berkas untuk memastikan berkas tidak berubah atau rusak selama pengiriman. Bandingkan nilai hash berkas yang diterima dengan nilai hash dari pengirim. Apabila sama, berkas tersebut identik.
- **Masukan:** satu berkas apa pun.
- **Hasil:** nilai hash pada kotak **Hasil**, setelah tombol **Compute** diklik.

# Utilitas Pengembang

Kategori ini berisi 10 Tool yang terutama ditujukan bagi pengelola sistem dan pengembang aplikasi. Seluruhnya berjalan di peramban atau hanya mengolah teks.

## Pembuat UUID

- **Kegunaan:** membuat UUID versi 4, satu atau banyak sekaligus (**How many?**), dengan opsi huruf kapital, kurung kurawal, atau tanpa tanda hubung.

## JWT Decoder

- **Kegunaan:** membaca isi token JWT (header dan payload). Token diproses di peramban dan tidak dikirim ke server.

## Pengurai User-Agent

- **Kegunaan:** menguraikan teks User-Agent menjadi informasi peramban, sistem operasi, dan perangkat. Klik **Use mine** untuk memakai User-Agent peramban yang sedang digunakan.

## SQL Formatter

- **Kegunaan:** merapikan perintah SQL, dengan pilihan gaya huruf kata kunci (**Keyword case**) dan indentasi (**Indent**).

## XML Formatter

- **Kegunaan:** merapikan (**Format**), memeriksa, atau memadatkan (**Minify**) XML.

## HTML Formatter

- **Kegunaan:** merapikan (**Beautify**) atau memadatkan (**Minify**) HTML.

## CSS Formatter

- **Kegunaan:** merapikan (**Beautify**) atau memadatkan (**Minify**) CSS.

## JS Formatter

- **Kegunaan:** merapikan (**Beautify**) atau memadatkan (**Minify**) JavaScript.

## Pengurai Cron

- **Kegunaan:** memeriksa ekspresi cron, menampilkan uraiannya, dan menampilkan jadwal pelaksanaan berikutnya. Tersedia contoh siap pakai, misalnya **Hourly** dan **Weekdays 9am**.

## Penguji JSONPath

- **Kegunaan:** menguji ekspresi JSONPath pada data JSON. Klik **Load example** untuk memuat contoh data.

# Arsip

Kategori ini berisi 3 Tool untuk berkas ZIP.

## Buat ZIP (langkah demi langkah)

Buat ZIP mengemas beberapa berkas menjadi satu berkas ZIP, sehingga lebih mudah dikirim sebagai satu lampiran.

**Format masukan:** berkas apa pun, satu atau lebih

1. Buka **Arsip › Buat ZIP**.

   ![Halaman Buat ZIP](../../static/img/panduan/archive-zip-1.png)

2. Pilih berkas-berkas yang akan dikemas, lalu atur opsi:
   - **Compression**: biarkan **Deflate (smaller)** agar berkas lebih kecil.
   - **Output name (without .zip)**: nama berkas ZIP tanpa akhiran .zip, misalnya `berkas-rapat`.

   ![Tiga berkas akan dikemas menjadi berkas-rapat.zip](../../static/img/panduan/archive-zip-2.png)

3. Klik **Create ZIP**, lalu klik tombol **Unduh**.

   ![Berkas ZIP siap diunduh](../../static/img/panduan/archive-zip-3.png)

## Ekstrak ZIP

- **Kegunaan:** membuka isi berkas ZIP.
- **Masukan:** satu berkas .zip.
- **Hasil:** isi arsip dikemas ulang dalam satu ZIP dengan susunan folder yang sama, setelah tombol **Extract** diklik.
- **Catatan:** ZIP berkata sandi tidak didukung. Total ukuran isi paling besar 500 MB.

## Info ZIP

- **Kegunaan:** melihat daftar isi dan ukuran berkas ZIP tanpa mengekstraknya.
- **Masukan:** satu berkas .zip.
- **Hasil:** daftar isi pada kotak **Hasil**, setelah tombol **Inspect** diklik.

# Audio & Video

Kategori ini berisi 8 Tool untuk mengolah rekaman suara dan video.

## Kompres Video (langkah demi langkah)

Kompres Video memperkecil ukuran berkas video, misalnya rekaman rapat yang akan dibagikan.

**Format masukan:** .mp4, .webm, .mkv, .mov, .avi, .flv

1. Buka **Audio & Video › Kompres Video**.

   ![Halaman Kompres Video](../../static/img/panduan/media-compress-video-1.png)

2. Pilih berkas video, lalu atur opsi:
   - **Quality (CRF)**: **High** untuk mutu terbaik, **Medium** untuk keseimbangan mutu dan ukuran, serta **Low** atau **Very low** untuk ukuran paling kecil.
   - **Encoding preset**: kecepatan proses. **Slow** menghasilkan berkas lebih kecil tetapi lebih lama; **Ultrafast** lebih cepat tetapi berkasnya lebih besar.

   ![Pengaturan Kompres Video](../../static/img/panduan/media-compress-video-2.png)

3. Klik **Compress**. Proses dapat memakan waktu beberapa menit, tergantung panjang video. Setelah selesai, klik tombol **Unduh**. Hasilnya selalu berformat MP4.

   ![Video terkompres siap diunduh](../../static/img/panduan/media-compress-video-3.png)

## Potong Media (langkah demi langkah)

Potong Media mengambil sebagian rekaman audio atau video berdasarkan waktu mulai dan waktu selesai.

**Format masukan:** .mp4, .webm, .mkv, .mov, .avi, .mp3, .wav, .ogg, .flac, .m4a

1. Buka **Audio & Video › Potong Media**.

   ![Halaman Potong Media](../../static/img/panduan/media-trim-1.png)

2. Pilih berkas, lalu isi:
   - **Start**: waktu mulai, dalam detik (misalnya `5`) atau dalam format jam:menit:detik (misalnya `00:00:05`).
   - **End**: waktu selesai. Kosongkan untuk mengambil sampai akhir rekaman.

   ![Mengambil detik ke-5 sampai detik ke-12](../../static/img/panduan/media-trim-2.png)

3. Klik **Trim**, lalu klik tombol **Unduh**.

   ![Potongan rekaman siap diunduh](../../static/img/panduan/media-trim-3.png)

## Konversi Audio

- **Kegunaan:** mengubah format rekaman suara.
- **Masukan:** satu berkas .mp3, .wav, .ogg, .flac, .aac, .m4a, .opus, atau .wma.
- **Opsi:** **Target format** dan **Bitrate** (semakin tinggi, semakin baik mutunya dan semakin besar berkasnya).
- **Hasil:** berkas audio dalam format yang dipilih.

## Konversi Video

- **Kegunaan:** mengubah format video, misalnya dari MOV hasil rekaman iPhone menjadi MP4.
- **Masukan:** satu berkas video.
- **Opsi:** **Target format** (MP4, WEBM, MKV, MOV, AVI).
- **Hasil:** berkas video dalam format yang dipilih.

## Ambil Audio

- **Kegunaan:** mengambil suara dari berkas video, misalnya untuk keperluan notulensi.
- **Masukan:** satu berkas video.
- **Opsi:** **Audio format** (MP3, WAV, OGG, M4A).
- **Hasil:** berkas audio.

## Video ke GIF

- **Kegunaan:** mengubah potongan video menjadi GIF animasi.
- **Masukan:** satu berkas video.
- **Opsi:** **FPS**, **Width (px)**, **Start**, dan **Duration**.
- **Catatan:** gunakan potongan pendek, paling lama sekitar 10 detik, karena berkas GIF berukuran besar.

## Konversi Subtitle

- **Kegunaan:** mengubah format teks terjemahan (subtitle) antara SRT dan VTT, sekaligus menggeser waktunya apabila tidak selaras dengan video.
- **Masukan:** satu berkas .srt atau .vtt.
- **Opsi:** **Target format** dan **Time shift** (dalam detik; nilai negatif memajukan subtitle, misalnya `-1.5`).
- **Hasil:** berkas subtitle.

## Tanam Subtitle

- **Kegunaan:** menanamkan subtitle secara permanen ke dalam video.
- **Masukan:** satu berkas video sebagai berkas utama, ditambah satu berkas .srt atau .vtt pada isian **Subtitle file**.
- **Opsi:** **Font size** dan **Output quality (CRF)**.
- **Hasil:** berkas video bersubtitle, setelah tombol **Burn subtitles** diklik.

# Verifikasi Esign

Verifikasi Esign memeriksa **Tanda Tangan Elektronik (TTE)** yang tertanam di dalam berkas PDF. Tool ini terbuka untuk umum: **Pengunjung dapat menggunakannya tanpa masuk**, dan Pengguna dapat membukanya dari **PDF › Verifikasi Esign**.

## Yang Diperiksa

- **Tanda Tangan Elektronik (TTE)** adalah tanda tangan kriptografis yang tertanam di dalam berkas PDF dan terikat pada sertifikat penanda tangannya, sehingga dapat diverifikasi.
- **Gambar Tanda Tangan**, paraf, atau kode QR yang hanya terlihat di halaman **bukan** TTE dan tidak dapat diverifikasi dengan Tool ini.
- Unggah **berkas PDF aslinya**. Dokumen yang dicetak lalu dipindai ulang sudah kehilangan TTE-nya.

## Langkah Pemeriksaan

1. **Pengunjung:** pada Landing Page, klik tombol **Verifikasi Esign** di kanan atas. **Pengguna:** buka **PDF › Verifikasi Esign** dari menu samping atau Beranda.

   ![Halaman Verifikasi Esign](../../static/img/panduan/esign-1.png)

2. Seret berkas PDF ke kotak bertuliskan **Seret PDF ke sini**, atau klik kotak tersebut untuk memilih berkas. Tool ini menerima satu berkas PDF dengan ukuran paling besar 20 MB.

   ![Berkas PDF dipilih](../../static/img/panduan/esign-2.png)

3. Klik **Periksa TTE**. Hasil pemeriksaan tampil di bawahnya.

   ![Contoh hasil pemeriksaan](../../static/img/panduan/esign-3.png)

## Membaca Hasil Pemeriksaan

Hasil pemeriksaan terdiri atas dua bagian:

1. **Ringkasan dokumen** di bagian atas, berwarna hijau, kuning, atau merah. Apabila dokumen memuat beberapa TTE, ringkasan mengikuti hasil yang paling buruk di antara seluruh TTE.
2. **Rincian setiap TTE**, yang memuat nama penanda tangan, instansi, waktu tanda tangan, penerbit sertifikat, dan masa berlaku sertifikat. Bagian **Detail teknis** dapat dibuka apabila diperlukan.

Setiap TTE memperoleh salah satu dari empat **Hasil Verifikasi** berikut:

| Hasil Verifikasi | Arti |
| --- | --- |
| **Sah (PSrE)** | Isi dokumen tidak berubah sejak ditandatangani, dan sertifikatnya diterbitkan oleh Penyelenggara Sertifikasi Elektronik Indonesia (PSrE) yang berinduk ke Root CA Indonesia, misalnya BSrE atau Peruri. |
| **Sah (Penerbit Global)** | Isi dokumen tidak berubah, dan sertifikatnya diterbitkan oleh penerbit yang diakui daftar kepercayaan internasional, misalnya yang dipakai DocuSign atau Adobe Sign. |
| **Utuh, penerbit tidak dikenal** | Isi dokumen tidak berubah, tetapi sertifikatnya tidak dijamin oleh pihak tepercaya, misalnya sertifikat yang dibuat sendiri oleh penanda tangan. |
| **Tidak sah** | Isi dokumen diubah setelah ditandatangani, TTE rusak, atau sertifikat sudah dicabut pada saat tanda tangan dibuat. |

Ketentuan tambahan:

- Penambahan TTE lain, pengisian formulir, atau penambahan komentar setelah penandatanganan **tidak** dianggap sebagai perubahan isi.
- Apabila status pencabutan sertifikat tidak dapat diperiksa, Hasil Verifikasi tidak berubah. Keadaan tersebut dicantumkan sebagai keterangan.
- Apabila PDF tidak memuat TTE sama sekali, hasilnya menyatakan bahwa dokumen tidak memuat TTE.

![Hasil untuk PDF tanpa TTE](../../static/img/panduan/esign-4.png)

> Verifikasi Esign merupakan pemeriksaan teknis atas berkas yang diunggah. Verifikasi resmi dilakukan melalui layanan PSrE penerbit sertifikat atau Komdigi. Berkas diproses lalu langsung dibuang, tidak disimpan di server.

# Tanya Jawab dan Pemecahan Masalah

## Tanya Jawab

**Apakah berkas yang saya unggah disimpan?**
Tidak. Berkas hanya diproses sementara lalu langsung dibuang. Lihat Bab 5.

**Apakah Tanda Tangan PDF menghasilkan Tanda Tangan Elektronik (TTE)?**
Tidak. Tanda Tangan PDF hanya menempelkan Gambar Tanda Tangan, yang tidak bersertifikat dan tidak dapat diverifikasi. Untuk TTE, gunakan layanan TTE resmi.

**Dokumen saya bertanda tangan dan ber-QR, mengapa Verifikasi Esign menyatakan tidak ada TTE?**
Gambar tanda tangan dan kode QR di halaman bukan TTE. Kemungkinan lainnya, berkas tersebut adalah hasil pindai ulang dari dokumen cetak, yang sudah kehilangan TTE-nya. Mintalah berkas PDF asli kepada pengirim.

**Dapatkah saya memakai Tools PANRB dari ponsel?**
Dapat. Tools PANRB dapat dibuka melalui peramban ponsel. Untuk berkas besar, misalnya video, disarankan memakai komputer dengan koneksi yang stabil.

**Mengapa sebagian tulisan pada halaman Tool berbahasa Inggris?**
Sebagian label dan pesan pada halaman Tool belum diterjemahkan. Manual ini menuliskan label tersebut apa adanya disertai penjelasan.

**Dapatkah Buka Kunci PDF membuka PDF yang kata sandinya lupa?**
Tidak. Buka Kunci PDF hanya menghapus kata sandi apabila kata sandinya diketahui.

## Pemecahan Masalah

| Gejala | Penyebab dan penyelesaian |
| --- | --- |
| Muncul pesan **Berkas terlalu besar. Ukuran maksimum 100 MB.** | Total ukuran berkas melebihi batas. Proses berkas secara bertahap, atau kecilkan terlebih dahulu dengan Kompres PDF, Kompres Gambar, atau Kompres Video. |
| Diminta masuk kembali di tengah pekerjaan | Sesi sudah berakhir setelah 8 jam. Masuk kembali, lalu unggah ulang berkasnya. |
| Akun ditolak saat masuk | Hanya akun SSO berdomain @menpan.go.id yang dapat masuk. Pastikan akun yang digunakan benar. |
| Muncul pesan **Gagal.** | Baca keterangan di belakangnya. Penyebab yang umum adalah format berkas tidak sesuai, kata sandi salah, atau berkas rusak. |
| Muncul pesan **Gangguan jaringan** | Koneksi terputus saat berkas dikirim, atau proses terlalu lama. Periksa koneksi, lalu coba kembali. Apabila berulang pada Tool yang sama, hubungi kontak bantuan. |
| Hasil OCR banyak yang salah | Pastikan **Language** sesuai bahasa dokumen, lalu naikkan **OCR Resolution (DPI)** menjadi 300. Hasil pindai yang miring, buram, atau gelap menurunkan ketepatan OCR. |
| PDF ke Excel tidak menemukan tabel | Tabel tanpa garis sulit dikenali. Pilih **Extraction mode** yang memakai cadangan baris teks. Untuk PDF hasil pindai, jalankan OCR PDF terlebih dahulu. |
| Hasil PDF ke Word berantakan | Tata letak PDF terlalu rumit. Rapikan hasilnya secara manual, atau ambil teksnya dengan PDF ke Teks. |
| Kolom tabel terpotong pada Excel ke PDF | Pilih **Orientation** Landscape, **Page Size** A3, atau perkecil **Font Size**. |
| Tombol **Unduh** tidak menyimpan berkas | Periksa folder Unduhan (Downloads) dan izin unduhan pada peramban. Proses kembali berkasnya apabila halaman sudah ditutup. |

# Kontak Bantuan

Apabila mengalami kendala yang tidak terjawab dalam manual ini, hubungi:

| | |
| --- | --- |
| Unit | [diisi: unit pengelola] |
| Email | [diisi: alamat email] |
| Telepon/Ekstensi | [diisi: nomor ekstensi] |

Saat melaporkan kendala, sertakan nama Tool, waktu kejadian, dan pesan yang muncul di layar. **Jangan melampirkan dokumen dinas** kecuali diminta oleh petugas.
