"""Header X-Forwarded-* hanya dipercaya dari reverse proxy yang dikenal."""
import pytest
from flask import Flask, jsonify, request

import auth


def make_app(networks):
    app = Flask(__name__)

    @app.route("/who")
    def who():
        return jsonify(ip=request.remote_addr, scheme=request.scheme, host=request.host)

    app.wsgi_app = auth.TrustedProxyFix(app.wsgi_app, auth.parse_networks(networks))
    return app.test_client()


FORGED = {"X-Forwarded-For": "1.2.3.4", "X-Forwarded-Proto": "https", "X-Forwarded-Host": "palsu.test"}


def call(client, remote):
    return client.get("/who", headers=FORGED, environ_base={"REMOTE_ADDR": remote}).get_json()


def test_dari_proxy_header_dipakai():
    got = call(make_app("192.168.66.77"), "192.168.66.77")
    assert got == {"ip": "1.2.3.4", "scheme": "https", "host": "palsu.test"}


def test_langsung_ke_aplikasi_header_diabaikan():
    got = call(make_app("192.168.66.77"), "192.168.66.50")
    assert got["ip"] == "192.168.66.50" and got["scheme"] == "http" and got["host"] != "palsu.test"


def test_rentang_cidr_dan_ipv4_dalam_ipv6():
    client = make_app("10.0.0.0/8, 192.168.66.77")
    assert call(client, "10.20.30.40")["ip"] == "1.2.3.4"
    assert call(client, "::ffff:192.168.66.77")["ip"] == "1.2.3.4"
    assert call(client, "172.17.0.1")["ip"] == "172.17.0.1"


def test_daftar_kosong_mempercayai_semua():
    assert call(make_app(""), "8.8.8.8")["ip"] == "1.2.3.4"


def test_alamat_tidak_sah_ditolak():
    with pytest.raises(RuntimeError):
        auth.parse_networks("192.168.66.77, bukan-ip")


# ── Header keamanan ─────────────────────────────

def test_header_keamanan_di_setiap_halaman():
    from app import app as real_app
    client = real_app.test_client()
    for path in ("/", "/verifikasi-esign", "/healthz", "/static/css/style.css"):
        h = client.get(path).headers
        assert h["X-Frame-Options"] == "DENY", path
        assert h["X-Content-Type-Options"] == "nosniff", path
        assert "frame-ancestors 'none'" in h["Content-Security-Policy"], path
        assert "unsafe-eval" not in h["Content-Security-Policy"], path
        assert h["Strict-Transport-Security"] == "max-age=31536000", path   # APP_URL uji memakai https
        assert "includeSubDomains" not in h["Strict-Transport-Security"]
