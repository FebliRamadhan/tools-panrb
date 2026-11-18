# Tools PANRB

Kumpulan 88 utilitas kerja sehari-hari (konversi dokumen, PDF, gambar, spreadsheet, teks, kalkulator, audio/video) untuk pegawai Kementerian PANRB, dalam satu aplikasi web. Semua Tool hanya bisa dipakai setelah masuk melalui SSO.

Dibangun dengan Python + Flask, tanpa framework JavaScript dan tanpa database.

> **Catatan: repositori ini adalah clone.**
> Tools PANRB dikembangkan dari proyek sumber terbuka **Your Everyday Tools** karya [listyantidewi](https://github.com/listyantidewi1), dan bukan sumber aslinya.
> Sumber asli: https://github.com/listyantidewi1/your-everyday-tools (mirror: [Codeberg](https://codeberg.org/listyantidewi/your-everyday-tools), [Bitbucket](https://bitbucket.org/your-everyday-tools/your-every-tools)).
> Seluruh kredit atas karya asli milik penulis sumber; perubahan di sini (SSO, Landing Page, tampilan, terjemahan) khusus untuk salinan ini.

Lihat [CHANGELOG.md](CHANGELOG.md) untuk riwayat perubahan, [CONTEXT.md](CONTEXT.md) untuk istilah yang dipakai, dan [docs/adr/](docs/adr/) untuk keputusan arsitektur.

---

## Cara kerja akses

| Siapa | Apa yang bisa dilihat |
| --- | --- |
| **Pengunjung** (belum masuk) | Landing Page di `/` dan Tool Publik: Verifikasi Esign di `/verifikasi-esign` |
| **Pengguna** (sudah masuk lewat SSO, email `@menpan.go.id`) | Beranda di `/tools` dan semua Tool |
| **Pengelola** (Pengguna yang emailnya ada di `ADMIN_EMAILS`) | Semua di atas, ditambah halaman Pemakaian di `/pengelola/pemakaian` |

- Masuk memakai SSO dengan OAuth2 Authorization Code + PKCE. Penukaran kode dilakukan di server.
- Sesi disimpan di cookie bertanda tangan dan berakhir 8 jam setelah masuk. Tidak ada database.
- Keluar mengakhiri sesi aplikasi dan sesi SSO, lalu kembali ke Landing Page. Alamat logout SSO hanya membalas JSON, jadi server yang memanggilnya dengan cookie sesi SSO Pengguna; ini hanya berlaku kalau aplikasi dipasang di domain yang sama dengan SSO (mis. `tools.menpan.go.id`).
- Tanpa konfigurasi SSO, aplikasi tertutup: Landing Page tetap tampil, tetapi tidak ada yang bisa masuk.
- Berkas yang diunggah diproses di memori atau folder sementara, lalu dibuang.
- **Catatan Pemakaian** ditulis ke log: siapa memakai Tool apa dan kapan, tanpa nama atau isi berkas. Pengunjung dicatat sebagai `pengunjung`, tanpa alamat IP.
- **Tool Publik** dibatasi untuk Pengunjung: satu berkas maksimal 20 MB, dan 10 verifikasi per menit per alamat IP (ADR 0002).

---

## Menjalankan di komputer sendiri

Butuh Python 3.10 atau lebih baru.

```bash
git clone https://github.com/FebliRamadhan/tools-panrb.git
cd tools-panrb

python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows

pip install -r requirements.txt

cp .env.example .env             # lalu isi SECRET_KEY, atau nyalakan DEV_LOGIN
python app.py
```

Buka **http://localhost:5002**.

Sebelum client SSO terdaftar, isi `DEV_LOGIN=true` di `.env`. Landing Page akan menampilkan tombol "Masuk sebagai pengembang". Mode ini hanya aktif kalau `APP_URL` menunjuk ke `localhost` dan aplikasi dibuka dari `localhost`.

Launcher `run.command` (macOS), `run.sh` (Linux), dan `run.bat` (Windows) membuat virtual environment, memasang dependensi, lalu menjalankan aplikasi. `.env` tetap harus diisi lebih dulu.

### Dengan Docker

```bash
cp .env.example .env             # isi nilainya
docker compose up -d --build
```

Image sudah berisi ffmpeg (Tool Audio & Video), Tesseract dengan bahasa Inggris dan Indonesia (OCR PDF), serta pustaka untuk Baca QR dan Hapus Latar. Kontainer berjalan sebagai pengguna biasa dan memeriksa dirinya lewat `/healthz`.

- **Catatan Pemakaian** ditulis ke log kontainer (`docker compose logs app`) dan ke volume `usage-logs`, satu berkas per bulan (`/data/logs/usage-2026-11.log`, dan seterusnya), disimpan paling lama satu tahun.
- **Model Hapus Latar** diunduh sekali saat pertama dipakai, lalu disimpan di volume `model-cache`.
- **`HOST_PORT`** mengubah port di mesin host (default `5002`).
- **`WEB_CONCURRENCY`** mengubah jumlah worker gunicorn (default `4`; tiap worker memakai sekitar 400 MB).
- **DWG** butuh ODA File Converter. Taruh paket `.deb` Linux-nya di `vendor/oda/` lalu bangun ulang; tanpa paket itu image tetap jadi dan DXF tetap bisa. Petunjuk di [vendor/oda/README.md](vendor/oda/README.md).

---

## Konfigurasi

Semua konfigurasi dibaca dari variabel lingkungan (atau berkas `.env`). Contoh lengkap ada di [.env.example](.env.example).

| Variabel | Default | Keterangan |
| --- | --- | --- |
| `SECRET_KEY` | (wajib) | Kunci penanda tangan cookie sesi. Aplikasi menolak jalan kalau kosong, kecuali di mode pengembangan. |
| `APP_URL` | `http://localhost:5002` | Alamat publik aplikasi. Menentukan alamat callback dan apakah cookie hanya dikirim lewat HTTPS. |
| `SSO_CLIENT_ID`, `SSO_CLIENT_SECRET` | (kosong) | Kredensial client SSO. Kalau kosong, semua Tool tertutup. |
| `SSO_BASE_URL` | `https://auth.menpan.go.id` | Dasar untuk keempat endpoint SSO di bawah. |
| `SSO_AUTHORIZE_URL`, `SSO_TOKEN_URL`, `SSO_USERINFO_URL`, `SSO_LOGOUT_URL` | turunan `SSO_BASE_URL` | Isi satu per satu kalau endpoint berada di host berbeda. |
| `SSO_REDIRECT_URI` | `APP_URL` + `/callback` | Harus sama persis dengan yang didaftarkan di SSO. |
| `SSO_SCOPES` | `openid profile email` | Scope yang diminta. |
| `ALLOWED_EMAIL_DOMAINS` | `menpan.go.id` | Domain email yang boleh masuk, dipisah koma. |
| `SESSION_HOURS` | `8` | Lama sesi sejak masuk. |
| `SSO_SESSION_COOKIE` | `sada_sid` | Nama cookie sesi milik SSO, dipakai saat keluar untuk mengakhiri sesi SSO. |
| `SSO_COOKIE_DOMAIN` | induk host SSO (`.menpan.go.id`) | Domain cookie sesi SSO yang dihapus saat keluar. |
| `DEV_LOGIN` | `false` | Mode pengembangan; hanya berlaku di `localhost`. |
| `USAGE_LOG_FILE` | (kosong) | Dasar nama berkas Catatan Pemakaian. `/data/logs/usage.log` berarti catatan ditulis ke `usage-YYYY-MM.log` di map yang sama, satu berkas per bulan; berkas sebuah bulan dihapus otomatis saat bulan ke-12 sesudahnya dimulai. Tanpa ini, catatan hanya ke stderr. |
| `ADMIN_EMAILS` | (kosong) | Email Pengelola, dipisah koma. Pengelola dapat membuka halaman Pemakaian. Kosong berarti tidak ada yang bisa membukanya. |
| `TRUST_PROXY` | `false` | Nyalakan kalau aplikasi berada di belakang reverse proxy atau load balancer. |
| `TRUSTED_PROXY_IPS` | (kosong) | Alamat reverse proxy (IP atau CIDR, dipisah koma). Header `X-Forwarded-*` hanya dipercaya dari alamat ini; permintaan langsung ke port aplikasi tidak bisa memalsukan IP. Kosong berarti semua sumber dipercaya. |
| `ESIGN_TRUST_DIR` | `./trust` | Map sertifikat tepercaya untuk Verifikasi Esign (`psre/` dan `global/`). Lihat `trust/README.md`. |
| `ESIGN_REVOCATION_TIMEOUT` | `5` | Batas waktu (detik) saat menanyakan status pencabutan sertifikat ke penerbit. |

### Mendaftarkan client SSO

Minta pengelola SSO mendaftarkan dua alamat callback:

- produksi: `https://<alamat-aplikasi>/callback`
- pengembangan: `http://localhost:5002/callback`

Setelah itu isi `SSO_CLIENT_ID` dan `SSO_CLIENT_SECRET`. Jangan pernah meng-commit `.env`.

### Format Catatan Pemakaian

```
2026-11-12 22:40:01,123 usage event=masuk user=nama@menpan.go.id tool=-
2026-11-12 22:40:09,456 usage event=buka user=nama@menpan.go.id tool=/text/json-formatter
2026-11-12 22:41:30,789 usage event=proses user=nama@menpan.go.id tool=/pdf/merge
2026-11-13 09:12:44,310 usage event=proses user=pengunjung tool=/verifikasi-esign hasil=sah-psre:2
```

`proses` dicatat untuk setiap pemrosesan yang berhasil di Tool yang bekerja di server. `buka` dicatat saat halaman Tool yang bekerja di browser dibuka. Untuk Verifikasi Esign, `hasil` memuat jumlah TTE per Hasil Verifikasi (`sah-psre`, `sah-global`, `utuh`, `tidak-sah`, atau `tanpa-tte`).

Pengelola melihatnya di aplikasi, di halaman **Pemakaian** (`/pengelola/pemakaian`): ringkasan 7, 30, atau 90 hari terakhir, pemakaian per hari, Tool dan Pengguna teratas, Hasil Verifikasi Esign, 50 catatan terbaru, dan unduhan CSV. Halaman itu membaca `USAGE_LOG_FILE`, jadi berkas log harus diaktifkan (di Docker sudah aktif). Halaman membaca berkas bulan yang masuk rentang waktu, paling banyak 30 MB per berkas.

Cara melihatnya langsung di server Docker:

```bash
docker compose logs app | grep ' usage '                 # dari log kontainer
docker compose exec app ls /data/logs                         # berkas per bulan
docker compose exec app cat /data/logs/usage-2026-11.log       # satu bulan, bertahan saat kontainer dibuat ulang
docker compose exec app sh -c 'tail -f /data/logs/usage-*.log' # memantau langsung
```

---

## Produksi

Produksi berjalan di `https://tools.menpan.go.id`: proxy openresty di 192.168.66.77 meneruskan ke server 192.168.66.142, port 5002, tempat aplikasi berjalan dengan Docker Compose di `/root/apps/toolpanrb`. Produksi mengikuti branch `main`.

### Deploy

```bash
git checkout main && git pull
sh deploy.sh
```

`deploy.sh` mengirim `main` ke repositori di server lewat SSH (server tidak mengambil kode dari GitHub), lalu menjalankan `scripts/server-deploy.sh` di server:

1. Membangun image dengan versi pustaka dari `requirements.lock`.
2. Menjalankan seluruh pengujian **di dalam image baru itu** (`scripts/test-image.sh`). Kalau gagal, kontainer lama tetap berjalan.
3. Mengganti kontainer dan menunggu sampai sehat.
4. Membersihkan cache build yang lebih dari 7 hari.

Persiapan sekali di server: repositori di server harus berada di branch `main` dan menerima push ke branch yang sedang aktif (`git config receive.denyCurrentBranch updateInstead`).

### Konfigurasi produksi

Isi `.env` di server (mode 600, tidak ada di git) minimal: `SECRET_KEY`, `APP_URL=https://tools.menpan.go.id`, kredensial SSO, `ADMIN_EMAILS`, `TRUST_PROXY=true`, dan `TRUSTED_PROXY_IPS=192.168.66.77`. Pastikan `DEV_LOGIN` tidak diisi.

Proxy kementerian meneruskan koneksi dengan alamat asal pengguna yang asli, jadi aplikasi sudah melihat IP pengguna tanpa header `X-Forwarded-For`. Dengan `TRUSTED_PROXY_IPS`, header itu tidak bisa dipakai untuk memalsukan IP oleh siapa pun yang mengakses port 5002 langsung.

### Memperbarui pustaka

Versi semua pustaka dikunci di `requirements.lock`. Untuk memperbarui: ubah versinya di berkas itu, jalankan `sh scripts/test-image.sh` setelah `docker compose build`, lalu deploy.

### Pemantauan

- Daftarkan `https://tools.menpan.go.id/healthz` ke sistem pemantauan kementerian. Sehat berarti jawaban 200 dengan isi `{"status": "ok"}`.
- Di dalam kontainer, `scripts/healthcheck.py` memeriksa setiap 30 detik. Setelah 3 kegagalan, kontainer berstatus tidak sehat. Kalau gagal terus selama 15 menit, gunicorn dihentikan dan Docker menyalakan ulang kontainer. Ambang 15 menit sengaja di atas batas 10 menit satu konversi video, supaya pekerjaan Pengguna tidak ikut terbunuh.
- Log kontainer dibatasi 3 x 10 MB.

### Cadangan

| Yang dicadangkan | Lokasi di server | Catatan |
| --- | --- | --- |
| `.env` | `/root/apps/toolpanrb/.env` | Berisi rahasia sesi dan kredensial SSO. Simpan di pengelola rahasia, bukan di penyimpanan cadangan biasa. Perbarui salinannya setiap kali isinya berubah. |
| Catatan Pemakaian | volume Docker `toolpanrb_usage-logs` (di kontainer: `/data/logs/`) | Satu berkas per bulan. Cadangan juga harus menghapus berkas yang lebih tua dari 12 bulan, sesuai masa simpan satu tahun. |

Kode tidak perlu dicadangkan karena ada di GitHub, dan sertifikat tepercaya ada di repositori (`trust/`).

### Firewall

Port 5002 di server masih terbuka untuk seluruh jaringan. Karena proxy meneruskan alamat asal pengguna yang asli, aturan firewall **tidak bisa** membatasi port 5002 hanya untuk alamat proxy: semua pengguna sungguhan akan ikut terblokir. Pilihan untuk tim infrastruktur: ubah proxy agar terhubung dengan alamatnya sendiri, lalu batasi port 5002 hanya untuk 192.168.66.77 (aturan di rantai `DOCKER-USER`, karena Docker melewati ufw); atau batasi port 5002 ke rentang jaringan internal yang memang memakai aplikasi ini.

---

## Pengujian

```bash
pip install pytest
pytest
```

Pengujian alur masuk memakai SSO tiruan, bukan `auth.menpan.go.id` yang asli.

---

## Daftar Tool

Nama dan deskripsi di antarmuka sudah berbahasa Indonesia. Tabel di bawah masih memakai nama Inggris dari proyek sumber.

### Document Conversion

| Tool                 | Description                                                                                                                                                                                                                      |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Files to PDF**     | Convert images (JPG, PNG, BMP, TIFF, WebP), Word documents (.docx), and text files to PDF                                                                                                                                        |
| **PDF to Word**      | Convert PDF documents to `.docx` format                                                                                                                                                                                          |
| **PDF to Images**    | Export each PDF page as PNG or JPG (configurable DPI)                                                                                                                                                                            |
| **PDF to Text**      | Extract all text content from a PDF                                                                                                                                                                                              |
| **PDF to Excel**     | Extract tables from a PDF into an `.xlsx` workbook — one sheet per table, per page, or all combined. Falls back to line-by-line text when no tables are detected. Uses PyMuPDF's native `find_tables()` (no extra dependencies). |
| **HTML to PDF**      | Convert HTML content to a PDF document                                                                                                                                                                                           |
| **Markdown to PDF**  | Paste or upload Markdown (.md) and download a formatted PDF. Choose page size and base font size. Uses PyMuPDF's `Story` API for proper multi-page pagination.                                                                   |
| **Markdown to Word** | Convert Markdown to a `.docx` document with correct heading, list, quote, and code styles                                                                                                                                        |
| **OCR PDF**          | Make scanned PDFs searchable (image + hidden text layer) or extract text — 14 languages supported                                                                                                                                |
| **CAD to PDF/Image** | Convert DXF drawings to PDF or PNG (DWG via optional ODA File Converter)                                                                                                                                                         |

### Spreadsheet

| Tool                     | Description                                                                                                                                                                                                  |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Excel to CSV / JSON**  | Export sheets from `.xlsx` / `.xls` to CSV or JSON (array-of-objects or array-of-arrays). Single sheet or all sheets as ZIP.                                                                                 |
| **CSV / JSON to Excel**  | Build an `.xlsx` workbook from one or more CSV or JSON files — one sheet per file, optional bold/shaded header row                                                                                           |
| **Excel to PDF**         | Convert a workbook to PDF with one section per sheet. Configurable page size, orientation, and font size. Basic table rendering, not pixel-perfect.                                                          |
| **Merge Workbooks**      | Combine multiple Excel files into a single workbook, optionally prefixing each sheet with its source filename                                                                                                |
| **Split Sheets**         | Export each sheet of a workbook as its own `.xlsx` (bundled as a ZIP if more than one)                                                                                                                       |
| **Excel Info & Preview** | List sheet names, row/column counts, and preview the first N rows of every sheet                                                                                                                             |
| **CSV Toolkit**          | Filter, sort, and de-duplicate CSV rows. Auto-detects delimiter. Filter operators: `=`, `!=`, `contains`, `startswith`, `endswith`, `>`, `>=`, `<`, `<=`, `empty`, `notempty`. Full-row or by-column dedupe. |

### PDF Tools

| Tool               | Description                                                                                             |
| ------------------ | ------------------------------------------------------------------------------------------------------- |
| **Merge PDFs**     | Combine multiple PDF files into one document                                                            |
| **Split PDF**      | Split a PDF into individual pages or custom page ranges                                                 |
| **Compress PDF**   | Reduce PDF file size (low / medium / high compression)                                                  |
| **Rotate PDF**     | Rotate all or specific pages (90, 180, 270 degrees)                                                     |
| **Resize PDF**     | Scale pages by percentage or fit to standard paper sizes (A3–A5, Letter, Legal)                         |
| **Page Numbers**   | Add page numbers with configurable position, font size, and start number                                |
| **Extract Images** | Extract all embedded images from a PDF                                                                  |
| **Protect PDF**    | Encrypt a PDF with user and owner passwords (AES-256)                                                   |
| **Unlock PDF**     | Remove password protection from a PDF                                                                   |
| **Sign PDF**       | Stamp a signature image (PNG/JPG) onto selected pages with position, width, margin, and opacity control |
| **Verifikasi Esign** | Tool Publik. Memeriksa Tanda Tangan Elektronik (TTE) di dalam PDF: penanda tangan, waktu, penerbit sertifikat, dan keutuhan dokumen. Butuh sertifikat tepercaya di `trust/` |

### Image Tools

| Tool                    | Description                                                                                                                             |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| **Resize Image**        | Resize by percentage or exact pixel dimensions (with aspect ratio lock)                                                                 |
| **Compress Image**      | Reduce file size with adjustable quality slider (10–100%)                                                                               |
| **Convert Format**      | Convert between PNG, JPG, WebP, BMP, and TIFF                                                                                           |
| **Remove Background**   | Automatically remove image backgrounds using AI                                                                                         |
| **Crop Image**          | Crop by aspect ratio (1:1, 4:3, 16:9, etc.) or custom coordinates                                                                       |
| **Rotate / Flip**       | Rotate 90/180/270 degrees, flip horizontal or vertical                                                                                  |
| **Add Watermark**       | Add text watermark with configurable position, opacity, size, and tiled mode                                                            |
| **EXIF Viewer**         | View or strip image metadata (EXIF data) for privacy                                                                                    |
| **Favicon Generator**   | Create .ico favicons from any image with multiple size options                                                                          |
| **Image to Text (OCR)** | Extract text from images using optical character recognition                                                                            |
| **Animated WebP/GIF**   | Convert between animated GIF and animated WebP (preserves per-frame timing)                                                             |
| **Color Palette**       | Extract a dominant color palette (2–16 colors) from an image via quantization or grid sampling. Includes swatch preview with hex codes. |
| **SVG to PNG**          | Rasterize SVG vectors to PNG at a chosen width, with optional transparent background                                                    |
| **SVG Optimizer**       | Strip comments, editor metadata (Inkscape/Sketch/Adobe namespaces), and round decimals to shrink SVG files                              |

### Text & Data (client-side, no upload needed)

| Tool                 | Description                                                                        |
| -------------------- | ---------------------------------------------------------------------------------- |
| **JSON Formatter**   | Format, validate, and minify JSON                                                  |
| **CSV / JSON**       | Convert between CSV and JSON in both directions                                    |
| **Base64**           | Encode and decode Base64 strings                                                   |
| **URL Encode**       | Encode and decode URL components                                                   |
| **Word Counter**     | Count words, characters, sentences, paragraphs, and estimate reading time          |
| **Markdown Preview** | Live Markdown-to-HTML preview                                                      |
| **Case Converter**   | Convert between UPPER, lower, Title, camelCase, snake_case, kebab-case, PascalCase |
| **Text Diff**        | Compare two texts side by side with highlighted additions and deletions            |
| **Regex Tester**     | Test regular expressions with live match highlighting and group extraction         |
| **Slug Generator**   | Create URL-friendly slugs from any text                                            |
| **JSON / YAML**      | Convert between JSON and YAML formats                                              |
| **Lorem Ipsum**      | Generate placeholder text by paragraphs, sentences, or words                       |

### Calculators (client-side)

| Tool                      | Description                                                                     |
| ------------------------- | ------------------------------------------------------------------------------- |
| **Calculator**            | Basic + scientific calculator with keyboard support                             |
| **Unit Converter**        | Length, weight, temperature, area, volume, speed, data, and time                |
| **Color Converter**       | Convert between HEX, RGB, and HSL with live preview and color picker            |
| **Percentage Calc**       | Four common percentage calculations in one page                                 |
| **Date Calculator**       | Date difference, add/subtract days, day-of-week lookup                          |
| **Timestamp Converter**   | Convert between Unix timestamps and human-readable dates (local, UTC, ISO 8601) |
| **Number Base Converter** | Convert between decimal, binary, octal, and hexadecimal                         |
| **Pomodoro Timer**        | Focus timer with configurable work/break intervals and session tracking         |

### QR & Barcodes

| Tool                 | Description                                                                                       |
| -------------------- | ------------------------------------------------------------------------------------------------- |
| **Generate QR**      | Create QR codes from text/URLs with custom size, border, and color                                |
| **Read QR**          | Decode QR codes from uploaded images                                                              |
| **Generate Barcode** | Create 1D barcodes — Code128, Code39, EAN-13/8, UPC-A, ISBN-10/13, ISSN, JAN, PZN — as PNG or SVG |

### Security

| Tool                   | Description                                                                                                     |
| ---------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Password Generator** | Generate strong random passwords with configurable length, character types, and entropy display                 |
| **Hash Generator**     | Generate MD5, SHA-1, SHA-256, and SHA-512 hashes from text                                                      |
| **File Hash**          | Compute MD5, SHA-1, SHA-256, and SHA-512 hashes of an uploaded file (streamed, no size cap beyond upload limit) |

### Developer Utilities

| Tool                  | Description                                                                                                            |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| **UUID Generator**    | Generate v4 UUIDs — single or bulk (up to 1000), with uppercase, brace, and no-dash formatting                         |
| **JWT Decoder**       | Decode JSON Web Tokens client-side to inspect header, payload, and claims (decode only — does not verify signatures)   |
| **User-Agent Parser** | Parse browser, OS, device, and engine from any User-Agent string                                                       |
| **SQL Formatter**     | Pretty-print SQL with configurable keyword casing (UPPER / lower / Capitalize) and indentation — powered by `sqlparse` |
| **XML Formatter**     | Format, validate, and minify XML using the browser's native DOMParser                                                  |
| **HTML Formatter**    | Beautify or minify HTML source (void tags, inline tags, and `<script>` / `<style>` content handled correctly)          |
| **CSS Formatter**     | Beautify or minify CSS rules with indent-aware output                                                                  |
| **JS Formatter**      | Basic JavaScript beautifier and minifier (for complex code, use Prettier)                                              |
| **Cron Parser**       | Validate cron expressions, see next upcoming run times, and get a field-by-field breakdown                             |
| **JSONPath Tester**   | Evaluate JSONPath expressions against JSON data — supports extended syntax via `jsonpath-ng`                           |

### Archive Tools

| Tool            | Description                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------------------------- |
| **Create ZIP**  | Bundle multiple files into a single `.zip`, choose Deflate or Store compression                               |
| **Extract ZIP** | Extract the contents of a `.zip` and re-download them (encrypted ZIPs not supported; 500 MB total cap)        |
| **ZIP Info**    | List all entries in a `.zip` with uncompressed/compressed sizes, modified date, and overall compression ratio |

### Audio & Video (requires `ffmpeg` on PATH)

| Tool                  | Description                                                                                  |
| --------------------- | -------------------------------------------------------------------------------------------- |
| **Convert Audio**     | Convert between MP3, WAV, OGG, FLAC, AAC, M4A, and Opus with adjustable bitrate              |
| **Convert Video**     | Convert between MP4, WebM, MKV, MOV, and AVI (uses sensible codec defaults per target)       |
| **Extract Audio**     | Pull the audio track out of a video file to MP3 / WAV / OGG / M4A                            |
| **Trim Media**        | Trim audio or video by start/end time (stream-copy first, re-encodes on keyframe mismatch)   |
| **Compress Video**    | Re-encode video with H.264 at a chosen CRF and preset to shrink file size                    |
| **Video to GIF**      | Convert a clip to an animated GIF with configurable FPS, width, start, and duration          |
| **Convert Subtitles** | Convert between SRT and WebVTT with optional time shift (positive or negative seconds)       |
| **Burn Subtitles**    | Permanently render a `.srt`/`.vtt` into a video (hardsub) with font-size and quality control |

---

## Optional Dependencies

The core app works out of the box with the main dependencies. Some features require additional packages that may need system-level libraries:

| Package                               | Feature                                     | Notes                                                                                                                                                                                                                 |
| ------------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rembg`                               | Remove Background                           | Installs ONNX Runtime (~500 MB). The app works without it and shows a helpful message if missing.                                                                                                                     |
| `pyzbar`                              | Read QR Code                                | Requires the [ZBar](https://github.com/NaturalHistoryMuseum/pyzbar#installation) shared library on your system.                                                                                                       |
| `pdf2docx`                            | PDF to Word                                 | Pure Python, but conversion quality depends on PDF complexity.                                                                                                                                                        |
| `pytesseract`                         | Image to Text (OCR), OCR PDF                | Requires the [Tesseract](https://github.com/tesseract-ocr/tesseract) binary installed on your system. For non-English OCR, download the matching `*.traineddata` language pack into your Tesseract `tessdata` folder. |
| `ezdxf` + `matplotlib`                | CAD to PDF/Image                            | Renders DXF drawings. For DWG support, also install the free [ODA File Converter](https://www.opendesign.com/guestfiles/oda_file_converter) and make sure it's on your `PATH`.                                        |
| `ffmpeg` (external)                   | All Audio & Video tools                     | Requires the [FFmpeg](https://ffmpeg.org/download.html) binary on your `PATH`. Each media tool page shows a green banner if FFmpeg is detected, with install instructions if not.                                     |
| `sqlparse`, `croniter`, `jsonpath-ng` | SQL Formatter, Cron Parser, JSONPath Tester | Small pure-Python packages included in `requirements.txt`. Everything else under _Developer Utilities_ runs entirely in the browser.                                                                                  |

If you only need the core tools, install the minimal set:

```bash
pip install Flask Pillow PyMuPDF "qrcode[pil]" markdown reportlab img2pdf python-docx openpyxl xlrd
```

### Enabling DWG support (ODA File Converter)

DXF files work out of the box once you install `ezdxf` and `matplotlib`. For **DWG** files, the app shells out to the free **ODA File Converter** (by Open Design Alliance) to convert DWG → DXF, then renders the DXF. There is no reliable pure-Python library that reads DWG, so this extra step is necessary.

1. **Download** the installer for your OS from [opendesign.com](https://www.opendesign.com/guestfiles/oda_file_converter). It's a free guest download — no account required.
2. **Run the installer.** Defaults are fine.
3. **Add it to your PATH** so the Flask app can find it. The app looks for a binary named `ODAFileConverter` or `oda_file_converter` using `shutil.which()`.
   - **Windows** — add the install folder (contains `ODAFileConverter.exe`) to your `Path`:
     - Press `Win + R` → `sysdm.cpl` → _Advanced_ tab → _Environment Variables_
     - Under _System variables_, select `Path` → _Edit_ → _New_ → paste the folder, e.g.:
       ```
       C:\Program Files\ODA\ODAFileConverter 26.4.0
       ```
     - Click OK, open a **new** terminal, run `where ODAFileConverter` to verify.

   - **macOS** — symlink the binary into `/usr/local/bin`:

     ```bash
     sudo ln -s /Applications/ODAFileConverter.app/Contents/MacOS/ODAFileConverter /usr/local/bin/ODAFileConverter
     ```

     Verify with `which ODAFileConverter`.

   - **Linux** — the `.deb` / `.rpm` package usually installs the binary on `PATH` automatically. If not:
     ```bash
     sudo ln -s /opt/ODAFileConverter_QT5*/ODAFileConverter /usr/local/bin/ODAFileConverter
     ```
     Verify with `which ODAFileConverter`.

4. **Restart the Flask server.** PATH is read once at startup, so a running server won't see the new entry. After restart, the CAD tool page will show a green _"DWG support is enabled"_ banner.

**No ODA, no problem:** if you can't install it (e.g. on a restricted machine), open your DWG in free tools like [Autodesk Viewer](https://viewer.autodesk.com/), LibreCAD, or QCAD, export as DXF, then upload the DXF here.

---

## Struktur proyek

```
tools-panrb/
├── app.py                 # Aplikasi Flask dan pendaftaran blueprint
├── auth.py                # SSO, penjaga login, sesi, Catatan Pemakaian
├── catalog.py             # Daftar Kategori dan Tool (nama Indonesia + Inggris)
├── esign_verify.py        # Mesin Verifikasi Esign (pyHanko)
├── usage_stats.py         # Pembaca dan peringkas Catatan Pemakaian untuk halaman Pemakaian
├── trust/                 # Sertifikat tepercaya: psre/ dan global/
├── routes/                # Satu berkas per Kategori
├── utils/file_utils.py
├── templates/
│   ├── landing.html       # Landing Page (Pengunjung)
│   ├── index.html         # Beranda (Pengguna)
│   ├── base.html          # Kerangka: sidebar, bilah atas, menu Pengguna
│   ├── public_base.html   # Kerangka Tool Publik bagi Pengunjung, tanpa sidebar
│   ├── upload_tool.html   # Template bersama untuk Tool yang mengunggah berkas
│   ├── _tool_header.html  # Judul dan deskripsi Tool dari katalog
│   └── tools/             # Template Tool yang bekerja di browser
├── static/
│   ├── css/style.css      # Token warna, tema terang dan gelap
│   ├── js/main.js
│   ├── img/logo-panrb.png
│   └── vendor/bootstrap-icons/   # Ikon disajikan dari server sendiri
├── tests/
├── docs/adr/
└── CONTEXT.md
```

---

## Atribusi

- Proyek sumber: [Your Everyday Tools](https://github.com/listyantidewi1/your-everyday-tools) oleh listyantidewi.
- Ikon: [Bootstrap Icons](https://icons.getbootstrap.com/) (lisensi MIT, lihat `static/vendor/bootstrap-icons/LICENSE`).
