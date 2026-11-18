"""Tool Publik Verifikasi Esign: mesin verifikasi dan aksesnya bagi Pengunjung.

PKI di sini tiruan: satu induk, satu penerbit, beberapa penanda tangan.
Tidak ada pengujian yang memakai jaringan.
"""
import datetime
import io
import logging

import pytest

pytest.importorskip("pyhanko")

import pymupdf as fitz
from asn1crypto import keys as akeys
from asn1crypto import x509 as ax509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import signers
from pyhanko_certvalidator.registry import SimpleCertificateStore

import auth
import esign_verify as ev
import routes.esign_tools as esign_tools
from app import app as real_app

NOW = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
DAY = datetime.timedelta(days=1)
NIK = "3174012345670001"
EMAIL = "budi.rahasia@menpan.go.id"


def make_cert(cn, org, issuer=None, ca=False, crl_url=None, extra_subject=()):
    key = rsa.generate_private_key(65537, 2048)
    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "ID"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, org),
        x509.NameAttribute(NameOID.COMMON_NAME, cn),
        *extra_subject,
    ])
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer[0].subject if issuer else subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(NOW - 30 * DAY)
        .not_valid_after(NOW + 365 * DAY)
        .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(not ca, not ca, False, False, False, ca, ca, False, False),
            critical=True,
        )
    )
    if crl_url:
        builder = builder.add_extension(
            x509.CRLDistributionPoints([x509.DistributionPoint(
                full_name=[x509.UniformResourceIdentifier(crl_url)],
                relative_name=None, reasons=None, crl_issuer=None,
            )]),
            critical=False,
        )
    return builder.sign(issuer[1] if issuer else key, hashes.SHA256()), key


def asn1(cert):
    return ax509.Certificate.load(cert.public_bytes(serialization.Encoding.DER))


