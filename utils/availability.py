"""Pesan untuk Tool yang program pendukungnya tidak ada di server.

Pengguna tidak perlu tahu nama program atau cara memasangnya; itu urusan
pengelola aplikasi. Rinciannya ditulis ke log server.
"""
import logging

from flask import jsonify, request

log = logging.getLogger("tools_panrb.tools")

UNAVAILABLE = "Tool ini sedang tidak tersedia di server. Hubungi pengelola aplikasi."


def note_unavailable(detail):
    log.warning("Tool tidak tersedia (%s): %s", request.path, detail)


def unavailable(detail):
    """Jawaban JSON 503 untuk Tool yang tidak bisa jalan di server ini."""
    note_unavailable(detail)
    return jsonify(error=UNAVAILABLE), 503
