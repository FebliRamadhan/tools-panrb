"""Autentikasi SSO (OAuth2 Authorization Code + PKCE) dan Catatan Pemakaian.

Tanpa database: identitas Pengguna hanya hidup di cookie sesi bertanda tangan.
Lihat docs/adr/0001-sesi-tanpa-database.md.
"""

import base64
import ipaddress
import hashlib
import json
import logging
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta

from flask import (
    flash, g, jsonify, redirect, render_template, request, session, url_for,
)

from catalog import PUBLIC_TOOL_PATHS, TOOL_CATEGORIES, TOOL_COUNT, TOOLS_BY_PATH

log = logging.getLogger("tools_panrb.auth")
usage_log = logging.getLogger("tools_panrb.usage")

LOCAL_HOSTS = {"localhost", "127.0.0.1", "[::1]", "::1"}

# Endpoint yang boleh dibuka Pengunjung (tanpa sesi).
PUBLIC_ENDPOINTS = {
    "landing", "login", "callback", "logout", "dev_login", "healthz", "static",
}


class SsoError(Exception):
    """Kegagalan saat berbicara dengan SSO; pesannya aman ditampilkan."""


def _env(name, default=""):
    return (os.environ.get(name) or default).strip()


def _flag(name):
    return _env(name).lower() in {"1", "true", "yes", "on"}


def load_config():
    app_url = _env("APP_URL", "http://localhost:5002").rstrip("/")
    base = _env("SSO_BASE_URL", "https://auth.menpan.go.id").rstrip("/")
    cfg = {
        "app_url": app_url,
        "client_id": _env("SSO_CLIENT_ID"),
        "client_secret": _env("SSO_CLIENT_SECRET"),
        "authorize_url": _env("SSO_AUTHORIZE_URL", base + "/authorize"),
        "token_url": _env("SSO_TOKEN_URL", base + "/oauth/token"),
        "userinfo_url": _env("SSO_USERINFO_URL", base + "/oauth/userinfo"),
        "logout_url": _env("SSO_LOGOUT_URL", base + "/oauth/logout"),
        "redirect_uri": _env("SSO_REDIRECT_URI", app_url + "/callback"),
        "scopes": _env("SSO_SCOPES", "openid profile email"),
        "allowed_domains": [
            d.strip().lower().lstrip("@")
            for d in _env("ALLOWED_EMAIL_DOMAINS", "menpan.go.id").split(",")
            if d.strip()
        ],
        "session_hours": float(_env("SESSION_HOURS", "8")),
        # Cookie sesi milik SSO. Bila aplikasi berada di domain yang sama dengan SSO
        # (mis. tools.menpan.go.id dan auth.menpan.go.id), browser ikut mengirimnya ke sini.
        "sso_cookie": _env("SSO_SESSION_COOKIE", "sada_sid"),
        # Pengelola: Pengguna yang boleh melihat halaman Pemakaian.
        "admin_emails": {
            e.strip().lower() for e in _env("ADMIN_EMAILS").split(",") if e.strip()
        },
    }
    cfg["sso_configured"] = bool(cfg["client_id"] and cfg["client_secret"])
    # Domain cookie SSO: induk dari host SSO (auth.menpan.go.id -> .menpan.go.id).
    sso_host = urllib.parse.urlsplit(cfg["logout_url"]).hostname or ""
    cfg["sso_cookie_domain"] = _env("SSO_COOKIE_DOMAIN") or (
        "." + sso_host.split(".", 1)[1] if sso_host.count(".") >= 2 else ""
    )
    app_host = urllib.parse.urlsplit(app_url).hostname or ""
    # Mode pengembangan harus dinyalakan sengaja DAN aplikasi memang dipasang di localhost.
    cfg["dev_login"] = _flag("DEV_LOGIN") and app_host in LOCAL_HOSTS
    cfg["dev_login_requested"] = _flag("DEV_LOGIN")
    return cfg


