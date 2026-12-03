"""Membuat berkas contoh untuk tangkapan layar Manual Book (dijalankan di kontainer)."""
import datetime
import io
import os
import subprocess
import zipfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = "/tmp/contoh"
os.makedirs(OUT, exist_ok=True)


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def pdf(name, title, pages=3):
    c = canvas.Canvas(f"{OUT}/{name}", pagesize=A4)
    w, h = A4
    for i in range(1, pages + 1):
        c.setFont("Helvetica-Bold", 18)
        c.drawString(72, h - 90, title)
        c.setFont("Helvetica", 11)
        c.drawString(72, h - 115, f"Dokumen contoh untuk Manual Book Tools PANRB - halaman {i} dari {pages}")
        y = h - 160
        for n in range(18):
            c.drawString(72, y, f"{n + 1}. Baris isi contoh. Dokumen ini bukan naskah dinas dan tidak memuat data asli.")
            y -= 22
        c.showPage()
    c.save()


pdf("laporan-bagian-1.pdf", "CONTOH Laporan Kegiatan - Bagian 1", 3)
pdf("laporan-bagian-2.pdf", "CONTOH Laporan Kegiatan - Bagian 2", 2)
pdf("lampiran.pdf", "CONTOH Lampiran", 1)
pdf("dokumen-contoh.pdf", "CONTOH Dokumen", 6)

# PDF besar (berisi foto) untuk Kompres PDF
img = Image.effect_noise((1600, 1200), 60).convert("RGB")
img = Image.merge("RGB", (img.split()[0], img.filter(ImageFilter.GaussianBlur(3)).split()[0], img.split()[0]))
img.save(f"{OUT}/_foto.jpg", quality=95)
c = canvas.Canvas(f"{OUT}/laporan-bergambar.pdf", pagesize=A4)
for i in range(4):
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 780, f"CONTOH Laporan Bergambar - halaman {i + 1}")
    c.drawImage(f"{OUT}/_foto.jpg", 72, 300, width=450, height=440)
    c.showPage()
c.save()

# PDF hasil pindai (hanya gambar) untuk OCR PDF
scan = Image.new("RGB", (1240, 1754), "white")
d = ImageDraw.Draw(scan)
d.text((120, 140), "CONTOH SURAT HASIL PINDAI", font=font(44), fill="black")
for n in range(14):
    d.text((120, 260 + n * 70), f"Baris ke-{n + 1}: teks ini berupa gambar dan belum bisa dicari.", font=font(30), fill="black")
scan = scan.rotate(0.6, fillcolor="white").filter(ImageFilter.GaussianBlur(0.6))
scan.save(f"{OUT}/surat-hasil-pindai.pdf", resolution=150)

# Gambar untuk Berkas ke PDF
for n, color in ((1, (30, 90, 160)), (2, (200, 120, 30))):
    im = Image.new("RGB", (1200, 900), color)
    ImageDraw.Draw(im).text((80, 400), f"CONTOH Foto Kegiatan {n}", font=font(72), fill="white")
    im.save(f"{OUT}/foto-kegiatan-{n}.jpg", quality=92)

# Foto besar untuk Kompres / Ubah Ukuran Gambar
grad = Image.linear_gradient("L").resize((4000, 3000))
big = Image.merge("RGB", (grad, Image.linear_gradient("L").rotate(90).resize((4000, 3000)), grad.point(lambda v: 255 - v)))
ImageDraw.Draw(big).text((200, 1300), "CONTOH Foto Resolusi Tinggi", font=font(200), fill="white")
big.save(f"{OUT}/foto-resolusi-tinggi.jpg", quality=97)

# Objek berlatar untuk Hapus Latar
obj = Image.new("RGB", (1200, 900), (120, 170, 120))
d = ImageDraw.Draw(obj)
for x in range(0, 1200, 60):
    d.line([(x, 0), (x + 300, 900)], fill=(100, 150, 100), width=12)
d.ellipse((380, 180, 820, 620), fill=(220, 60, 60), outline=(120, 20, 20), width=8)
d.rectangle((560, 600, 640, 820), fill=(90, 60, 30))
obj.save(f"{OUT}/objek-berlatar.jpg", quality=92)

# Gambar tanda tangan transparan
sig = Image.new("RGBA", (600, 220), (0, 0, 0, 0))
d = ImageDraw.Draw(sig)
pts = [(30, 150), (90, 60), (130, 170), (180, 70), (230, 160), (300, 80), (360, 150), (430, 90), (560, 130)]
d.line(pts, fill=(20, 40, 120, 255), width=9, joint="curve")
d.line([(60, 185), (540, 175)], fill=(20, 40, 120, 255), width=5)
sig.save(f"{OUT}/gambar-tanda-tangan.png")

# Dokumen Word
import docx
doc = docx.Document()
doc.add_heading("CONTOH Nota Kegiatan", 1)
for n in range(6):
    doc.add_paragraph(f"Paragraf contoh ke-{n + 1}. Dokumen ini dibuat hanya untuk Manual Book.")
doc.save(f"{OUT}/nota-kegiatan.docx")

# Buku kerja Excel
import openpyxl
for name, sheet, rows in (
    ("rekap-januari.xlsx", "Januari", 25),
    ("rekap-februari.xlsx", "Februari", 25),
):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet
    ws.append(["No", "Unit Kerja", "Kegiatan", "Peserta", "Anggaran (Rp)", "Status"])
    for i in range(1, rows + 1):
        ws.append([i, f"Unit Contoh {i % 5 + 1}", f"Kegiatan contoh {i}", 10 + i, 1_500_000 + i * 125_000,
                   "Selesai" if i % 3 else "Berjalan"])
    ws2 = wb.create_sheet("Ringkasan")
    ws2.append(["Uraian", "Nilai"])
    ws2.append(["Jumlah kegiatan", rows])
    wb.save(f"{OUT}/{name}")

# Video dan audio
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100", "-t", "20",
                "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-c:a", "aac", "-pix_fmt", "yuv420p",
                f"{OUT}/rekaman-rapat.mp4"], check=True)

# Berkas teks untuk Bandingkan Teks / ZIP
open(f"{OUT}/catatan.txt", "w").write("Catatan contoh untuk Manual Book.\n")

# PDF ber-TTE uji (sertifikat buatan sendiri -> "Utuh, penerbit tidak dikenal")
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
subject = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "Contoh Penanda Tangan"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Instansi Contoh"),
    x509.NameAttribute(NameOID.COUNTRY_NAME, "ID"),
])
now = datetime.datetime.now(datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject)
        .public_key(key.public_key()).serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1)).not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.KeyUsage(True, True, False, False, False, False, False, False, False), critical=True)
        .sign(key, hashes.SHA256()))
open("/tmp/k.pem", "wb").write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                 serialization.NoEncryption()))
open("/tmp/c.pem", "wb").write(cert.public_bytes(serialization.Encoding.PEM))

from pyhanko.sign import signers
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter

signer = signers.SimpleSigner.load("/tmp/k.pem", "/tmp/c.pem")
with open(f"{OUT}/lampiran.pdf", "rb") as inf:
    w = IncrementalPdfFileWriter(inf)
    out = signers.sign_pdf(w, signers.PdfSignatureMetadata(field_name="TTE1"), signer=signer)
    open(f"{OUT}/dokumen-ber-tte-uji.pdf", "wb").write(out.getbuffer())

os.remove(f"{OUT}/_foto.jpg")
print(sorted(os.listdir(OUT)))
