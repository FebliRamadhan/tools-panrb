import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Konfigurasi untuk aplikasi utama yang diimpor pengujian: SSO terkonfigurasi, bukan mode pengembangan.
os.environ.update({
    "SECRET_KEY": "test-secret",
    "APP_URL": "https://tools.example.test",
    "SSO_CLIENT_ID": "client-abc",
    "SSO_CLIENT_SECRET": "secret-xyz",
    "SSO_BASE_URL": "https://sso.example.test",
    "ALLOWED_EMAIL_DOMAINS": "menpan.go.id",
    "DEV_LOGIN": "false",
})
for name in ("SSO_AUTHORIZE_URL", "SSO_TOKEN_URL", "SSO_USERINFO_URL", "SSO_LOGOUT_URL",
             "SSO_REDIRECT_URI", "USAGE_LOG_FILE", "TRUST_PROXY", "SESSION_HOURS"):
    os.environ.pop(name, None)
