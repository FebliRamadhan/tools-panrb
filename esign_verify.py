"""Mesin Tool Verifikasi Esign: memeriksa TTE di dalam sebuah PDF.

Istilah mengikuti CONTEXT.md. Untuk setiap TTE dihasilkan satu Hasil Verifikasi:

    sah-psre     Sah (PSrE)             utuh, sertifikat berinduk ke PSrE Indonesia
    sah-global   Sah (Penerbit Global)  utuh, sertifikat berinduk ke Penerbit Global
    utuh         Utuh, penerbit tidak dikenal
    tidak-sah    Tidak sah              isi diubah, TTE rusak, atau sertifikat dicabut

Modul ini tidak mengenal Flask dan tidak menyimpan berkas; semua bekerja di memori.
"""

import asyncio
import datetime
import glob
import hashlib
import io
import logging
import os
import re
import threading

SAH_PSRE = "sah-psre"
SAH_GLOBAL = "sah-global"
UTUH = "utuh"
TIDAK_SAH = "tidak-sah"

LABELS = {
    SAH_PSRE: "Sah (PSrE)",
    SAH_GLOBAL: "Sah (Penerbit Global)",
    UTUH: "Utuh, penerbit tidak dikenal",
    TIDAK_SAH: "Tidak sah",
}

# Urutan dari yang terbaik ke yang terburuk; ringkasan dokumen mengambil yang terburuk.
_ORDER = [SAH_PSRE, SAH_GLOBAL, UTUH, TIDAK_SAH]

TRUST_DIR = os.environ.get("ESIGN_TRUST_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "trust"
)
REVOCATION_TIMEOUT = float(os.environ.get("ESIGN_REVOCATION_TIMEOUT", "5"))

_PEM_RE = re.compile(
    rb"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", re.DOTALL
)

_trust_lock = threading.Lock()
_trust_cache = {}


class EsignError(Exception):
    """Berkas tidak bisa diperiksa; pesannya aman ditampilkan."""


# ── Daftar kepercayaan ───────────────────────────────

def _load_certs(folder):
    from asn1crypto import pem, x509

    certs = []
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        if not path.lower().endswith((".pem", ".crt", ".cer", ".der")):
            continue
        try:
            with open(path, "rb") as fh:
                raw = fh.read()
        except OSError:
            continue
        blocks = _PEM_RE.findall(raw)
        try:
            if blocks:
                for block in blocks:
                    _, _, der = pem.unarmor(block)
                    certs.append(x509.Certificate.load(der))
            else:
                cert = x509.Certificate.load(raw)
                cert.native  # memaksa penguraian; berkas rusak gagal di sini
                certs.append(cert)
        except Exception:
            logging.getLogger("tools_panrb.esign").warning(
                "Sertifikat tidak terbaca, dilewati: %s", path
            )
    return certs


def _signature_of(folder):
    entries = []
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        try:
            st = os.stat(path)
            entries.append((path, st.st_mtime_ns, st.st_size))
        except OSError:
            pass
    return tuple(entries)


def load_trust(trust_dir=None):
    """Baca sertifikat tepercaya: {'psre': [...], 'global': [...]}.

    Setiap sertifikat di dalam map dianggap jangkar kepercayaan. Hasil di-cache
    sampai isi map berubah, jadi sertifikat baru terbaca tanpa menyalakan ulang.
    """
    trust_dir = trust_dir or TRUST_DIR
    folders = {k: os.path.join(trust_dir, k) for k in ("psre", "global")}
    stamp = tuple(_signature_of(f) for f in folders.values())
    with _trust_lock:
        cached = _trust_cache.get(trust_dir)
        if cached and cached[0] == stamp:
            return cached[1]
        loaded = {k: _load_certs(f) for k, f in folders.items()}
        _trust_cache[trust_dir] = (stamp, loaded)
        return loaded


# ── Bantuan ──────────────────────────────────────────

