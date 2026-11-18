# Tools PANRB

Kumpulan utilitas kerja sehari-hari (konversi dokumen, PDF, gambar, teks, kalkulator) untuk lingkungan Kementerian PANRB, yang dipakai setelah masuk melalui SSO, kecuali Tool Publik.

## Language

**Tool**:
Satu utilitas mandiri dengan satu tujuan (mis. Merge PDF, JSON Formatter) yang dikelompokkan dalam sebuah Kategori.
_Avoid_: Fitur, modul, aplikasi

**Tool Publik**:
Tool yang dapat dipakai Pengunjung tanpa masuk; tetap berada dalam sebuah Kategori dan tampil di Beranda seperti Tool lain.
_Avoid_: Menu publik, modul publik, halaman publik

**Kategori**:
Pengelompokan Tool berdasarkan jenis pekerjaannya (mis. PDF Tools, Image Tools).
_Avoid_: Menu, grup

**Pengunjung**:
Orang yang membuka Tools PANRB tanpa sesi masuk; dapat melihat Landing Page dan memakai Tool Publik.
_Avoid_: Tamu, anonim, user publik

**Pengguna**:
Orang yang sudah masuk melalui SSO dengan email berdomain yang diizinkan (menpan.go.id), dan karenanya dapat memakai semua Tool, termasuk yang bukan Tool Publik. Semua Pengguna setara dalam memakai Tool; satu-satunya pembeda adalah Pengelola.
_Avoid_: User, akun, member, admin

**Tanda Tangan Elektronik (TTE)**:
Tanda tangan kriptografis yang tertanam di dalam berkas PDF dan terikat pada sertifikat penanda tangannya, sehingga dapat diverifikasi. "Esign" hanya dipakai sebagai nama Tool Verifikasi Esign.
_Avoid_: Tanda tangan digital, e-signature, tanda tangan (tanpa keterangan)

**PSrE**:
Penyelenggara Sertifikasi Elektronik Indonesia yang sertifikatnya berinduk ke Root CA Indonesia (mis. BSrE, Peruri). TTE dari PSrE ditampilkan lebih utama daripada TTE dari penerbit global.
_Avoid_: CA lokal, penerbit resmi

**Penerbit Global**:
Penerbit sertifikat di luar PSrE yang diakui daftar kepercayaan internasional (mis. yang dipakai DocuSign atau Adobe Sign).
_Avoid_: CA asing, penerbit luar

**Hasil Verifikasi**:
Kesimpulan Tool Verifikasi Esign untuk satu TTE: **Sah (PSrE)**, **Sah (Penerbit Global)**, **Utuh, penerbit tidak dikenal** (dokumen tidak berubah tetapi sertifikatnya tidak dijamin pihak tepercaya), atau **Tidak sah** (isi dokumen diubah setelah ditandatangani, TTE rusak, atau sertifikat sudah dicabut saat tanda tangan dibuat). Penambahan TTE lain, pengisian formulir, atau komentar sesudahnya bukan perubahan isi. Satu dokumen punya satu ringkasan yang mengambil Hasil Verifikasi terburuk di antara semua TTE-nya. Status pencabutan yang tidak dapat diperiksa tidak mengubah Hasil Verifikasi; ia disebut sebagai keterangan.
_Avoid_: Valid/invalid, status, lolos/gagal

**Gambar Tanda Tangan**:
Gambar paraf atau tanda tangan yang ditempelkan ke halaman PDF; bukan TTE dan tidak dapat diverifikasi. QR yang dicetak di halaman juga bukan TTE.
_Avoid_: Tanda tangan, TTE, esign

**Pengelola**:
Pengguna yang emailnya didaftarkan di konfigurasi server, dan karenanya dapat melihat halaman Pemakaian. Pengelola tidak punya kuasa lain: tidak mengatur Pengguna dan tidak mengubah Tool.
_Avoid_: Admin, administrator, superuser, operator

**Pemakaian**:
Halaman bagi Pengelola yang meringkas Catatan Pemakaian dalam suatu rentang waktu dan menampilkan catatan terbarunya. Bukan Tool, jadi tidak ada di katalog.
_Avoid_: Dashboard, halaman admin, statistik, laporan

**Catatan Pemakaian**:
Rekaman bahwa seorang Pengguna atau Pengunjung memakai sebuah Tool pada suatu waktu; tidak pernah memuat nama maupun isi berkas. Pengunjung dicatat tanpa identitas (tanpa email, tanpa alamat IP). Disimpan paling lama satu tahun, termasuk salinan cadangannya. "Memakai" berarti satu proses yang berhasil pada Tool yang memproses di server, atau satu pembukaan halaman pada Tool yang berjalan di browser; keduanya dibedakan jenisnya.
_Avoid_: Audit log, riwayat, statistik

**Landing Page**:
Halaman publik yang memperkenalkan Tools PANRB dan menjadi pintu masuk SSO serta pintu ke Tool Publik bagi Pengunjung.
_Avoid_: Home, halaman depan, halaman login

**Beranda**:
Halaman bagi Pengguna yang menampilkan semua Tool per Kategori dan menjadi titik awal mencari Tool; Pengunjung tidak dapat melihatnya.
_Avoid_: Dashboard, home, halaman depan, index
