"""Alur masuk SSO, penjaga login, dan Catatan Pemakaian. SSO di sini tiruan."""
import logging
import os
import time
from urllib.parse import parse_qs, urlsplit

import pytest
from flask import Flask

import auth
from app import app as real_app

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def client():
    real_app.config["TESTING"] = True
    with real_app.test_client() as c:
        yield c


@pytest.fixture
def fake_sso(monkeypatch):
    """SSO tiruan: memeriksa PKCE seperti server sungguhan, lalu mengembalikan profil."""
    state = {"userinfo": {"sub": "u-1", "name": "Sari Dewi", "email": "sari@menpan.go.id"},
             "challenge": None, "token_calls": []}

    def http_json(url, payload=None, bearer=None, timeout=15):
        if url.endswith("/oauth/token"):
            state["token_calls"].append(payload)
            ok = (payload["client_secret"] == "secret-xyz"
                  and payload["code"] == "good-code"
                  and auth.make_challenge(payload["code_verifier"]) == state["challenge"])
            return (200, {"access_token": "at-123"}) if ok else (400, {"error": "invalid_grant"})
        if url.endswith("/oauth/userinfo"):
            return (200, state["userinfo"]) if bearer == "at-123" else (401, {})
        raise AssertionError("URL tak terduga: " + url)

    monkeypatch.setattr(auth, "http_json", http_json)
    return state


def start_login(client, fake_sso, next_url=None):
    resp = client.get("/login" + (f"?next={next_url}" if next_url else ""))
    assert resp.status_code == 302
    target = urlsplit(resp.headers["Location"])
    query = {k: v[0] for k, v in parse_qs(target.query).items()}
    fake_sso["challenge"] = query["code_challenge"]
    return target, query


def sign_in(client, fake_sso, next_url=None):
    _, query = start_login(client, fake_sso, next_url)
    return client.get(f"/callback?code=good-code&state={query['state']}")


# ── Pengunjung ───────────────────────────────────

def test_pengunjung_melihat_landing_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "Masuk dengan SSO" in body and "Tools PANRB" in body
    assert "Masuk sebagai pengembang" not in body


@pytest.mark.parametrize("path", ["/tools", "/pdf/merge", "/text/json-formatter", "/calc/calculator"])
def test_pengunjung_dialihkan_dari_halaman_tool(client, path):
    resp = client.get(path)
    assert resp.status_code == 302
    assert resp.headers["Location"].startswith("/?next=")


def test_pengunjung_ditolak_di_endpoint_proses(client):
    resp = client.post("/pdf/merge", data={})
    assert resp.status_code == 401
    assert resp.get_json()["login_required"] is True


def test_semua_rute_selain_publik_terkunci(client):
    """Tidak ada rute yang lolos dari penjaga login, kecuali daftar publik."""
    for rule in real_app.url_map.iter_rules():
        if rule.endpoint in auth.PUBLIC_ENDPOINTS or rule.arguments:
            continue
        if rule.rule in auth.PUBLIC_TOOL_PATHS:   # Tool Publik, diuji di test_esign.py
            continue
        for method in rule.methods & {"GET", "POST"}:
            resp = client.open(rule.rule, method=method)
            assert resp.status_code in (302, 401), (method, rule.rule, resp.status_code)


def test_hanya_satu_tool_publik():
    """Menambah Tool Publik adalah keputusan sadar (ADR 0002), bukan efek samping."""
    assert auth.PUBLIC_TOOL_PATHS == {"/verifikasi-esign"}


# ── Alur masuk ───────────────────────────────────

def test_login_mengarahkan_ke_sso_dengan_pkce(client, fake_sso):
    target, query = start_login(client, fake_sso)
    assert target.netloc == "sso.example.test" and target.path == "/authorize"
    assert query["response_type"] == "code"
    assert query["client_id"] == "client-abc"
    assert query["redirect_uri"] == "https://tools.example.test/callback"
    assert query["code_challenge_method"] == "S256"
    assert len(query["state"]) >= 20
    assert "secret-xyz" not in target.query


def test_masuk_berhasil_lalu_bisa_membuka_tool(client, fake_sso):
    resp = sign_in(client, fake_sso)
    assert resp.status_code == 302 and resp.headers["Location"] == "/tools"
    assert fake_sso["token_calls"][0]["grant_type"] == "authorization_code"
    assert "Halo, Sari" in client.get("/tools").get_data(as_text=True)
    assert client.get("/pdf/merge").status_code == 200
    # Pengguna yang membuka Landing Page langsung dialihkan ke Beranda.
    assert client.get("/").headers["Location"] == "/tools"


