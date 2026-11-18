
try:  # .env opsional; di produksi variabel lingkungan biasanya diisi oleh Docker/systemd.
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from flask import Flask

from auth import init_auth

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB max upload

# Landing Page, Beranda, alur SSO, penjaga login, dan Catatan Pemakaian.
init_auth(app)


@app.errorhandler(413)
def too_large(e):
    return {"error": "Berkas terlalu besar. Ukuran maksimum 100 MB."}, 413


@app.errorhandler(500)
def server_error(e):
    return {"error": "Terjadi kesalahan di server. Silakan coba lagi."}, 500


# Register blueprints
from routes.convert_tools import bp as convert_bp
from routes.pdf_tools import bp as pdf_bp
from routes.image_tools import bp as image_bp
from routes.text_tools import bp as text_bp
from routes.calculator_tools import bp as calc_bp
from routes.qr_tools import bp as qr_bp
from routes.security_tools import bp as security_bp
from routes.spreadsheet_tools import bp as spreadsheet_bp
from routes.dev_tools import bp as dev_bp
from routes.archive_tools import bp as archive_bp
from routes.media_tools import bp as media_bp
from routes.esign_tools import bp as esign_bp
from routes.admin_tools import bp as admin_bp

app.register_blueprint(convert_bp, url_prefix="/convert")
app.register_blueprint(pdf_bp, url_prefix="/pdf")
app.register_blueprint(image_bp, url_prefix="/image")
app.register_blueprint(text_bp, url_prefix="/text")
app.register_blueprint(calc_bp, url_prefix="/calc")
app.register_blueprint(qr_bp, url_prefix="/qr")
app.register_blueprint(security_bp, url_prefix="/security")
app.register_blueprint(spreadsheet_bp, url_prefix="/spreadsheet")
app.register_blueprint(dev_bp, url_prefix="/dev")
app.register_blueprint(archive_bp, url_prefix="/archive")
app.register_blueprint(media_bp, url_prefix="/media")
app.register_blueprint(admin_bp)  # halaman Pengelola, bukan Tool
app.register_blueprint(esign_bp)  # Tool Publik, alamatnya /verifikasi-esign

if __name__ == "__main__":
    import os
    # Mode debug hanya bila diminta: debugger Werkzeug tidak boleh terbuka di server bersama.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", "5002")))
