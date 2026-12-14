# Changelog

All notable changes to **Your Everyday Tools** are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project loosely follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Diubah
- **Warna dan huruf kini mengikuti INA Digital Design System (IDDS), brand INAgov.** Token di `static/css/style.css` disalin dari `@idds/styles` 1.6.42:
  - **Aksen:** biru INAgov `#196BCD` menggantikan merah PANRB. Di tema gelap, teks aksen memakai `#629CEF`, warna wordmark INAgov.
  - **Netral:** tangga Neutral IDDS untuk latar, teks, dan garis.
  - **Status:** keluarga Green/Orange/Red/Blue IDDS.
  - **Huruf:** **Inter** menggantikan huruf sistem. Inter di-host sendiri di `static/vendor/inter/` (subset latin dan latin-ext, OFL-1.1), karena CSP `font-src 'self'` dan intranet tanpa host font luar.

  Penyimpangan dari IDDS hanya demi kontras 4.5:1 dan ditandai "≠ IDDS" di berkas itu. Logo PANRB tidak berubah.
- **Tangkapan Beranda di Landing Page** dibuat ulang dengan tema baru (terang dan gelap), dengan staging yang sama: pengguna fiktif "Pegawai Contoh", 1120×820 @2x.

## [Tools PANRB 1.1.0] — 2026-11-13

### Ditambahkan
- **`deploy.sh`**: deploy dari laptop ke server; server membangun image, menjalankan pengujian di dalam image itu, dan hanya mengganti kontainer kalau pengujian lulus.
- **Verifikasi Esign**, Tool Publik pertama, di `/verifikasi-esign`: memeriksa Tanda Tangan Elektronik (TTE) di dalam PDF dan dapat dipakai Pengunjung tanpa masuk. Hasil per TTE: Sah (PSrE), Sah (Penerbit Global), Utuh penerbit tidak dikenal, atau Tidak sah. Sertifikat tepercaya dibaca dari map `trust/`. Lihat ADR 0002.
- **Sertifikat tepercaya PSrE** di `trust/psre/`: Root CA Indonesia DS G1 dan 15 sertifikat PSrE dari repositori resmi PSrE Induk (rootca.id), dengan SHA-256 yang sudah dicocokkan.
- **Halaman Pemakaian** untuk Pengelola di `/pengelola/pemakaian`: ringkasan dan daftar Catatan Pemakaian, diagram per hari, Tool dan Pengguna teratas, serta unduhan CSV. Pengelola ditentukan lewat `ADMIN_EMAILS`.
- Catatan Pemakaian kini mencatat Pengunjung (tanpa email dan tanpa alamat IP) dan jumlah TTE per Hasil Verifikasi.
- **Pilihan tema terang/gelap** di Landing Page dan bilah atas aplikasi. Pilihan disimpan per browser dan dipasang sebelum halaman tampil.
- **ODA File Converter opsional** di image Docker untuk berkas DWG: taruh paket `.deb` di `vendor/oda/` lalu bangun ulang.
- **Deploy produksi** di server 192.168.66.142 (`/root/apps/toolpanrb`) di belakang proxy `https://tools.menpan.go.id`, dengan deploy key read-only.

### Diubah
- **Catatan Pemakaian** ditulis satu berkas per bulan dan disimpan paling lama satu tahun; berkas bulan yang lebih tua dihapus otomatis.
- **Keamanan**: header X-Forwarded-* hanya dipercaya dari proxy di `TRUSTED_PROXY_IPS`; setiap halaman membawa Content-Security-Policy, X-Frame-Options, nosniff, Referrer-Policy, dan HSTS; versi pustaka dikunci di `requirements.lock`.
- **Catatan dan pesan galat Tool tidak lagi menyebut program pendukung.** Catatan "FFmpeg detected" di Tool Audio & Video dan panduan pemasangan ODA di Tool CAD dihapus. Kalau program pendukung tidak ada, Pengguna melihat "Tool ini sedang tidak tersedia di server" dan rinciannya ditulis ke log server.
- **Redesign penuh** Landing Page, Beranda, dan layar Tool: token warna OKLCH condong ke merah PANRB; merah hanya untuk aksi utama, pilihan, dan fokus.
- **Beranda** menampilkan katalog sebagai indeks baris per Kategori, bukan 88 kartu.
- **Tool unggah** menjadi meja kerja: catatan Tool pindah ke kolom samping di layar lebar.
- **Landing Page** memakai tangkapan layar Beranda yang asli (terang dan gelap), indeks 11 Kategori, pita tiga janji, dan tombol masuk di penutup.
- **Image Docker** dua tahap, berjalan sebagai pengguna biasa, dengan healthcheck `/healthz`; batas waktu gunicorn 600 detik; Catatan Pemakaian dan cache model disimpan di volume.

### Diperbaiki
- **Keluar** tidak lagi berakhir di halaman JSON milik SSO. Aplikasi mengakhiri sesi SSO dari sisi server, menghapus cookie-nya, lalu kembali ke Landing Page.
- Tool **Audio & Video** di Docker (ffmpeg belum terpasang) dan **OCR bahasa Indonesia** (data bahasa belum ada).
- Laci menu di ponsel tidak lagi melewati tepi layar dan tidak terjangkau fokus sebelum dibuka.
- Kontras tepi kolom isian di Tool editor; tinggi kolom isian dan pilihan disamakan.
- Pengujian autentikasi tidak lagi terpengaruh `.env` lokal.

