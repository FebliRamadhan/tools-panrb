# 0002: Tool Publik

Status: diterima (2026-11-13)

## Konteks

ADR 0001 berangkat dari aturan bahwa semua Tool wajib login SSO. Verifikasi Esign berbeda dari Tool lain: yang perlu memeriksa TTE sebuah dokumen PANRB sering kali justru orang di luar kementerian (penerima surat, instansi lain, masyarakat), yang tidak punya akun @menpan.go.id.

## Keputusan

Ada jenis Tool baru, **Tool Publik**, yang dapat dipakai Pengunjung tanpa masuk. Saat ini hanya satu: Verifikasi Esign di `/verifikasi-esign`. Ia tetap Tool biasa di Kategori PDF dan tampil di Beranda; yang berbeda hanya siapa yang boleh memakainya.

Tool ditandai publik di `catalog.py` (`"public": True`), dan penjaga login membaca tanda itu. Sebuah pengujian mengunci daftar Tool Publik, sehingga menambah satu lagi harus disengaja.

Karena login tidak lagi menjadi pagar, Tool Publik membawa pagarnya sendiri:

- Satu berkas per permintaan, maksimal 20 MB.
- Pengunjung dibatasi 10 verifikasi per menit per alamat IP. Hitungan hanya ada di memori proses; alamat IP tidak ditulis ke Catatan Pemakaian.
- Berkas diproses di memori dan tidak pernah disimpan.
- Dari sertifikat penanda tangan hanya nama, instansi, penerbit, dan masa berlaku yang ditampilkan. Nomor identitas (NIK, NIP) dan email tidak pernah dibaca, supaya halaman publik ini tidak bisa dipakai memanen data pribadi pegawai.
- Catatan Pemakaian mencatat Pengunjung sebagai `pengunjung`, tanpa identitas.

Kepercayaan sertifikat ditentukan isi map `trust/`: PSrE Indonesia diperiksa lebih dulu, Penerbit Global sesudahnya. Pencabutan sertifikat selalu dicoba dengan batas waktu; kalau tidak bisa diperiksa, Hasil Verifikasi tidak diturunkan dan hal itu hanya disebut sebagai keterangan.

## Alternatif yang ditolak

- **Halaman publik terpisah di luar katalog.** Aturan "semua Tool wajib login" tetap utuh, tetapi Pengguna yang sudah masuk tidak akan menemukannya di Beranda, dan pengecualian berikutnya butuh model baru lagi.
- **Tetap wajib login.** Paling sederhana, tetapi menutup Tool ini bagi orang yang paling membutuhkannya.
- **Hanya memercayai PSrE Indonesia.** Lebih ketat, tetapi dokumen yang ditandatangani lewat layanan internasional akan selalu tampil "tidak dikenal".
- **Pencabutan yang tidak bisa diperiksa dianggap Tidak sah.** Gangguan jaringan akan membuat dokumen yang benar tampil tidak sah.

## Konsekuensi

- Server kini menerima unggahan dari internet tanpa login. Batas laju di aplikasi dihitung per proses pekerja, jadi tidak presisi; batas yang lebih ketat dipasang di proxy.
- Map `trust/` harus dirawat. Kalau kosong atau usang, TTE yang sah tampil sebagai "Utuh, penerbit tidak dikenal".
- Pemeriksaan pencabutan butuh akses internet keluar dari server ke penerbit sertifikat.
- Hasil Tool ini adalah pemeriksaan teknis, bukan pengganti verifikasi resmi PSrE atau Komdigi; halaman menyatakannya.
- Pemeriksaan "isi diubah setelah TTE" mengikuti aturan pyHanko yang ketat. Dokumen yang ditandatangani berjenjang oleh perangkat lunak lain bisa saja dinilai berubah; ini perlu diuji dengan contoh dokumen nyata.
