# Daftar sertifikat tepercaya (Verifikasi Esign)

Tool Verifikasi Esign hanya menyebut sebuah TTE **Sah** kalau sertifikat penanda
tangannya berinduk ke salah satu sertifikat di map ini. Tanpa isi, semua TTE
tampil sebagai "Utuh, penerbit tidak dikenal".

| Map | Isi | Hasil Verifikasi |
|---|---|---|
| `psre/` | Root CA Indonesia dan sertifikat PSrE (BSrE, Peruri, dan lainnya) | Sah (PSrE) |
| `global/` | Sertifikat Penerbit Global, misalnya dari daftar Adobe (AATL) | Sah (Penerbit Global) |

Aturan:

- Format `.pem`, `.crt`, `.cer`, atau `.der`. Satu berkas `.pem` boleh berisi banyak sertifikat.
- Setiap sertifikat di map ini menjadi jangkar kepercayaan, jadi hanya taruh
  sertifikat yang diunduh dari situs resmi penerbitnya.
- `psre/` selalu diperiksa lebih dulu. `global/` hanya dipakai kalau tidak ada yang cocok di `psre/`.
- Berkas baru terbaca tanpa menyalakan ulang aplikasi. Di Docker, map ini ikut
  ke dalam image saat build; untuk menggantinya tanpa build, pasang sebagai
  volume ke `/app/trust` atau arahkan `ESIGN_TRUST_DIR` ke map lain.

## Isi saat ini

`psre/` berisi 16 berkas dari repositori resmi PSrE Induk, https://rootca.id
(situs milik Kementerian Komunikasi dan Digital), diunduh 14 November 2026.
SHA-256 setiap berkas sudah dicocokkan dengan yang tercantum di repositori itu.

- `RootCAIndonesiaDSG1.crt`: Root CA Indonesia DS G1, berlaku sampai 23 Agustus 2038.
- 15 sertifikat PSrE yang berinduk ke sana: BSrE, Peruri, Privy (Class 3 dan 4),
  VIDA, Tilaka, DTA, e Sign, Vinotek, Digisign (Level 2, Level 3, Seal),
  idtrust (Class 1, Organization), dan IDAS.

Periksa ulang repositori itu kalau ada PSrE baru atau sertifikat PSrE diperbarui.
TTE lama yang diterbitkan sebelum sebuah PSrE berinduk ke Root CA Indonesia
(misalnya sertifikat BSrE generasi lama) tidak tercakup berkas-berkas ini.

`global/` masih kosong.
