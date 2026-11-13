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