## [Tools PANRB 1.0.0] — 2026-11-12

Mulai dari sini proyek ini menjadi **Tools PANRB**, salinan Your Everyday Tools untuk Kementerian PANRB. Entri di bawah bagian ini adalah riwayat proyek sumber.

### Ditambahkan
- **Login SSO** (OAuth2 Authorization Code + PKCE) untuk semua Tool, dibatasi domain email (`ALLOWED_EMAIL_DOMAINS`, default `menpan.go.id`). Sesi 8 jam di cookie bertanda tangan, tanpa database.
- **Landing Page** publik di `/` dan **Beranda** di `/tools` dengan pencarian Tool dua bahasa.
- **Catatan Pemakaian** di log: masuk, keluar, pembukaan Tool browser, dan pemrosesan di Tool server.
- Mode pengembangan (`DEV_LOGIN`) yang hanya berlaku di `localhost`.
- Tema gelap mengikuti pengaturan perangkat; ikon disajikan dari server sendiri.
- `CONTEXT.md` (glosarium) dan ADR pertama.

### Diubah
- Nama menjadi **Tools PANRB**; kerangka antarmuka, nama Kategori, serta nama dan deskripsi Tool berbahasa Indonesia.
- Warna aksen mengikuti merah logo PANRB; teks dasar 16px.
- Zona unggah tetap terlihat setelah berkas dipilih dan menolak jenis berkas yang tidak didukung.
- Tool dua panel memakai lebar penuh; sidebar di layar sempit bisa ditutup dengan tombol dan Escape.
- Kalkulator tidak lagi menangkap tombol keyboard saat fokus berada di kontrol lain.
- `python app.py` tidak lagi menyalakan mode debug kecuali `FLASK_DEBUG=1`.

### Dihapus
- Tangkapan layar lama dan gambar QRIS donasi milik proyek sumber.

## [0.5.0] — 2026-04-20

### Added — 10 new tools across 6 categories
- **Sign PDF** *(PDF Tools)* — stamp a signature image (PNG/JPG) onto selected pages with position, width, margin, and opacity control.
- **Markdown to PDF** *(Document Conversion)* — paste or upload Markdown, choose page size and font size, download a rendered PDF. Uses PyMuPDF's `Story` + `DocumentWriter` for proper multi-page pagination.
- **Markdown to Word** *(Document Conversion)* — convert Markdown to a `.docx` document with proper heading, list, quote, and code styles.
- **CSV Toolkit** *(Spreadsheet)* — filter, sort, and de-duplicate CSV rows. Auto-detects delimiter, supports `=`, `!=`, `contains`, `startswith`, `endswith`, `>`, `>=`, `<`, `<=`, `empty`, `notempty` filter operators; smart/text/number sort; full-row or by-column dedupe.
- **Color Palette** *(Image Tools)* — extract a dominant color palette from an image (2–16 colors) with quantization or grid-sampling methods; returns a swatch preview with hex codes.
- **SVG to PNG** *(Image Tools)* — rasterize SVG vectors to PNG at a chosen width, with optional transparent background.
- **SVG Optimizer** *(Image Tools)* — strip comments, editor metadata (Inkscape/Sketch/Adobe namespaces), and round decimals to shrink SVG files. Reports savings.
- **Generate Barcode** *(QR & Barcodes)* — create Code128, Code39, EAN-13/8, UPC-A, ISBN-10/13, ISSN, JAN, or PZN barcodes as PNG or SVG.
- **Convert Subtitles** *(Audio & Video)* — convert between SRT and WebVTT with optional time shift (positive or negative seconds).
- **Burn Subtitles** *(Audio & Video)* — permanently render a `.srt`/`.vtt` file into a video (hardsub) via FFmpeg, with font-size and quality control.

### Changed
- **QR Code** category renamed to **QR & Barcodes** to accommodate the new barcode generator.
- Tool count now stands at **89** across 11 categories.

### Dependencies
- Added `python-barcode` (barcode generation) and `svglib` (SVG rasterization) to `requirements.txt`.

## [0.4.3] — 2026-04-20

### Added
- **PDF to Excel** — extract tables from a PDF into an `.xlsx` workbook. Three modes: tables-only, tables-with-text-fallback, or text-only. Three sheet organizations: one sheet per table, one per page, or all combined. Powered by PyMuPDF's native `find_tables()` — no new dependencies. For scanned PDFs, run **OCR PDF** first.

## [0.4.2] — 2026-04-20

### Added
- **Double-click launchers** — `run.bat` for Windows, `run.command` for macOS, and `run.sh` for Linux. Non-technical users only need to install Python once, then double-click the launcher. It auto-creates a virtual environment, installs dependencies, starts the server, and opens the browser. Close the window to stop.
- `.gitattributes` pinning LF line endings on shell/command files so the launchers work after a Windows checkout.

