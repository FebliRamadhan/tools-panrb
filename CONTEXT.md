# Tools PANRB

Kumpulan utilitas kerja sehari-hari (konversi dokumen, PDF, gambar, teks, kalkulator) untuk lingkungan Kementerian PANRB, yang hanya dapat dipakai setelah masuk melalui SSO.

## Language

**Tool**:
Satu utilitas mandiri dengan satu tujuan (mis. Merge PDF, JSON Formatter) yang dikelompokkan dalam sebuah Kategori.
_Avoid_: Fitur, modul, aplikasi

**Kategori**:
Pengelompokan Tool berdasarkan jenis pekerjaannya (mis. PDF Tools, Image Tools).
_Avoid_: Menu, grup

**Pengunjung**:
Orang yang membuka Tools PANRB tanpa sesi masuk; hanya dapat melihat Landing Page.
_Avoid_: Tamu, anonim, user publik

**Pengguna**:
Orang yang sudah masuk melalui SSO dengan email berdomain yang diizinkan (menpan.go.id), dan karenanya dapat memakai semua Tool. Semua Pengguna setara; tidak ada peran.
_Avoid_: User, akun, member, admin

**Catatan Pemakaian**:
Rekaman bahwa seorang Pengguna memakai sebuah Tool pada suatu waktu; tidak pernah memuat nama maupun isi berkas. "Memakai" berarti satu proses yang berhasil pada Tool yang memproses di server, atau satu pembukaan halaman pada Tool yang berjalan di browser; keduanya dibedakan jenisnya.
_Avoid_: Audit log, riwayat, statistik

**Landing Page**:
Halaman publik yang memperkenalkan Tools PANRB dan menjadi pintu masuk SSO; satu-satunya halaman yang dapat dilihat Pengunjung.
_Avoid_: Home, halaman depan, halaman login

**Beranda**:
Halaman bagi Pengguna yang menampilkan semua Tool per Kategori dan menjadi titik awal mencari Tool; Pengunjung tidak dapat melihatnya.
_Avoid_: Dashboard, home, halaman depan, index
