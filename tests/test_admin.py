"""Halaman Pengelola: siapa yang boleh membuka, dan ringkasan Catatan Pemakaian."""
import datetime

import pytest

import usage_stats as stats
from app import app as real_app

NOW = datetime.datetime(2026, 11, 13, 15, 0, tzinfo=stats.WIB)


def line(when, event, user, tool="-", hasil=None):
    local = when.astimezone().strftime("%Y-%m-%d %H:%M:%S")   # log memakai waktu lokal server
    text = "%s,123 usage event=%s user=%s tool=%s" % (local, event, user, tool)
    return text + (" hasil=%s" % hasil if hasil else "")


def ago(**kw):
    return NOW - datetime.timedelta(**kw)


LOG = "\n".join([
    line(ago(days=40), "proses", "lama@menpan.go.id", "/pdf/merge"),
    line(ago(days=3), "masuk", "sari@menpan.go.id"),
    line(ago(days=3), "proses", "sari@menpan.go.id", "/pdf/merge"),
    line(ago(days=3), "buka", "sari@menpan.go.id", "/text/json-formatter"),
    line(ago(days=1), "proses", "budi@menpan.go.id", "/pdf/merge"),
    line(ago(hours=2), "proses", "pengunjung", "/verifikasi-esign", "sah-psre:2,tidak-sah:1"),
    line(ago(hours=1), "proses", "pengunjung", "/verifikasi-esign", "tanpa-tte"),
    "baris rusak yang harus dilewati",
    line(ago(minutes=5), "keluar", "sari@menpan.go.id"),
]) + "\n"


@pytest.fixture
def log_file(tmp_path):
    path = tmp_path / "usage.log"
    path.write_text(LOG, encoding="utf-8")
    return str(path)


def test_ringkasan_tujuh_hari(log_file):
    s = stats.summarize(stats.read_events(log_file), 7, now=NOW)
    assert s["total_pakai"] == 5
    assert s["pengguna_aktif"] == 2          # Pengunjung bukan Pengguna
    assert s["masuk"] == 1
    assert s["pengunjung"] == 2
    assert [(t["nama"], t["total"], t["orang"]) for t in s["tools"]] == [
        ("Gabung PDF", 2, 2), ("Verifikasi Esign", 2, 0), ("JSON Formatter", 1, 1),
    ]
    assert [(u["email"], u["jumlah"]) for u in s["users"]] == [
        ("sari@menpan.go.id", 2), ("budi@menpan.go.id", 1),
    ]
    assert s["esign"] == {"sah-psre": 2, "tidak-sah": 1, "tanpa-tte": 1}
    assert len(s["harian"]) == 7 and sum(d["jumlah"] for d in s["harian"]) == 5
    assert s["harian"][-1]["jumlah"] == 2    # hari ini


def test_rentang_lebih_panjang_memuat_catatan_lama(log_file):
    assert stats.summarize(stats.read_events(log_file), 90, now=NOW)["total_pakai"] == 6


def test_berkas_log_tidak_ada():
    assert stats.read_events("/tidak/ada/usage.log") == []
    assert stats.read_events("") == []


def test_diagram_harian_berskala_bulat():
    harian = stats.summarize([], 7, now=NOW)["harian"]
    harian[2]["jumlah"] = 37
    chart = stats.daily_chart(harian)
    assert chart["peak"] == 37 and chart["grid"][-1]["nilai"] == 40
    assert [bool(b["path"]) for b in chart["bars"]] == [False, False, True, False, False, False, False]


# ── Akses ────────────────────────────────────────

@pytest.fixture
def client(log_file, monkeypatch):
    real_app.config["TESTING"] = True
    monkeypatch.setitem(real_app.config, "USAGE_LOG_FILE", log_file)
    monkeypatch.setitem(real_app.config, "ADMIN_EMAILS", {"kepala@menpan.go.id"})
    with real_app.test_client() as c:
        yield c


def login(client, email):
    with client.session_transaction() as sess:
        sess["user"] = {"sub": "u-1", "name": "Uji", "email": email}
        sess["expires_at"] = 4102444800


@pytest.mark.parametrize("path", ["/pengelola/pemakaian", "/pengelola/pemakaian.csv"])
def test_pengunjung_dialihkan(client, path):
    assert client.get(path).status_code == 302


@pytest.mark.parametrize("path", ["/pengelola/pemakaian", "/pengelola/pemakaian.csv"])
def test_pengguna_biasa_ditolak(client, path):
    login(client, "sari@menpan.go.id")
    resp = client.get(path)
    assert resp.status_code == 403
    assert "budi@menpan.go.id" not in resp.get_data(as_text=True)