def _name_part(name, key):
    """Ambil satu bagian nama sertifikat. Hanya CN dan O yang pernah dipakai;
    nomor identitas dan email di sertifikat sengaja tidak dibaca."""
    try:
        value = name.native.get(key)
    except Exception:
        return ""
    if isinstance(value, (list, tuple)):
        value = ", ".join(str(v) for v in value)
    return str(value) if value else ""


def _aware(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=datetime.timezone.utc)
    return dt


_WIB = datetime.timezone(datetime.timedelta(hours=7))
_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
    "Agustus", "September", "Oktober", "November", "Desember",
]


def format_waktu(dt, with_time=True):
    if dt is None:
        return ""
    dt = _aware(dt).astimezone(_WIB)
    tanggal = "%d %s %d" % (dt.day, _BULAN[dt.month - 1], dt.year)
    if not with_time:
        return tanggal
    return "%s, %02d.%02d WIB" % (tanggal, dt.hour, dt.minute)


def _timestamp_time(embedded_sig):
    """Waktu dari cap waktu yang menempel pada TTE, kalau ada."""
    try:
        data = embedded_sig.attached_timestamp_data
        if data is None:
            return None
        tst_info = data["encap_content_info"]["content"].parsed
        return _aware(tst_info["gen_time"].native)
    except Exception:
        return None


def _quiet_pyhanko():
    # pyHanko menulis traceback ke log untuk setiap TTE yang bermasalah.
    for name in ("pyhanko", "pyhanko_certvalidator"):
        logging.getLogger(name).setLevel(logging.CRITICAL)


def _run(coro, timeout=None):
    async def runner():
        if timeout:
            return await asyncio.wait_for(coro, timeout)
        return await coro

    return asyncio.run(runner())


def _validate(embedded_sig, roots, moment, extra_certs=(), crls=None, ocsps=None,
              fetch=False, hard=False):
    from pyhanko.sign.validation import async_validate_pdf_signature
    from pyhanko.sign.validation.settings import KeyUsageConstraints
    from pyhanko_certvalidator import ValidationContext

    kwargs = dict(
        trust_roots=list(roots),
        other_certs=list(extra_certs),
        moment=moment,
        crls=list(crls or []),
        ocsps=list(ocsps or []),
        allow_fetching=fetch,
        retroactive_revinfo=True,
        revocation_mode="hard-fail" if hard else "soft-fail",
    )
    if fetch:
        from pyhanko_certvalidator.fetchers.requests_fetchers import (
            RequestsFetcherBackend,
        )
        kwargs["fetcher_backend"] = RequestsFetcherBackend(
            per_request_timeout=REVOCATION_TIMEOUT
        )
    context = ValidationContext(**kwargs)
    usage = KeyUsageConstraints(
        key_usage={"digital_signature", "non_repudiation"},
        match_all_key_usages=False,
    )
    return _run(
        async_validate_pdf_signature(
            embedded_sig, context, ts_validation_context=context,
            key_usage_settings=usage,
        ),
        timeout=(REVOCATION_TIMEOUT + 3) if fetch else None,
    )


def _embedded_revinfo(reader):
    """Bukti pencabutan yang dibawa PDF itu sendiri (TTE jenis LTV)."""
    try:
        from pyhanko.sign.validation import DocumentSecurityStore

        dss = DocumentSecurityStore.read_dss(reader)
        context = dss.as_validation_context({})
        return list(context.crls), list(context.ocsps), list(dss.load_certs())
    except Exception:
        return [], [], []


# ── Verifikasi ───────────────────────────────────────

