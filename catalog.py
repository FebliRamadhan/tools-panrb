"""Katalog Tool dan Kategori Tools PANRB.

Setiap Tool ditulis sebagai (id, nama, nama_inggris, deskripsi, ikon).
Nama Inggris dipertahankan supaya pencarian di Beranda mengenali dua bahasa.

Unsur keenam (opsional) adalah dict pengecualian:
  path    alamat halaman, kalau bukan /<kategori>/<id>
  public  True untuk Tool Publik, yang dapat dipakai Pengunjung tanpa masuk
"""

_RAW = [
    ("convert", "Konversi Dokumen", "bi-file-earmark-arrow-up-fill", [
        ("to-pdf", "Berkas ke PDF", "Files to PDF", "Ubah gambar, dokumen Word, dan berkas teks menjadi PDF", "bi-file-pdf-fill"),
        ("pdf-to-word", "PDF ke Word", "PDF to Word", "Ubah PDF menjadi dokumen Word", "bi-file-word-fill"),
        ("pdf-to-images", "PDF ke Gambar", "PDF to Images", "Ubah tiap halaman PDF menjadi gambar", "bi-file-image-fill"),
        ("pdf-to-text", "PDF ke Teks", "PDF to Text", "Ambil seluruh teks dari PDF", "bi-file-text-fill"),
        ("pdf-to-excel", "PDF ke Excel", "PDF to Excel", "Ambil tabel dari PDF menjadi berkas .xlsx", "bi-file-earmark-spreadsheet-fill"),
        ("html-to-pdf", "HTML ke PDF", "HTML to PDF", "Ubah konten HTML menjadi PDF", "bi-filetype-html"),
        ("md-to-pdf", "Markdown ke PDF", "Markdown to PDF", "Ubah teks atau berkas Markdown menjadi PDF", "bi-markdown-fill"),
        ("md-to-docx", "Markdown ke Word", "Markdown to Word", "Ubah Markdown menjadi dokumen Word .docx", "bi-file-word-fill"),
        ("ocr-pdf", "OCR PDF", "OCR PDF", "Buat PDF hasil pindai bisa dicari, atau ambil teksnya", "bi-file-earmark-text-fill"),
        ("cad-to-pdf", "CAD ke PDF/Gambar", "CAD to PDF/Image", "Ubah gambar teknik DXF/DWG menjadi PDF atau PNG", "bi-rulers"),
    ]),
    ("pdf", "PDF", "bi-file-pdf-fill", [
        ("merge", "Gabung PDF", "Merge PDFs", "Gabungkan beberapa PDF menjadi satu", "bi-union"),
        ("split", "Pisah PDF", "Split PDF", "Pisahkan PDF per halaman atau per rentang", "bi-scissors"),
        ("compress", "Kompres PDF", "Compress PDF", "Perkecil ukuran berkas PDF", "bi-file-zip-fill"),
        ("rotate", "Putar PDF", "Rotate PDF", "Putar halaman PDF", "bi-arrow-clockwise"),
        ("resize", "Ubah Ukuran PDF", "Resize PDF", "Ubah dimensi halaman PDF", "bi-aspect-ratio-fill"),
        ("page-numbers", "Nomor Halaman", "Page Numbers", "Tambahkan nomor halaman ke PDF", "bi-123"),
        ("extract-images", "Ambil Gambar", "Extract Images", "Ambil semua gambar di dalam PDF", "bi-images"),
        ("protect", "Kunci PDF", "Protect PDF", "Lindungi PDF dengan kata sandi", "bi-lock-fill"),
        ("unlock", "Buka Kunci PDF", "Unlock PDF", "Hapus kata sandi PDF", "bi-unlock-fill"),
        ("sign", "Tanda Tangan PDF", "Sign PDF", "Tempel gambar tanda tangan ke halaman PDF", "bi-pen-fill"),
        ("verifikasi-esign", "Verifikasi Esign", "Verify E-signature", "Periksa Tanda Tangan Elektronik (TTE) di dalam PDF", "bi-patch-check-fill",
         {"path": "/verifikasi-esign", "public": True}),
    ]),
    ("spreadsheet", "Spreadsheet", "bi-file-earmark-spreadsheet-fill", [
        ("excel-to-csv", "Excel ke CSV/JSON", "Excel to CSV/JSON", "Ekspor lembar kerja menjadi CSV atau JSON", "bi-table"),
        ("csv-to-excel", "CSV/JSON ke Excel", "CSV/JSON to Excel", "Susun berkas .xlsx dari CSV atau JSON", "bi-file-earmark-spreadsheet"),
        ("excel-to-pdf", "Excel ke PDF", "Excel to PDF", "Ubah buku kerja menjadi PDF, satu bagian per lembar", "bi-file-pdf"),
        ("merge", "Gabung Buku Kerja", "Merge Workbooks", "Gabungkan beberapa berkas Excel menjadi satu", "bi-union"),
        ("split", "Pisah Lembar Kerja", "Split Sheets", "Ekspor tiap lembar menjadi berkas .xlsx sendiri", "bi-scissors"),
        ("info", "Info & Pratinjau Excel", "Excel Info & Preview", "Lihat daftar lembar, jumlah baris, dan pratinjaunya", "bi-info-circle-fill"),
        ("csv-tools", "Perangkat CSV", "CSV Toolkit", "Saring, urutkan, dan hapus duplikat baris CSV", "bi-funnel-fill"),
    ]),
    ("image", "Gambar", "bi-image-fill", [
        ("resize", "Ubah Ukuran Gambar", "Resize Image", "Ubah ukuran dengan persentase atau dimensi", "bi-arrows-angle-expand"),
        ("compress", "Kompres Gambar", "Compress Image", "Perkecil ukuran berkas gambar", "bi-file-zip-fill"),
        ("convert", "Ubah Format", "Convert Format", "Ubah gambar ke format lain", "bi-arrow-left-right"),
        ("remove-bg", "Hapus Latar", "Remove Background", "Hapus latar belakang gambar", "bi-eraser-fill"),
        ("crop", "Potong Gambar", "Crop Image", "Potong gambar ke ukuran tertentu", "bi-crop"),
        ("rotate", "Putar / Balik", "Rotate / Flip", "Putar atau balik gambar", "bi-arrow-repeat"),
        ("watermark", "Tambah Watermark", "Add Watermark", "Tambahkan watermark teks ke gambar", "bi-water"),
        ("exif", "Penampil EXIF", "EXIF Viewer", "Lihat dan hapus metadata gambar", "bi-info-circle-fill"),
        ("favicon", "Pembuat Favicon", "Favicon Generator", "Buat favicon .ico dari gambar", "bi-app-indicator"),
        ("ocr", "Gambar ke Teks", "Image to Text", "Ambil teks dari gambar (OCR)", "bi-card-text"),
        ("animated", "WebP/GIF Animasi", "Animated WebP/GIF", "Ubah antara WebP animasi dan GIF", "bi-film"),
        ("palette", "Palet Warna", "Color Palette", "Ambil palet warna dari sebuah gambar", "bi-palette2"),
        ("svg-to-png", "SVG ke PNG", "SVG to PNG", "Ubah berkas vektor SVG menjadi PNG", "bi-filetype-svg"),
        ("svg-optimize", "Optimasi SVG", "SVG Optimizer", "Buang metadata dan perkecil berkas SVG", "bi-file-minus-fill"),
    ]),
    ("text", "Teks & Data", "bi-braces", [
        ("json-formatter", "JSON Formatter", "JSON Formatter", "Rapikan dan validasi JSON", "bi-braces"),
        ("csv-json", "CSV / JSON", "CSV / JSON", "Ubah antara CSV dan JSON", "bi-table"),
        ("base64", "Base64", "Base64", "Enkode dan dekode Base64", "bi-hash"),
        ("url-encode", "URL Encode", "URL Encode", "Enkode dan dekode URL", "bi-link-45deg"),
        ("word-counter", "Penghitung Kata", "Word Counter", "Hitung kata, karakter, dan kalimat", "bi-type"),
        ("markdown", "Pratinjau Markdown", "Markdown Preview", "Lihat hasil Markdown sebagai HTML", "bi-markdown-fill"),
        ("case-converter", "Ubah Huruf Besar/Kecil", "Case Converter", "Ubah teks ke berbagai gaya penulisan huruf", "bi-type-bold"),
        ("text-diff", "Bandingkan Teks", "Text Diff", "Bandingkan dua teks berdampingan", "bi-file-diff-fill"),
        ("regex-tester", "Penguji Regex", "Regex Tester", "Uji regular expression secara langsung", "bi-search"),
        ("slug-generator", "Pembuat Slug", "Slug Generator", "Buat slug yang ramah URL", "bi-link"),
        ("json-yaml", "JSON / YAML", "JSON / YAML", "Ubah antara JSON dan YAML", "bi-filetype-yml"),
        ("lorem-ipsum", "Lorem Ipsum", "Lorem Ipsum", "Buat teks contoh pengisi", "bi-text-paragraph"),
    ]),
    ("calc", "Kalkulator", "bi-calculator-fill", [
        ("calculator", "Kalkulator", "Calculator", "Kalkulator dasar dan ilmiah", "bi-calculator"),
        ("unit-converter", "Konversi Satuan", "Unit Converter", "Ubah antar satuan ukuran", "bi-arrow-left-right"),
        ("color-converter", "Konversi Warna", "Color Converter", "Ubah warna HEX, RGB, dan HSL", "bi-palette-fill"),
        ("percentage", "Kalkulator Persen", "Percentage Calc", "Hitung persentase dengan mudah", "bi-percent"),
        ("date", "Kalkulator Tanggal", "Date Calculator", "Hitung selisih dan penambahan tanggal", "bi-calendar-date-fill"),
        ("timestamp", "Timestamp", "Timestamp", "Ubah Unix timestamp ke tanggal dan sebaliknya", "bi-clock-fill"),
        ("number-base", "Basis Bilangan", "Number Base", "Ubah antar basis bilangan", "bi-123"),
        ("pomodoro", "Timer Pomodoro", "Pomodoro Timer", "Timer fokus dengan jeda istirahat", "bi-stopwatch-fill"),
    ]),
    ("qr", "QR & Barcode", "bi-qr-code", [
        ("generate", "Buat QR", "Generate QR", "Buat kode QR dari teks atau URL", "bi-qr-code"),
        ("read", "Baca QR", "Read QR", "Baca kode QR dari gambar", "bi-qr-code-scan"),
        ("barcode", "Buat Barcode", "Generate Barcode", "Code128, EAN, UPC, ISBN, dan lainnya", "bi-upc-scan"),
    ]),
    ("security", "Keamanan", "bi-shield-lock-fill", [
        ("password-generator", "Pembuat Kata Sandi", "Password Generator", "Buat kata sandi acak yang kuat", "bi-key-fill"),
        ("hash-generator", "Pembuat Hash", "Hash Generator", "Buat hash MD5 dan SHA dari teks", "bi-fingerprint"),
        ("file-hash", "Hash Berkas", "File Hash", "Hitung hash dari berkas yang diunggah", "bi-file-earmark-lock-fill"),
    ]),
    ("dev", "Utilitas Pengembang", "bi-code-slash", [
        ("uuid", "Pembuat UUID", "UUID Generator", "Buat UUID v4, bisa banyak sekaligus", "bi-hash"),
        ("jwt", "JWT Decoder", "JWT Decoder", "Baca isi token JWT (diproses di browser)", "bi-key"),
        ("user-agent", "Pengurai User-Agent", "User-Agent Parser", "Urai info browser, OS, dan perangkat", "bi-window"),
        ("sql-format", "SQL Formatter", "SQL Formatter", "Rapikan SQL dengan gaya huruf kata kunci", "bi-filetype-sql"),
        ("xml-format", "XML Formatter", "XML Formatter", "Rapikan, validasi, dan perkecil XML", "bi-filetype-xml"),
        ("html-format", "HTML Formatter", "HTML Formatter", "Rapikan atau perkecil HTML", "bi-filetype-html"),
        ("css-format", "CSS Formatter", "CSS Formatter", "Rapikan atau perkecil CSS", "bi-filetype-css"),
        ("js-format", "JS Formatter", "JS Formatter", "Rapikan atau perkecil JavaScript", "bi-filetype-js"),
        ("cron", "Pengurai Cron", "Cron Parser", "Validasi cron dan lihat jadwal berikutnya", "bi-calendar-week-fill"),
        ("jsonpath", "Penguji JSONPath", "JSONPath Tester", "Kueri JSON dengan ekspresi JSONPath", "bi-search"),
    ]),
    ("archive", "Arsip", "bi-file-zip-fill", [
        ("zip", "Buat ZIP", "Create ZIP", "Bundel beberapa berkas menjadi .zip", "bi-file-zip"),
        ("unzip", "Ekstrak ZIP", "Extract ZIP", "Ekstrak isi arsip .zip", "bi-box-arrow-up"),
        ("zip-info", "Info ZIP", "ZIP Info", "Periksa isi dan ukuran arsip", "bi-info-circle-fill"),
    ]),
    ("media", "Audio & Video", "bi-camera-reels-fill", [
        ("convert-audio", "Konversi Audio", "Convert Audio", "Ubah antar format audio", "bi-music-note-beamed"),
        ("convert-video", "Konversi Video", "Convert Video", "Ubah antar format video", "bi-camera-video-fill"),
        ("extract-audio", "Ambil Audio", "Extract Audio", "Ambil trek audio dari video", "bi-mic-fill"),
        ("trim", "Potong Media", "Trim Media", "Potong audio atau video berdasarkan rentang waktu", "bi-scissors"),
        ("compress-video", "Kompres Video", "Compress Video", "Enkode ulang menjadi berkas yang lebih kecil", "bi-file-zip-fill"),
        ("video-to-gif", "Video ke GIF", "Video to GIF", "Ubah klip menjadi GIF animasi", "bi-file-earmark-play-fill"),
        ("subtitle-convert", "Konversi Subtitle", "Convert Subtitles", "SRT ↔ VTT dengan opsi geser waktu", "bi-badge-cc-fill"),
        ("burn-subtitles", "Tanam Subtitle", "Burn Subtitles", "Tanam subtitle secara permanen ke video", "bi-fire"),
    ]),
]

def _tool(cat_id, tid, name, en, desc, icon, extra=None):
    extra = extra or {}
    return {
        "id": tid, "name": name, "en": en, "desc": desc, "icon": icon,
        "path": extra.get("path", f"/{cat_id}/{tid}"),
        "public": bool(extra.get("public")),
    }


TOOL_CATEGORIES = [
    {
        "id": cat_id,
        "name": cat_name,
        "icon": cat_icon,
        "tools": [_tool(cat_id, *tool) for tool in tools],
    }
    for cat_id, cat_name, cat_icon, tools in _RAW
]

# path -> (kategori, tool), untuk mencari Tool dari alamat halaman.
TOOLS_BY_PATH = {
    tool["path"]: (cat, tool)
    for cat in TOOL_CATEGORIES
    for tool in cat["tools"]
}

TOOL_COUNT = len(TOOLS_BY_PATH)

# Alamat Tool Publik, yang boleh dibuka Pengunjung.
PUBLIC_TOOL_PATHS = {path for path, (_, tool) in TOOLS_BY_PATH.items() if tool["public"]}