def test_pengguna_biasa_tidak_melihat_tautan(client):
    login(client, "sari@menpan.go.id")
    assert "/pengelola/pemakaian" not in client.get("/tools").get_data(as_text=True)


def test_pengelola_melihat_halaman(client):
    login(client, "Kepala@menpan.go.id")     # huruf besar-kecil email tidak berpengaruh
    assert "/pengelola/pemakaian" in client.get("/tools").get_data(as_text=True)
    resp = client.get("/pengelola/pemakaian?hari=90")
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    for text in ("Pemakaian", "Gabung PDF", "budi@menpan.go.id", "Pengunjung", "Sah (PSrE)"):
        assert text in html
    assert "lama@menpan.go.id" in html
    assert "lama@menpan.go.id" not in client.get("/pengelola/pemakaian?hari=7").get_data(as_text=True)


def test_rentang_tak_dikenal_kembali_ke_30_hari(client):
    login(client, "kepala@menpan.go.id")
    assert "30 hari terakhir</option>" in client.get("/pengelola/pemakaian?hari=abc").get_data(as_text=True)
    assert 'value="30" selected' in client.get("/pengelola/pemakaian?hari=9999").get_data(as_text=True)


def test_unduh_csv(client):
    login(client, "kepala@menpan.go.id")
    resp = client.get("/pengelola/pemakaian.csv?hari=90")
    rows = resp.get_data(as_text=True).lstrip("﻿").strip().splitlines()
    assert resp.mimetype == "text/csv"
    assert rows[0] == "waktu_wib,peristiwa,pelaku,tool,nama_tool,hasil"
    assert len(rows) == 9
    assert rows[1].endswith("proses,lama@menpan.go.id,/pdf/merge,Gabung PDF,")


def test_tanpa_berkas_log_halaman_menjelaskan(client, monkeypatch):
    monkeypatch.setitem(real_app.config, "USAGE_LOG_FILE", "")
    login(client, "kepala@menpan.go.id")
    html = client.get("/pengelola/pemakaian").get_data(as_text=True)
    assert "USAGE_LOG_FILE" in html and "Belum ada" in html


# ── Berkas per bulan dan masa simpan ─────────────

def test_catatan_ditulis_per_bulan_dan_dibaca_lintas_berkas(tmp_path):
    import logging
    base = str(tmp_path / "usage.log")
    handler = stats.MonthlyUsageHandler(base)
    handler.setFormatter(logging.Formatter("%(asctime)s usage %(message)s"))
    for when, user in [(datetime.datetime(2026, 10, 31, 12, tzinfo=stats.WIB), "a@menpan.go.id"),
                       (datetime.datetime(2026, 11, 2, 9, tzinfo=stats.WIB), "b@menpan.go.id")]:
        rec = logging.LogRecord("usage", logging.INFO, __file__, 0,
                                "event=proses user=%s tool=/pdf/merge" % user, None, None)
        rec.created = when.timestamp()
        handler.emit(rec)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-2026-10.log", "usage-2026-11.log"]
    (tmp_path / "usage.log").write_text(line(datetime.datetime(2026, 10, 1, 8, tzinfo=stats.WIB),
                                             "proses", "lama@menpan.go.id", "/pdf/split") + "\n")
    events = stats.read_events(base)
    assert [e["user"] for e in events] == ["lama@menpan.go.id", "a@menpan.go.id", "b@menpan.go.id"]
    since = datetime.datetime(2026, 11, 1, tzinfo=stats.WIB)
    assert [e["user"] for e in stats.read_events(base, since=since)] == ["b@menpan.go.id"]


def test_berkas_lebih_dari_setahun_dihapus(tmp_path):
    import os
    base = str(tmp_path / "usage.log")
    for name in ("usage-2025-11.log", "usage-2025-12.log", "usage-2026-11.log", "lain-2020-01.log"):
        (tmp_path / name).write_text("x\n")
    legacy = tmp_path / "usage.log"
    legacy.write_text("x\n")
    old = datetime.datetime(2025, 10, 15, tzinfo=stats.WIB).timestamp()
    os.utime(legacy, (old, old))
    removed = stats.purge_old(base, now=datetime.datetime(2026, 11, 18, tzinfo=stats.WIB))
    assert sorted(os.path.basename(p) for p in removed) == ["usage-2025-11.log", "usage.log"]
    # Desember 2025 sampai November 2026 (12 bulan) tetap ada; berkas lain tidak disentuh.
    assert sorted(p.name for p in tmp_path.iterdir()) == ["lain-2020-01.log", "usage-2025-12.log", "usage-2026-11.log"]