def test_masuk_kembali_ke_halaman_yang_diminta(client, fake_sso):
    resp = sign_in(client, fake_sso, next_url="/pdf/merge")
    assert resp.headers["Location"] == "/pdf/merge"


@pytest.mark.parametrize("bad", ["https://evil.example", "//evil.example", "/\\evil.example"])
def test_next_ke_luar_aplikasi_diabaikan(client, fake_sso, bad):
    resp = sign_in(client, fake_sso, next_url=bad)
    assert resp.headers["Location"] == "/tools"


def test_state_tidak_cocok_ditolak(client, fake_sso):
    start_login(client, fake_sso)
    resp = client.get("/callback?code=good-code&state=salah")
    assert resp.headers["Location"] == "/"
    assert client.get("/tools").status_code == 302
    assert not fake_sso["token_calls"]


def test_callback_tanpa_memulai_login_ditolak(client, fake_sso):
    resp = client.get("/callback?code=good-code&state=apa-saja")
    assert resp.headers["Location"] == "/"
    assert not fake_sso["token_calls"]


def test_kode_ditolak_sso(client, fake_sso):
    _, query = start_login(client, fake_sso)
    resp = client.get(f"/callback?code=kode-palsu&state={query['state']}")
    assert resp.headers["Location"] == "/"
    assert "Tidak bisa masuk" in client.get("/").get_data(as_text=True)


def test_email_di_luar_domain_ditolak(client, fake_sso):
    fake_sso["userinfo"] = {"sub": "u-2", "name": "Orang BKN", "email": "orang@bkn.go.id"}
    resp = sign_in(client, fake_sso)
    assert resp.headers["Location"] == "/"
    body = client.get("/").get_data(as_text=True)
    assert "tidak memiliki akses" in body
    assert client.get("/tools").status_code == 302


@pytest.mark.parametrize("email", ["x@menpan.go.id.evil.com", "x@evilmenpan.go.id", "", "tanpa-at"])
def test_domain_mirip_tidak_lolos(email):
    assert not auth.email_allowed({"allowed_domains": ["menpan.go.id"]}, email)


def test_domain_diizinkan_tidak_peka_huruf_besar():
    assert auth.email_allowed({"allowed_domains": ["menpan.go.id"]}, "Sari@MENPAN.go.id")


# ── Sesi dan keluar ──────────────────────────────

def test_sesi_berakhir_setelah_batas_waktu(client, fake_sso):
    sign_in(client, fake_sso)
    with client.session_transaction() as sess:
        sess["expires_at"] = time.time() - 1
    assert client.get("/tools").status_code == 302
    assert client.post("/pdf/merge", data={}).status_code == 401


@pytest.fixture
def sso_logout_calls(monkeypatch):
    calls = []
    monkeypatch.setattr(auth, "sso_end_session", lambda cfg, value: calls.append(value) or True)
    return calls


def test_keluar_kembali_ke_landing_page_bukan_ke_sso(client, fake_sso, sso_logout_calls):
    """Alamat logout SSO hanya membalas JSON, jadi browser tidak boleh dikirim ke sana."""
    sign_in(client, fake_sso)
    resp = client.post("/logout")
    assert resp.status_code == 302 and urlsplit(resp.headers["Location"]).path == "/"
    assert "sso.example.test" not in resp.headers["Location"]
    assert client.get("/tools").status_code == 302


def test_keluar_mengakhiri_sesi_sso_dan_menghapus_cookienya(client, fake_sso, sso_logout_calls):
    base = "https://tools.example.test"
    with client.session_transaction(base_url=base) as sess:
        sess["user"] = {"sub": "u-1", "name": "Sari Dewi", "email": "sari@menpan.go.id"}
        sess["expires_at"] = time.time() + 3600
    client.set_cookie("sada_sid", "sesi-sso-123", domain="tools.example.test")
    resp = client.post("/logout", base_url=base)
    assert sso_logout_calls == ["sesi-sso-123"]
    cleared = [c for c in resp.headers.getlist("Set-Cookie") if c.startswith("sada_sid=;")]
    assert len(cleared) == 1 and "Domain=example.test" in cleared[0].replace("Domain=.", "Domain=")


def test_keluar_tanpa_cookie_sso_tidak_memanggil_sso(client, fake_sso, sso_logout_calls):
    sign_in(client, fake_sso)
    assert client.post("/logout").status_code == 302
    assert sso_logout_calls == []


