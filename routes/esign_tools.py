"""Tool Publik Verifikasi Esign: memeriksa TTE di dalam PDF.

Halaman dan prosesnya boleh dipakai Pengunjung (lihat PUBLIC_TOOL_PATHS di
catalog.py), jadi di sini ada dua pagar yang tidak dimiliki Tool lain:
ukuran berkas yang lebih kecil dan batas laju per alamat IP untuk Pengunjung.
"""

import threading
import time
from collections import defaultdict, deque

from flask import Blueprint, g, jsonify, render_template, request

from auth import current_user

bp = Blueprint("esign", __name__)

MAX_BYTES = 20 * 1024 * 1024
RATE_LIMIT = 10          # verifikasi
RATE_WINDOW = 60.0       # detik

# Hitungan per proses pekerja dan hanya di memori: alamat IP tidak pernah
# ditulis ke Catatan Pemakaian. Batas yang lebih ketat dipasang di proxy.
_hits = defaultdict(deque)
_hits_lock = threading.Lock()


def _rate_limited(key):
    now = time.monotonic()
    with _hits_lock:
        if len(_hits) > 5000:  # buang alamat yang sudah lama diam
            for k in [k for k, q in _hits.items() if not q or now - q[-1] > RATE_WINDOW]:
                del _hits[k]
        hits = _hits[key]
        while hits and now - hits[0] > RATE_WINDOW:
            hits.popleft()
        if len(hits) >= RATE_LIMIT:
            return True
        hits.append(now)
        return False


def _summary(result):
    """Satu kalimat ringkasan dokumen dari Hasil Verifikasi semua TTE."""
    from esign_verify import SAH_GLOBAL, SAH_PSRE, TIDAK_SAH, UTUH

    total = len(result["tte"])
    count = result["hitung"]
    worst = result["ringkasan"]
    if worst is None:
        return "Tidak ada TTE di dokumen ini", ""
    if worst == TIDAK_SAH:
        n = count[TIDAK_SAH]
        if total == 1:
            return "TTE di dokumen ini tidak sah", ""
        return "%d dari %d TTE tidak sah" % (n, total), ""
    if worst == UTUH:
        n = count[UTUH]
        if total == 1:
            return "Dokumen utuh, tetapi penerbit sertifikat tidak dikenal", ""
        return "%d dari %d TTE berasal dari penerbit yang tidak dikenal" % (n, total), \
            "Semua TTE utuh: dokumen tidak berubah sejak ditandatangani."
    if total == 1:
        judul = "TTE di dokumen ini sah"
    else:
        judul = "%d TTE, semuanya sah" % total
    if worst == SAH_GLOBAL and count.get(SAH_PSRE):
        return judul, "Sebagian TTE diterbitkan Penerbit Global, bukan PSrE Indonesia."
    if worst == SAH_GLOBAL:
        return judul, "Sertifikat diterbitkan Penerbit Global, bukan PSrE Indonesia."
    return judul, "Sertifikat diterbitkan PSrE Indonesia."


@bp.route("/verifikasi-esign")
def page():
    return render_template(
        "esign.html",
        max_mb=MAX_BYTES // (1024 * 1024),
    )


@bp.route("/verifikasi-esign", methods=["POST"])
def verify():
    user = current_user()
    if not user and _rate_limited(request.remote_addr or "-"):
        pesan = "Terlalu banyak permintaan. Coba lagi sebentar."
        if not user:
            pesan += " Pegawai PANRB dapat masuk lewat SSO untuk memakai Tool ini tanpa batas."
        return jsonify(error=pesan), 429

    limit_msg = "Berkas terlalu besar. Ukuran maksimum %d MB." % (MAX_BYTES // (1024 * 1024))
    if (request.content_length or 0) > MAX_BYTES + 64 * 1024:
        return jsonify(error=limit_msg), 413

    files = [f for f in request.files.getlist("files") if f and f.filename]
    if not files:
        return jsonify(error="Pilih satu berkas PDF terlebih dahulu."), 400
    if len(files) > 1:
        return jsonify(error="Tool ini memeriksa satu PDF dalam satu waktu."), 400

    data = files[0].stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return jsonify(error=limit_msg), 413

    try:
        from esign_verify import EsignError, verify_pdf
    except ImportError:
        return jsonify(error="Pustaka pyHanko belum terpasang di server ini."), 500

    try:
        result = verify_pdf(data)
    except EsignError as exc:
        return jsonify(error=str(exc)), 400
    finally:
        del data

    judul, lanjutan = _summary(result)
    # Catatan Pemakaian hanya memuat jumlah per Hasil Verifikasi.
    g.usage_detail = ",".join(
        "%s:%d" % (kode, jumlah) for kode, jumlah in sorted(result["hitung"].items())
    ) or "tanpa-tte"

    html = render_template(
        "_esign_result.html", result=result, judul=judul, lanjutan=lanjutan,
    )
    return jsonify(html=html, ringkasan=result["ringkasan"])