## [0.4.1] — 2026-04-20

### Fixed
- **PDF Compress** no longer breaks page layout. Compressed images are now replaced in-place via `page.replace_image(xref, ...)` instead of being re-inserted at full page dimensions, so the original placement, size, and positioning matrix are preserved. Images shared across multiple pages are also deduplicated so they're only recompressed once.
- **PDF Resize** now actually scales page content instead of only changing the media box (which previously just cropped the visible area, leaving images and text clipped or misaligned). Scale mode renders each page onto a new page at the new size; paper-size mode fits content into the target with aspect ratio preserved and orientation matched.
- **Upload UI** — the invisible file input no longer covers the uploaded file list. The remove buttons on each listed file are now clickable. Structural fix: `.file-list` is now a sibling of `.upload-zone` rather than a child.

### Added
- Per-quality image-dimension cap on PDF Compress (1200/1800/2400 px max edge for low/medium/high) so photo-heavy PDFs actually shrink.

## [0.4.0] — 2026-04-20

### Added — Developer Utilities (new category, 10 tools)
- **UUID Generator** (client-side) — v4 UUIDs, bulk generation, formatting options.
- **JWT Decoder** (client-side) — decodes JWT header/payload/signature; does not verify signatures.
- **User-Agent Parser** (client-side) — extracts browser, OS, device, and engine.
- **SQL Formatter** — pretty-prints SQL via `sqlparse` with configurable keyword case and indent.
- **XML Formatter** (client-side) — format, validate, and minify XML via DOMParser.
- **HTML Formatter** (client-side) — beautify/minify with correct handling of void tags, inline tags, and raw-content blocks.
- **CSS Formatter** (client-side) — indent-aware beautify/minify.
- **JS Formatter** (client-side) — basic beautify/minify with string and comment protection.
- **Cron Parser** — validates expressions and previews upcoming runs via `croniter`.
- **JSONPath Tester** — evaluates JSONPath expressions via `jsonpath-ng`.

### Added — Archive Tools (new category, 3 tools)
- **Create ZIP** — bundle multiple files with Deflate or Store compression.
- **Extract ZIP** — extract archive contents (500 MB cap; encrypted ZIPs rejected).
- **ZIP Info** — list entries with sizes, dates, and overall compression ratio.

### Added — Audio & Video (new category, 6 tools — requires FFmpeg on PATH)
- **Convert Audio** — MP3/WAV/OGG/FLAC/AAC/M4A/Opus with adjustable bitrate.
- **Convert Video** — MP4/WebM/MKV/MOV/AVI with sensible codec defaults.
- **Extract Audio** — pull audio track from a video file.
- **Trim Media** — cut by start/end time; stream-copy first, re-encodes on failure.
- **Compress Video** — H.264 re-encode at configurable CRF and preset.
- **Video to GIF** — with FPS, width, start, and duration options.

### Added — Security
- **File Hash** — streaming MD5/SHA-1/SHA-256/SHA-512 of uploaded files.

### Added — Dependencies
- `sqlparse`, `croniter`, `jsonpath-ng` added to `requirements.txt`.
- FFmpeg documented as an optional external binary; each media tool page shows install instructions and a detected/not-detected banner.

## [0.3.0] — 2026-04-19

### Added — Spreadsheet (new category, 6 tools)
- **Excel to CSV / JSON** — export sheets from `.xlsx` / `.xls` to CSV or JSON (array-of-objects or array-of-arrays), single sheet or all sheets as ZIP.
- **CSV / JSON to Excel** — build `.xlsx` from CSV/JSON files, one sheet per file, optional bold/shaded header row.
- **Excel to PDF** — one section per sheet, configurable page size, orientation, and font size. 5000-row cap per sheet.
- **Merge Workbooks** — combine multiple Excel files, optionally prefixing sheet names with source filename.
- **Split Sheets** — export each sheet as its own `.xlsx`.
- **Excel Info & Preview** — list sheet names, row/column counts, and preview rows.

### Added — Dependencies
- `openpyxl` (required) and `xlrd` (for legacy `.xls` read) added to `requirements.txt`.

## [0.2.0] — 2026-04-19

### Added
- **OCR PDF** — make scanned PDFs searchable (image + hidden text layer) or extract text. 14 languages supported via optional `pytesseract`.
- **CAD to PDF / Image** — render DXF directly via `ezdxf` + `matplotlib`. DWG supported via optional **ODA File Converter** (auto-detected on PATH). Full install guide added to README and to the CAD tool page.
- **Animated WebP / GIF** — convert between the two formats, preserving per-frame durations.

### Removed
- MIT license badge from README (project has no license).

## [0.1.0] — 2026-04-18

### Added
- Initial release — 48 tools across 7 categories: Document Conversion, PDF Tools, Image Tools, Text & Data, Calculators, QR Code, Security.
- One universal upload template (`upload_tool.html`) powering all server-side tools.
- Client-side-only tools for text utilities, calculators, password and hash generators.
- Graceful degradation for heavy optional dependencies (`rembg`, `pyzbar`, `pdf2docx`).
- Screenshots, README, `.gitignore`.