def test_sso_tidak_terjangkau_tidak_menggagalkan_keluar(client, fake_sso, monkeypatch):
    def boom(req, timeout=None):
        raise OSError("jaringan putus")
    monkeypatch.setattr(auth.urllib.request, "urlopen", boom)
    sign_in(client, fake_sso)
    client.set_cookie("sada_sid", "sesi-sso-123", domain="localhost")
    resp = client.post("/logout")
    assert resp.status_code == 302 and client.get("/tools").status_code == 302


def test_keluar_hanya_lewat_post(client, fake_sso):
    sign_in(client, fake_sso)
    assert client.get("/logout").status_code == 405
    assert client.get("/tools").status_code == 200


def test_cookie_sesi_aman(client, fake_sso):
    resp = sign_in(client, fake_sso)
    cookie = resp.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "Secure" in cookie and "SameSite=Lax" in cookie


# ── Catatan Pemakaian ────────────────────────────

@pytest.fixture
def usage(monkeypatch):
    records = []

    class Capture(logging.Handler):
        def emit(self, record):
            records.append(record.getMessage())

    handler = Capture()
    auth.usage_log.addHandler(handler)
    yield records
    auth.usage_log.removeHandler(handler)


def test_catatan_pemakaian(client, fake_sso, usage):
    sign_in(client, fake_sso)
    client.get("/pdf/merge")                 # Tool server: membuka halaman tidak dicatat
    client.get("/text/json-formatter")       # Tool browser: dicatat sebagai "buka"
    client.post("/pdf/merge", data={})       # proses gagal (tanpa berkas): tidak dicatat
    client.post("/qr/generate", data={"text": "halo"})   # proses berhasil
    client.post("/logout")
    assert usage == [
        "event=masuk user=sari@menpan.go.id tool=-",
        "event=buka user=sari@menpan.go.id tool=/text/json-formatter",
        "event=proses user=sari@menpan.go.id tool=/qr/generate",
        "event=keluar user=sari@menpan.go.id tool=-",
    ]


# ── Varian konfigurasi ───────────────────────────

def make_app(monkeypatch, **env):
    for key in ("SECRET_KEY", "APP_URL", "SSO_CLIENT_ID", "SSO_CLIENT_SECRET", "DEV_LOGIN"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    app = Flask("varian", template_folder=os.path.join(ROOT, "templates"),
                static_folder=os.path.join(ROOT, "static"))
    auth.init_auth(app)
    app.config["TESTING"] = True
    return app


def test_tanpa_secret_key_aplikasi_menolak_jalan(monkeypatch):
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        make_app(monkeypatch, APP_URL="https://tools.example.test")


def test_tanpa_sso_tertutup(monkeypatch):
    app = make_app(monkeypatch, SECRET_KEY="k", APP_URL="https://tools.example.test")
    c = app.test_client()
    body = c.get("/").get_data(as_text=True)
    assert "SSO belum dikonfigurasi" in body and "disabled" in body
    assert c.get("/login").headers["Location"] == "/"
    assert c.get("/tools").status_code == 302
    assert c.post("/dev-login").status_code == 404


def test_dev_login_hanya_di_localhost(monkeypatch):
    app = make_app(monkeypatch, DEV_LOGIN="true", APP_URL="http://localhost:5002")
    c = app.test_client()
    assert "Masuk sebagai pengembang" in c.get("/", base_url="http://localhost:5002").get_data(as_text=True)
    # Dibuka lewat nama host lain: tombol tidak muncul dan endpoint menolak.
    assert "Masuk sebagai pengembang" not in c.get("/", base_url="http://tools.menpan.go.id").get_data(as_text=True)
    assert c.post("/dev-login", base_url="http://tools.menpan.go.id").status_code == 404
    resp = c.post("/dev-login", base_url="http://localhost:5002")
    assert resp.status_code == 302 and resp.headers["Location"] == "/tools"
    assert c.get("/tools", base_url="http://localhost:5002").status_code == 200


def test_dev_login_diabaikan_bila_app_url_bukan_localhost(monkeypatch):
    app = make_app(monkeypatch, SECRET_KEY="k", DEV_LOGIN="true", APP_URL="https://tools.menpan.go.id")
    c = app.test_client()
    assert c.post("/dev-login", base_url="http://localhost:5002").status_code == 404
    assert "Masuk sebagai pengembang" not in c.get("/", base_url="http://localhost:5002").get_data(as_text=True)