def _verify_one(embedded_sig, trust, sig_field_names, revinfo, extra_crls,
                check_revocation):
    from pyhanko.sign.diff_analysis import ModificationLevel

    cert = embedded_sig.signer_cert
    claimed = _aware(embedded_sig.self_reported_timestamp)
    stamped = _timestamp_time(embedded_sig)
    moment = stamped or claimed or datetime.datetime.now(datetime.timezone.utc)

    crls, ocsps, dss_certs = revinfo
    crls = list(crls) + list(extra_crls or [])

    result = {
        "bidang": embedded_sig.field_name,
        "nama": _name_part(cert.subject, "common_name") if cert else "",
        "instansi": _name_part(cert.subject, "organization_name") if cert else "",
        "penerbit": "",
        "penerbit_instansi": "",
        "waktu": format_waktu(stamped or claimed),
        "waktu_sumber": "cap-waktu" if stamped else ("jam-penanda" if claimed else ""),
        "berlaku_dari": "",
        "berlaku_sampai": "",
        "keterangan": [],
        "teknis": [],
    }
    if cert is not None:
        result["penerbit"] = _name_part(cert.issuer, "common_name")
        result["penerbit_instansi"] = _name_part(cert.issuer, "organization_name")
        validity = cert["tbs_certificate"]["validity"]
        result["berlaku_dari"] = format_waktu(validity["not_before"].native, False)
        result["berlaku_sampai"] = format_waktu(validity["not_after"].native, False)
        result["teknis"].append(
            ("Nomor seri sertifikat", "%X" % cert.serial_number)
        )

    def finish(hasil, alasan=""):
        result["hasil"] = hasil
        result["label"] = LABELS[hasil]
        result["alasan"] = alasan
        return result

    # Tahap 1: keutuhan dan rantai sertifikat, tanpa jaringan. PSrE diperiksa
    # lebih dulu; Penerbit Global hanya dipakai kalau PSrE tidak cocok.
    status = None
    kelompok = None
    for nama_kelompok in ("psre", "global"):
        roots = trust.get(nama_kelompok) or []
        if status is not None and not roots:
            continue
        try:
            status = _validate(embedded_sig, roots, moment, dss_certs, crls, ocsps)
        except Exception as exc:  # TTE tidak terbaca sama sekali
            result["teknis"].append(("Galat", type(exc).__name__))
            return finish(TIDAK_SAH, "TTE rusak atau tidak dapat dibaca.")
        if status.trusted:
            kelompok = nama_kelompok
            break

    if status.md_algorithm:
        result["teknis"].append(("Algoritma", str(status.md_algorithm).upper()))
    if status.validation_path is not None:
        rantai = [
            _name_part(c.subject, "common_name") or _name_part(c.subject, "organization_name")
            for c in status.validation_path
        ]
        result["teknis"].append(("Rantai sertifikat", " → ".join(r for r in rantai if r)))

    if not (status.intact and status.valid):
        return finish(TIDAK_SAH, "TTE rusak: isi yang ditandatangani tidak cocok dengan tanda tangannya.")

    level = status.modification_level
    if level == ModificationLevel.OTHER:
        return finish(TIDAK_SAH, "Isi dokumen diubah setelah TTE ini dibuat.")
    changed = set()
    if status.diff_result is not None:
        changed = set(getattr(status.diff_result, "changed_form_fields", None) or ())
    if level == ModificationLevel.ANNOTATIONS or (
        level == ModificationLevel.FORM_FILLING and not changed <= sig_field_names
    ):
        result["keterangan"].append(
            "Ada pengisian formulir atau komentar setelah TTE ini dibuat."
        )

    if status.revoked:
        return finish(TIDAK_SAH, "Sertifikat penanda tangan sudah dicabut saat tanda tangan dibuat.")

    if stamped and status.timestamp_validity is not None:
        ts = status.timestamp_validity
        if not (ts.intact and ts.valid and ts.trusted):
            result["waktu_sumber"] = "cap-waktu-tak-dikenal"
    if not (stamped or claimed):
        result["keterangan"].append("TTE ini tidak memuat waktu tanda tangan.")

    if kelompok is None:
        alasan = "Dokumen tidak berubah sejak ditandatangani, tetapi sertifikatnya tidak dijamin penerbit yang dikenal."
        if cert is not None and cert.self_signed in ("yes", "maybe"):
            alasan = "Dokumen tidak berubah sejak ditandatangani, tetapi sertifikatnya dibuat sendiri oleh penanda tangan."
        elif cert is not None:
            validity = cert["tbs_certificate"]["validity"]
            if not (validity["not_before"].native <= moment <= validity["not_after"].native):
                alasan = "Dokumen tidak berubah, tetapi sertifikat tidak berlaku pada waktu tanda tangan."
        return finish(UTUH, alasan)

    # Tahap 2: pencabutan, lewat bukti di dalam PDF atau bertanya ke penerbit.
    if check_revocation:
        diperiksa = False
        # Sertifikat yang tidak menyebut alamat CRL atau OCSP tidak punya
        # sumber pencabutan untuk ditanya.
        declares = bool(cert.crl_distribution_points or cert.ocsp_urls)
        try:
            if not declares and not (crls or ocsps):
                raise LookupError("tanpa sumber pencabutan")
            ketat = _validate(
                embedded_sig, trust[kelompok], moment, dss_certs, crls, ocsps,
                fetch=True, hard=True,
            )
            if ketat.revoked:
                return finish(TIDAK_SAH, "Sertifikat penanda tangan sudah dicabut saat tanda tangan dibuat.")
            diperiksa = bool(ketat.trusted)
        except Exception:
            diperiksa = False
        if not diperiksa:
            result["keterangan"].append("Status pencabutan sertifikat tidak dapat diperiksa.")

    if kelompok == "psre":
        return finish(SAH_PSRE, "Dokumen utuh dan sertifikat diterbitkan PSrE Indonesia.")
    result["keterangan"].insert(0, "Sertifikat ini bukan dari PSrE Indonesia.")
    return finish(SAH_GLOBAL, "Dokumen utuh dan sertifikat diterbitkan Penerbit Global.")