def sso_end_session(cfg, cookie_value):
    """Akhiri sesi SSO dari sisi server.

    Alamat logout SSO hanya membalas JSON dan tidak mengarahkan kembali ke
    aplikasi, jadi browser tidak dikirim ke sana. Server yang memanggilnya,
    dengan cookie sesi SSO milik Pengguna. Gagal di sini tidak menggagalkan keluar.
    """
    req = urllib.request.Request(
        cfg["logout_url"],
        headers={"Accept": "application/json",
                 "Cookie": "%s=%s" % (cfg["sso_cookie"], cookie_value)},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except (urllib.error.URLError, OSError, ValueError) as exc:
        log.warning("Sesi SSO tidak bisa diakhiri: %s", exc)
        return False


def parse_networks(value):
    """'192.168.66.77, 10.0.0.0/8' -> daftar jaringan. Isian yang salah ditolak keras."""
    nets = []
    for part in (value or "").split(","):
        part = part.strip()
        if part:
            try:
                nets.append(ipaddress.ip_network(part, strict=False))
            except ValueError:
                raise RuntimeError("TRUSTED_PROXY_IPS berisi alamat yang tidak sah: %r" % part)
    return nets


class TrustedProxyFix:
    """ProxyFix yang hanya berlaku untuk permintaan dari reverse proxy yang dikenal.

    Permintaan yang datang langsung (melewati proxy) tetap dilayani, tetapi header
    X-Forwarded-* miliknya diabaikan, jadi alamat IP dan skemanya tidak bisa dipalsukan.
    Daftar kosong berarti semua sumber dipercaya (perilaku lama).
    """

    def __init__(self, wsgi_app, networks):
        from werkzeug.middleware.proxy_fix import ProxyFix
        self.direct = wsgi_app
        self.proxied = ProxyFix(wsgi_app, x_for=1, x_proto=1, x_host=1)
        self.networks = list(networks)

    def trusted(self, addr):
        if not self.networks:
            return True
        try:
            ip = ipaddress.ip_address((addr or "").split("%", 1)[0])
        except ValueError:
            return False
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        return any(ip in net for net in self.networks)

    def __call__(self, environ, start_response):
        if self.trusted(environ.get("REMOTE_ADDR")):
            return self.proxied(environ, start_response)
        return self.direct(environ, start_response)


# ── PKCE ─────────────────────────────────────────

def _b64url(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def make_verifier():
    return _b64url(secrets.token_bytes(48))


def make_challenge(verifier):
    return _b64url(hashlib.sha256(verifier.encode("ascii")).digest())


# ── HTTP ke SSO ──────────────────────────────────

def http_json(url, payload=None, bearer=None, timeout=15):
    """POST JSON (bila ada payload) atau GET; mengembalikan (status, dict)."""
    headers = {"Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, body = resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        status, body = exc.code, exc.read()
    except (urllib.error.URLError, OSError) as exc:
        raise SsoError("Tidak dapat menghubungi server SSO.") from exc
    try:
        parsed = json.loads(body.decode("utf-8") or "{}")
    except ValueError:
        parsed = {}
    return status, parsed if isinstance(parsed, dict) else {}


def exchange_code(cfg, code, verifier):
    status, body = http_json(cfg["token_url"], {
        "grant_type": "authorization_code",
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "code": code,
        "redirect_uri": cfg["redirect_uri"],
        "code_verifier": verifier,
    })
    if status >= 400 or not body.get("access_token"):
        log.error("Penukaran kode SSO gagal: status=%s error=%s", status, body.get("error"))
        raise SsoError("Proses masuk melalui SSO gagal. Silakan coba lagi.")
    return body["access_token"]


def fetch_userinfo(cfg, access_token):
    status, body = http_json(cfg["userinfo_url"], bearer=access_token)
    if status >= 400 or not body.get("sub"):
        log.error("Pengambilan profil SSO gagal: status=%s", status)
        raise SsoError("Tidak dapat mengambil profil dari SSO. Silakan coba lagi.")
    return body


def email_allowed(cfg, email):
    if not email or "@" not in email:
        return False
    return email.rsplit("@", 1)[1].lower() in cfg["allowed_domains"]


# ── Sesi ─────────────────────────────────────────

def current_user():
    """Pengguna dari sesi, atau None bila tidak ada atau sudah lewat batas waktu."""
    user = session.get("user")
    if not user:
        return None
    if time.time() > session.get("expires_at", 0):
        session.clear()
        return None
    return user


def is_admin(user):
    """Pengelola adalah Pengguna yang emailnya terdaftar di ADMIN_EMAILS."""
    if not user:
        return False
    from flask import current_app
    return (user.get("email") or "").lower() in current_app.config.get("ADMIN_EMAILS", ())


def safe_next(target):
    """Hanya izinkan alamat di dalam aplikasi ini sebagai tujuan setelah masuk."""
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return None


def start_session(cfg, user):
    session.clear()
    session["user"] = user
    session["expires_at"] = time.time() + cfg["session_hours"] * 3600
    session.permanent = True


def record_usage(event, user, tool=None, detail=None):
    """Catatan Pemakaian: siapa, peristiwa apa, Tool apa. Tanpa nama atau isi berkas.

    Pengunjung (tanpa sesi) dicatat sebagai "pengunjung", tanpa email dan tanpa alamat IP.
    """
    who = (user or {}).get("email") or ("pengunjung" if user is None else "-")
    line = "event=%s user=%s tool=%s" % (event, who, tool or "-")
    if detail:
        line += " hasil=%s" % detail
    usage_log.info(line)


def _request_is_local():
    return (request.host or "").rsplit(":", 1)[0] in LOCAL_HOSTS or request.host in LOCAL_HOSTS


def _wants_json():
    if request.method != "GET":
        return True
    return request.accept_mimetypes.best == "application/json"


# ── Pemasangan ke aplikasi ───────────────────────

def init_auth(app):
    cfg = load_config()
    app.config["AUTH"] = cfg

    secret = _env("SECRET_KEY")
    if not secret:
        if not cfg["dev_login"]:
            raise RuntimeError(
                "SECRET_KEY belum diisi. Salin .env.example menjadi .env lalu isi SECRET_KEY "
                "(atau nyalakan DEV_LOGIN=true untuk pengembangan di localhost)."
            )
        secret = secrets.token_hex(32)
        log.warning("SECRET_KEY kosong: memakai kunci acak sementara (sesi hilang saat restart).")
    app.secret_key = secret

    app.config.update(
        SESSION_COOKIE_NAME="tools_panrb_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=cfg["app_url"].startswith("https://"),
        PERMANENT_SESSION_LIFETIME=timedelta(hours=cfg["session_hours"]),
        # Batas waktu sesi bersifat mutlak sejak masuk, tidak diperpanjang tiap permintaan.
        SESSION_REFRESH_EACH_REQUEST=False,
    )

    if _flag("TRUST_PROXY"):
        proxies = parse_networks(_env("TRUSTED_PROXY_IPS"))
        if not proxies:
            log.warning(
                "TRUST_PROXY aktif tanpa TRUSTED_PROXY_IPS: header X-Forwarded-* dipercaya dari "
                "siapa pun. Isi TRUSTED_PROXY_IPS dengan alamat reverse proxy."
            )
        app.wsgi_app = TrustedProxyFix(app.wsgi_app, proxies)

    if cfg["dev_login"]:
        log.warning("DEV_LOGIN aktif: siapa pun di localhost bisa masuk tanpa SSO. Jangan dipakai di produksi.")
    elif cfg["dev_login_requested"]:
        log.warning("DEV_LOGIN diabaikan karena APP_URL bukan localhost.")
    if not cfg["sso_configured"]:
        log.warning("SSO belum dikonfigurasi (SSO_CLIENT_ID/SSO_CLIENT_SECRET kosong): semua Tool tertutup.")

    # Catatan Pemakaian selalu ke stderr (ditangkap gunicorn/Docker), dan ke berkas bila diminta.
    if not usage_log.handlers:
        fmt = logging.Formatter("%(asctime)s usage %(message)s")
        stream = logging.StreamHandler()
        stream.setFormatter(fmt)
        usage_log.addHandler(stream)
        usage_file = _env("USAGE_LOG_FILE")
        if usage_file:
            # Satu berkas per bulan, disimpan paling lama satu tahun (usage_stats).
            from usage_stats import MonthlyUsageHandler
            file_handler = MonthlyUsageHandler(usage_file)
            file_handler.setFormatter(fmt)
            usage_log.addHandler(file_handler)
    app.config["USAGE_LOG_FILE"] = _env("USAGE_LOG_FILE")
    app.config["ADMIN_EMAILS"] = cfg["admin_emails"]
    usage_log.setLevel(logging.INFO)
    usage_log.propagate = False

    # Tool yang memproses di server = Tool yang alamatnya menerima POST.
    def server_tool_paths():
        cached = app.config.get("_SERVER_TOOL_PATHS")
        if cached is None:
            cached = {
                rule.rule for rule in app.url_map.iter_rules()
                if "POST" in rule.methods and rule.rule in TOOLS_BY_PATH
            }
            app.config["_SERVER_TOOL_PATHS"] = cached
        return cached

    @app.context_processor
    def inject_auth():
        cat, tool = TOOLS_BY_PATH.get(request.path, (None, None))
        return {
            "tool_categories": TOOL_CATEGORIES,
            "tool_count": TOOL_COUNT,
            "current_user": current_user(),
            "current_tool": tool,
            "current_category": cat,
            "sso_configured": cfg["sso_configured"],
            "is_admin": is_admin(current_user()),
            "public_tools": {
                tool["id"]: tool for path, (_, tool) in TOOLS_BY_PATH.items()
                if path in PUBLIC_TOOL_PATHS
            },
        }

    @app.before_request
    def require_login():
        if request.endpoint in PUBLIC_ENDPOINTS or request.path in PUBLIC_TOOL_PATHS:
            return None
        if current_user():
            return None
        if _wants_json():
            return jsonify(
                error="Sesi Anda sudah berakhir. Muat ulang halaman untuk masuk kembali.",
                login_required=True,
            ), 401
        flash("Silakan masuk terlebih dahulu untuk membuka halaman tersebut.", "info")
        return redirect(url_for("landing", next=request.full_path.rstrip("?")))

    # Header keamanan. CSP sengaja longgar untuk skrip dan gaya di dalam HTML
    # (banyak Tool memakai onclick dan <script> langsung), tetapi semua sumber
    # harus dari aplikasi ini sendiri dan halaman tidak boleh dibingkai.
    csp = "; ".join([
        "default-src 'self'",
        "script-src 'self' 'unsafe-inline'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "media-src 'self' blob:",
        "font-src 'self'",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ])
    secure_site = cfg["app_url"].startswith("https://")

    @app.after_request
    def security_headers(response):
        h = response.headers
        h.setdefault("Content-Security-Policy", csp)
        h.setdefault("X-Frame-Options", "DENY")
        h.setdefault("X-Content-Type-Options", "nosniff")
        h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if secure_site:
            # Hanya host ini; subdomain lain menpan.go.id tidak ikut terkunci ke HTTPS.
            h.setdefault("Strict-Transport-Security", "max-age=31536000")
        return response

    @app.after_request
    def log_tool_usage(response):
        if response.status_code == 200 and request.path in TOOLS_BY_PATH:
            user = current_user()
            if user or request.path in PUBLIC_TOOL_PATHS:
                is_server_tool = request.path in server_tool_paths()
                if request.method == "POST":
                    record_usage("proses", user, request.path, g.get("usage_detail"))
                elif request.method == "GET" and not is_server_tool:
                    record_usage("buka", user, request.path)
        return response

    # ── Halaman ──────────────────────────────────

    @app.route("/")
    def landing():
        if current_user():
            return redirect(url_for("beranda"))
        return render_template(
            "landing.html",
            next_url=safe_next(request.args.get("next")),
            sso_configured=cfg["sso_configured"],
            dev_login=cfg["dev_login"] and _request_is_local(),
            allowed_domains=cfg["allowed_domains"],
        )

    @app.route("/tools")
    def beranda():
        return render_template("index.html")

    @app.route("/healthz")
    def healthz():
        return {"status": "ok"}

    # ── Alur masuk dan keluar ────────────────────

    @app.route("/login")
    def login():
        next_url = safe_next(request.args.get("next"))
        if current_user():
            return redirect(next_url or url_for("beranda"))
        if not cfg["sso_configured"]:
            flash("SSO belum dikonfigurasi. Hubungi pengelola aplikasi.", "error")
            return redirect(url_for("landing"))

        state = secrets.token_urlsafe(24)
        verifier = make_verifier()
        session["oauth"] = {"state": state, "verifier": verifier, "next": next_url}
        params = {
            "response_type": "code",
            "client_id": cfg["client_id"],
            "redirect_uri": cfg["redirect_uri"],
            "scope": cfg["scopes"],
            "state": state,
            "nonce": secrets.token_urlsafe(16),
            "code_challenge": make_challenge(verifier),
            "code_challenge_method": "S256",
        }
        return redirect(cfg["authorize_url"] + "?" + urllib.parse.urlencode(params))

    @app.route("/callback")
    def callback():
        pending = session.pop("oauth", None)

        def fail(message):
            flash(message, "error")
            return redirect(url_for("landing"))

        if request.args.get("error"):
            log.warning("SSO mengembalikan error: %s", request.args.get("error"))
            return fail("Proses masuk dibatalkan atau ditolak oleh SSO.")
        code, state = request.args.get("code"), request.args.get("state")
        if not pending or not code or not state:
            return fail("Proses masuk tidak lengkap. Silakan mulai lagi.")
        if not secrets.compare_digest(state, pending["state"]):
            log.warning("State SSO tidak cocok.")
            return fail("Proses masuk tidak valid. Silakan mulai lagi.")

        try:
            access_token = exchange_code(cfg, code, pending["verifier"])
            info = fetch_userinfo(cfg, access_token)
        except SsoError as exc:
            return fail(str(exc))

        email = (info.get("email") or "").strip().lower()
        if not email_allowed(cfg, email):
            log.warning("Masuk SSO ditolak (domain email tidak diizinkan): %s", email or info.get("sub"))
            return fail("Akun ini tidak memiliki akses ke Tools PANRB.")

        user = {
            "sub": str(info["sub"]),
            "email": email,
            "name": info.get("name") or info.get("preferred_username") or email.split("@")[0],
        }
        start_session(cfg, user)
        record_usage("masuk", user)
        return redirect(pending.get("next") or url_for("beranda"))

    @app.route("/dev-login", methods=["POST"])
    def dev_login():
        if not (cfg["dev_login"] and _request_is_local()):
            return jsonify(error="Tidak tersedia."), 404
        user = {"sub": "dev", "email": "pengembang@menpan.go.id", "name": "Pengembang Lokal"}
        start_session(cfg, user)
        session["dev"] = True
        record_usage("masuk-dev", user)
        return redirect(safe_next(request.form.get("next")) or url_for("beranda"))

    @app.route("/logout", methods=["POST"])
    def logout():
        user = session.get("user")
        was_dev = session.get("dev")
        session.clear()
        if user:
            record_usage("keluar", user)
        flash("Anda sudah keluar.", "info")
        resp = redirect(url_for("landing"))
        sso_cookie = request.cookies.get(cfg["sso_cookie"])
        if user and not was_dev and cfg["sso_configured"] and cfg["logout_url"] and sso_cookie:
            # Akhiri juga sesi SSO, lalu hapus cookie-nya dari browser.
            sso_end_session(cfg, sso_cookie)
            # Nama host dari APP_URL, bukan dari permintaan: tidak bergantung pada header proxy.
            host = urllib.parse.urlsplit(cfg["app_url"]).hostname or ""
            domain = cfg["sso_cookie_domain"]
            if domain and ("." + host).endswith(domain):
                resp.delete_cookie(cfg["sso_cookie"], path="/", domain=domain)
        return resp

    return cfg
