import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Konfigurasi untuk aplikasi utama yang diimpor pengujian: SSO terkonfigurasi, bukan mode pengembangan.
# Semua variabel diisi eksplisit supaya .env lokal (yang dibaca app.py) tidak ikut memengaruhi pengujian.
os.environ.update({
    "SECRET_KEY": "test-secret",
    "APP_URL": "https://tools.example.test",
    "SSO_CLIENT_ID": "client-abc",
    "SSO_CLIENT_SECRET": "secret-xyz",
    "SSO_BASE_URL": "https://sso.example.test",
    "ALLOWED_EMAIL_DOMAINS": "menpan.go.id",
    "DEV_LOGIN": "false",
    "SSO_AUTHORIZE_URL": "https://sso.example.test/authorize",
    "SSO_TOKEN_URL": "https://sso.example.test/oauth/token",
    "SSO_USERINFO_URL": "https://sso.example.test/oauth/userinfo",
    "SSO_LOGOUT_URL": "https://sso.example.test/oauth/logout",
    "SSO_REDIRECT_URI": "https://tools.example.test/callback",
    "SSO_SCOPES": "openid profile email",
    "SESSION_HOURS": "8",
    "TRUST_PROXY": "false",
    "USAGE_LOG_FILE": "",
})
