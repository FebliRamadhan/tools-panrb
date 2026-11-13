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

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt gunicorn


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

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5002/healthz', timeout=4).status == 200 else 1)"

CMD ["gunicorn", "app:app"]
