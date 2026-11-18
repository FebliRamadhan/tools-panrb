# ── Tahap 1: pasang dependensi Python ───────────────
# Alat kompilasi (gcc, header cairo) hanya ada di tahap ini,
# jadi tidak ikut ke image akhir.
FROM python:3.12-slim AS build

RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        pkg-config \
        python3-dev \
        libcairo2-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Versi dikunci di requirements.lock (diambil dari produksi), jadi setiap build
# memasang versi yang sama persis dengan yang sudah diuji.
COPY requirements.txt requirements.lock ./
RUN pip install --no-cache-dir -c requirements.lock pip \
    && pip install --no-cache-dir -r requirements.txt -c requirements.lock gunicorn


# ── Tahap 2: image yang dijalankan ──────────────────
FROM python:3.12-slim

# Program pendukung Tool:
#   ffmpeg               -> Tool Audio & Video
#   tesseract-ocr(-ind)  -> OCR PDF, bahasa Inggris dan Indonesia
#   libzbar0             -> Baca QR
#   libgl1, libglib2.0-0 -> opencv/rembg (Hapus Latar)
#   libcairo2            -> svglib (SVG ke PNG)
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        tesseract-ocr \
        tesseract-ocr-ind \
        libzbar0 \
        libgl1 \
        libglib2.0-0 \
        libcairo2 \
    && rm -rf /var/lib/apt/lists/*

# Opsional: ODA File Converter untuk berkas DWG.
# Taruh paket .deb Linux dari opendesign.com di vendor/oda/ sebelum build.
# Tanpa paket itu image tetap jadi; DXF jalan, DWG ditolak dengan pesan jelas.
# ODA adalah aplikasi Qt, jadi dibungkus xvfb-run agar bisa jalan tanpa layar.
COPY vendor/oda/ /tmp/oda/
RUN set -e; \
    if ls /tmp/oda/*.deb >/dev/null 2>&1; then \
        apt-get update; \
        apt-get install -y --no-install-recommends xvfb xauth /tmp/oda/*.deb; \
        pkg="$(dpkg-deb -f /tmp/oda/*.deb Package)"; \
        bin="$(dpkg -L "$pkg" | grep -E '/ODAFileConverter$' | while read f; do [ -f "$f" ] && [ -x "$f" ] && echo "$f"; done | head -n 1)"; \
        [ -n "$bin" ] || { echo "ODAFileConverter tidak ditemukan di paket $pkg" >&2; exit 1; }; \
        printf '#!/bin/sh\nexec xvfb-run -a "%s" "$@"\n' "$bin" > /usr/local/bin/ODAFileConverter; \
        chmod 755 /usr/local/bin/ODAFileConverter; \
        rm -rf /var/lib/apt/lists/*; \
        echo "ODA File Converter terpasang: $bin"; \
    else \
        echo "vendor/oda/ tanpa paket .deb: DWG tidak didukung di image ini"; \
    fi; \
    rm -rf /tmp/oda

# Jalan sebagai pengguna biasa, bukan root.
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /data/logs /data/u2net \
    && chown -R app:app /data

COPY --from=build /opt/venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=5002 \
    # Model rembg diunduh sekali saat pertama dipakai, lalu disimpan di volume.
    U2NET_HOME=/data/u2net \
    NUMBA_CACHE_DIR=/tmp/numba \
    # Jumlah worker gunicorn. PyMuPDF tidak aman dipakai antar-thread,
    # jadi pakai worker proses, bukan thread.
    WEB_CONCURRENCY=4 \
    # Konversi video boleh berjalan sampai 10 menit (lihat routes/media_tools.py).
    GUNICORN_CMD_ARGS="--bind 0.0.0.0:5002 --timeout 600 --graceful-timeout 30 --access-logfile -"

WORKDIR /app
COPY --chown=app:app . .

USER app
EXPOSE 5002

# Tidak sehat setelah 3 kegagalan. Kalau gagal terus 15 menit, skrip ini
# menghentikan gunicorn supaya restart policy menyalakan ulang kontainer
# (penjelasan ambangnya ada di scripts/healthcheck.py).
HEALTHCHECK --interval=30s --timeout=8s --start-period=40s --retries=3 \
    CMD python /app/scripts/healthcheck.py

CMD ["gunicorn", "app:app"]