def verify_pdf(data, trust=None, extra_crls=None, check_revocation=True):
    """Periksa semua TTE di dalam `data` (bytes PDF).

    Mengembalikan dict: 'tte' (daftar hasil per TTE, urut waktu tanda tangan),
    'ringkasan' (kode Hasil Verifikasi terburuk, atau None bila tanpa TTE),
    dan 'hitung' (jumlah TTE per kode).
    """
    from pyhanko.pdf_utils.reader import PdfFileReader

    _quiet_pyhanko()
    if not data.lstrip()[:5] == b"%PDF-":
        raise EsignError("Berkas ini bukan PDF.")
    try:
        reader = PdfFileReader(io.BytesIO(data), strict=False)
        if reader.encrypted:
            try:
                reader.decrypt(b"")
            except Exception:
                raise EsignError("PDF ini dikunci kata sandi, jadi TTE-nya tidak bisa diperiksa.")
        signatures = list(reader.embedded_regular_signatures)
        sig_field_names = {s.field_name for s in reader.embedded_signatures}
    except EsignError:
        raise
    except Exception:
        raise EsignError("PDF ini rusak atau tidak dapat dibaca.")

    trust = trust if trust is not None else load_trust()
    revinfo = _embedded_revinfo(reader) if signatures else ([], [], [])

    hasil = [
        _verify_one(s, trust, sig_field_names, revinfo, extra_crls, check_revocation)
        for s in signatures
    ]
    hitung = {}
    for h in hasil:
        hitung[h["hasil"]] = hitung.get(h["hasil"], 0) + 1
    ringkasan = max((h["hasil"] for h in hasil), key=_ORDER.index) if hasil else None
    return {
        "tte": hasil,
        "ringkasan": ringkasan,
        "ringkasan_label": LABELS.get(ringkasan, ""),
        "hitung": hitung,
        "sidik_jari": hashlib.sha256(data).hexdigest(),
        "daftar_kosong": not (trust.get("psre") or trust.get("global")),
    }