def make_signer(pair, chain=()):
    cert, key = pair
    info = akeys.PrivateKeyInfo.load(key.private_bytes(
        serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    return signers.SimpleSigner(
        signing_cert=asn1(cert), signing_key=info,
        cert_registry=SimpleCertificateStore.from_certs([asn1(c) for c in chain]),
    )


def blank_pdf():
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "Surat Keputusan")
    return doc.tobytes()


def sign(pdf, signer, field):
    out = io.BytesIO()
    signers.sign_pdf(
        IncrementalPdfFileWriter(io.BytesIO(pdf)),
        signers.PdfSignatureMetadata(field_name=field), signer=signer, output=out,
    )
    return out.getvalue()


def make_crl(issuer, serial, when):
    builder = (
        x509.CertificateRevocationListBuilder()
        .issuer_name(issuer[0].subject)
        .last_update(NOW - datetime.timedelta(hours=1))
        .next_update(NOW + 7 * DAY)
        .add_revoked_certificate(
            x509.RevokedCertificateBuilder().serial_number(serial).revocation_date(when).build()
        )
    )
    return builder.sign(issuer[1], hashes.SHA256()).public_bytes(serialization.Encoding.DER)


@pytest.fixture(scope="module")
def pki():
    root = make_cert("Root CA Uji", "Induk Uji", ca=True)
    psre = make_cert("PSrE Uji", "Balai Uji", issuer=root, ca=True)
    budi = make_cert("Budi Santoso", "Kementerian Uji", issuer=psre, extra_subject=(
        x509.NameAttribute(NameOID.SERIAL_NUMBER, NIK),
        x509.NameAttribute(NameOID.EMAIL_ADDRESS, EMAIL),
    ))
    siti = make_cert("Siti Aminah", "Kementerian Uji", issuer=psre,
                     crl_url="http://crl.invalid/uji.crl")
    sendiri = make_cert("Tanda Sendiri", "Pribadi")
    signed = sign(blank_pdf(), make_signer(budi, [psre[0]]), "Sig1")
    return {
        "root": root, "psre": psre, "budi": budi, "siti": siti,
        "trust": {"psre": [asn1(root[0])], "global": []},
        "signed": signed,
        "signed_twice": sign(signed, make_signer(budi, [psre[0]]), "Sig2"),
        "signed_siti": sign(blank_pdf(), make_signer(siti, [psre[0]]), "Sig1"),
        "self_signed": sign(blank_pdf(), make_signer(sendiri), "Sig1"),
    }


def one(result):
    assert len(result["tte"]) == 1
    return result["tte"][0]


# ── Hasil Verifikasi ─────────────────────────────

def test_sah_psre(pki):
    result = ev.verify_pdf(pki["signed"], trust=pki["trust"])
    tte = one(result)
    assert tte["hasil"] == ev.SAH_PSRE and result["ringkasan"] == ev.SAH_PSRE
    assert tte["nama"] == "Budi Santoso"
    assert tte["instansi"] == "Kementerian Uji"
    assert tte["penerbit"] == "PSrE Uji"
    assert tte["waktu"].endswith("WIB") and tte["waktu_sumber"] == "jam-penanda"


def test_sah_penerbit_global(pki):
    trust = {"psre": [], "global": pki["trust"]["psre"]}
    tte = one(ev.verify_pdf(pki["signed"], trust=trust))
    assert tte["hasil"] == ev.SAH_GLOBAL
    assert "bukan dari PSrE" in tte["keterangan"][0]


def test_psre_diutamakan_bila_ada_di_dua_daftar(pki):
    trust = {"psre": pki["trust"]["psre"], "global": pki["trust"]["psre"]}
    assert one(ev.verify_pdf(pki["signed"], trust=trust))["hasil"] == ev.SAH_PSRE


def test_utuh_penerbit_tidak_dikenal(pki):
    result = ev.verify_pdf(pki["signed"], trust={"psre": [], "global": []})
    assert one(result)["hasil"] == ev.UTUH
    assert result["daftar_kosong"] is True


def test_sertifikat_buatan_sendiri(pki):
    tte = one(ev.verify_pdf(pki["self_signed"], trust=pki["trust"]))
    assert tte["hasil"] == ev.UTUH and "dibuat sendiri" in tte["alasan"]


def test_tte_kedua_bukan_perubahan_isi(pki):
    result = ev.verify_pdf(pki["signed_twice"], trust=pki["trust"])
    assert [t["hasil"] for t in result["tte"]] == [ev.SAH_PSRE, ev.SAH_PSRE]
    assert all(t["keterangan"] == [] or "pencabutan" in t["keterangan"][0] for t in result["tte"])
    assert not any("formulir" in k for t in result["tte"] for k in t["keterangan"])


def test_isi_diubah_setelah_tte(pki, tmp_path):
    path = tmp_path / "ubah.pdf"
    path.write_bytes(pki["signed"])
    doc = fitz.open(str(path))
    doc[0].insert_text((72, 200), "Kalimat susulan")
    doc.saveIncr()
    doc.close()
    tte = one(ev.verify_pdf(path.read_bytes(), trust=pki["trust"]))
    assert tte["hasil"] == ev.TIDAK_SAH and "diubah" in tte["alasan"]


def test_tte_rusak(pki):
    data = bytearray(pki["signed"])
    at = data.find(b"Surat")
    data[at:at + 5] = b"Sirat"
    tte = one(ev.verify_pdf(bytes(data), trust=pki["trust"]))
    assert tte["hasil"] == ev.TIDAK_SAH and "rusak" in tte["alasan"]


def test_ringkasan_mengambil_hasil_terburuk(pki, tmp_path):
    path = tmp_path / "dua.pdf"
    path.write_bytes(pki["signed_twice"])
    doc = fitz.open(str(path))
    doc[0].insert_text((72, 200), "Kalimat susulan")
    doc.saveIncr()
    doc.close()
    result = ev.verify_pdf(path.read_bytes(), trust=pki["trust"])
    assert result["ringkasan"] == ev.TIDAK_SAH
    assert result["hitung"] == {ev.TIDAK_SAH: 2}


def test_tanpa_tte():
    result = ev.verify_pdf(blank_pdf(), trust={"psre": [], "global": []})
    assert result["tte"] == [] and result["ringkasan"] is None


@pytest.mark.parametrize("data", [b"bukan pdf", b"%PDF-1.7 rusak total"])
def test_berkas_tidak_terbaca(data):
    with pytest.raises(ev.EsignError):
        ev.verify_pdf(data, trust={"psre": [], "global": []})


# ── Pencabutan ───────────────────────────────────

def test_dicabut_sebelum_tanda_tangan(pki):
    crl = make_crl(pki["psre"], pki["siti"][0].serial_number, NOW - 2 * DAY)
    tte = one(ev.verify_pdf(pki["signed_siti"], trust=pki["trust"], extra_crls=[crl]))
    assert tte["hasil"] == ev.TIDAK_SAH and "dicabut" in tte["alasan"]


def test_dicabut_setelah_tanda_tangan_tetap_sah(pki):
    crl = make_crl(pki["psre"], pki["siti"][0].serial_number, NOW + datetime.timedelta(hours=1))
    tte = one(ev.verify_pdf(pki["signed_siti"], trust=pki["trust"], extra_crls=[crl]))
    assert tte["hasil"] == ev.SAH_PSRE


def test_pencabutan_tidak_bisa_diperiksa_tetap_sah(pki, monkeypatch):
    monkeypatch.setattr(ev, "REVOCATION_TIMEOUT", 0.5)
    tte = one(ev.verify_pdf(pki["signed_siti"], trust=pki["trust"]))
    assert tte["hasil"] == ev.SAH_PSRE
    assert any("pencabutan" in k and "tidak dapat diperiksa" in k for k in tte["keterangan"])


# ── Data pribadi ─────────────────────────────────

def test_nomor_identitas_dan_email_tidak_pernah_keluar(pki):
    result = ev.verify_pdf(pki["signed"], trust=pki["trust"])
    assert NIK not in repr(result) and EMAIL not in repr(result)


# ── Akses Pengunjung ─────────────────────────────

@pytest.fixture
def client(pki, monkeypatch):
    real_app.config["TESTING"] = True
    monkeypatch.setattr(ev, "load_trust", lambda trust_dir=None: pki["trust"])
    esign_tools._hits.clear()
    with real_app.test_client() as c:
        yield c


@pytest.fixture
def usage():
    records = []

    class Handler(logging.Handler):
        def emit(self, record):
            records.append(record.getMessage())

    handler = Handler()
    auth.usage_log.addHandler(handler)
    yield records
    auth.usage_log.removeHandler(handler)


def upload(client, data, name="surat.pdf"):
    return client.post("/verifikasi-esign", data={"files": (io.BytesIO(data), name)},
                       content_type="multipart/form-data")


def login(client):
    with client.session_transaction() as sess:
        sess["user"] = {"sub": "u-1", "name": "Sari Dewi", "email": "sari@menpan.go.id"}
        sess["expires_at"] = 4102444800


def test_pengunjung_membuka_halaman_tanpa_sidebar(client):
    resp = client.get("/verifikasi-esign")
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "Verifikasi Esign" in html and 'id="sidebar"' not in html
    assert "Masuk dengan SSO" in html


def test_pengguna_membuka_halaman_dengan_sidebar(client):
    login(client)
    html = client.get("/verifikasi-esign").get_data(as_text=True)
    assert 'id="sidebar"' in html and "Masuk dengan SSO" not in html


def test_tool_lain_tetap_terkunci(client):
    assert client.get("/pdf/sign").status_code == 302
    assert client.post("/pdf/merge", headers={"Accept": "application/json"}).status_code == 401


def test_pengunjung_memverifikasi_dan_tercatat_tanpa_identitas(client, pki, usage):
    resp = upload(client, pki["signed"], name="SK-rahasia-budi.pdf")
    body = resp.get_json()
    assert resp.status_code == 200 and body["ringkasan"] == ev.SAH_PSRE
    assert "Budi Santoso" in body["html"] and "Sah (PSrE)" in body["html"]
    assert NIK not in body["html"] and EMAIL not in body["html"]
    assert usage == ["event=proses user=pengunjung tool=/verifikasi-esign hasil=sah-psre:1"]


def test_pengguna_tercatat_dengan_email(client, pki, usage):
    login(client)
    upload(client, blank_pdf())
    assert usage == ["event=proses user=sari@menpan.go.id tool=/verifikasi-esign hasil=tanpa-tte"]


def test_tanpa_tte_menjelaskan_gambar_tanda_tangan(client):
    html = upload(client, blank_pdf()).get_json()["html"]
    assert "Tidak ada TTE" in html and "bukan TTE" in html


def test_batas_laju_hanya_untuk_pengunjung(client):
    for _ in range(esign_tools.RATE_LIMIT):
        assert upload(client, blank_pdf()).status_code == 200
    assert upload(client, blank_pdf()).status_code == 429
    login(client)
    assert upload(client, blank_pdf()).status_code == 200


def test_berkas_ditolak(client, usage):
    assert client.post("/verifikasi-esign", data={}).status_code == 400
    assert upload(client, b"bukan pdf").status_code == 400
    besar = b"%PDF-1.7\n" + b"0" * (esign_tools.MAX_BYTES + 1)
    assert upload(client, besar).status_code == 413
    two = {"files": [(io.BytesIO(blank_pdf()), "a.pdf"), (io.BytesIO(blank_pdf()), "b.pdf")]}
    resp = client.post("/verifikasi-esign", data=two, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert usage == []   # proses yang gagal tidak masuk Catatan Pemakaian
