"""Membaca Catatan Pemakaian dari berkas log dan meringkasnya untuk Pengelola.

Tidak ada database (ADR 0001): sumbernya berkas USAGE_LOG_FILE, yang ditulis
auth.record_usage dengan format

    2026-11-12 22:41:30,789 usage event=proses user=nama@menpan.go.id tool=/pdf/merge [hasil=...]
"""

import datetime
import glob
import logging
import os
import re
from collections import Counter, defaultdict

from catalog import TOOLS_BY_PATH

# Batas baca per berkas; yang dibaca hanya bagian akhirnya.
MAX_READ_BYTES = 30 * 1024 * 1024
PERIODS = (7, 30, 90)

WIB = datetime.timezone(datetime.timedelta(hours=7))
_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
    "Agustus", "September", "Oktober", "November", "Desember",
]

_LINE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})(?:,\d+)? usage "
    r"event=(\S+) user=(\S+) tool=(\S+)(?: hasil=(\S+))?\s*$"
)

EVENT_LABELS = {
    "masuk": "Masuk",
    "masuk-dev": "Masuk (pengembang)",
    "keluar": "Keluar",
    "proses": "Proses",
    "buka": "Buka",
}


def parse_line(line):
    m = _LINE.match(line)
    if not m:
        return None
    stamp, event, user, tool, hasil = m.groups()
    try:
        # Waktu di log adalah waktu lokal server; diseragamkan ke WIB.
        when = datetime.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").astimezone().astimezone(WIB)
    except ValueError:
        return None
    return {
        "waktu": when,
        "event": event,
        "user": user,
        "tool": None if tool == "-" else tool,
        "hasil": hasil or "",
    }


# ── Berkas per bulan dan masa simpan ─────────────
# USAGE_LOG_FILE=/data/logs/usage.log berarti catatan ditulis ke
# /data/logs/usage-2026-11.log, usage-2026-12.log, dan seterusnya (bulan WIB).
# Berkas sebuah bulan dihapus saat bulan ke-12 sesudahnya dimulai, jadi tidak
# ada catatan yang disimpan lebih dari satu tahun (CONTEXT.md, Catatan Pemakaian).
KEEP_MONTHS = 12
_MONTH_FILE = re.compile(r"-(\d{4})-(\d{2})\.log$")


def month_file(base, when):
    stem, ext = os.path.splitext(base)
    return "%s-%04d-%02d%s" % (stem, when.year, when.month, ext or ".log")


def usage_files(base):
    """Berkas Catatan Pemakaian, urut waktu: berkas lama tanpa bulan (kalau ada), lalu per bulan."""
    if not base:
        return []
    stem, ext = os.path.splitext(base)
    monthly = sorted(
        p for p in glob.glob(glob.escape(stem) + "-[0-9][0-9][0-9][0-9]-[0-9][0-9]" + (ext or ".log"))
        if _MONTH_FILE.search(p)
    )
    return ([base] if os.path.isfile(base) else []) + monthly


def _month_index(year, month):
    return year * 12 + month - 1


def purge_old(base, now=None):
    """Hapus berkas bulan yang sudah lewat masa simpan. Mengembalikan daftar yang dihapus."""
    now = now or datetime.datetime.now(WIB)
    oldest_kept = _month_index(now.year, now.month) - (KEEP_MONTHS - 1)
    removed = []
    for path in usage_files(base):
        m = _MONTH_FILE.search(path)
        if m:
            month = _month_index(int(m.group(1)), int(m.group(2)))
        else:  # berkas lama tanpa bulan: dinilai dari waktu terakhir ditulis
            try:
                written = datetime.datetime.fromtimestamp(os.path.getmtime(path), WIB)
            except OSError:
                continue
            month = _month_index(written.year, written.month)
        if month < oldest_kept:
            try:
                os.remove(path)
                removed.append(path)
            except FileNotFoundError:
                pass  # pekerja lain sudah menghapusnya
    return removed


class MonthlyUsageHandler(logging.Handler):
    """Menulis Catatan Pemakaian ke satu berkas per bulan dan menghapus yang lewat masa simpan.

    Aman dipakai beberapa proses pekerja sekaligus: setiap baris ditulis dalam
    mode tambah (append) lalu berkas ditutup lagi.
    """

    def __init__(self, base):
        super().__init__()
        self.base = base
        self._month = None

    def emit(self, record):
        try:
            when = datetime.datetime.fromtimestamp(record.created, WIB)
            if self._month != (when.year, when.month):
                self._month = (when.year, when.month)
                purge_old(self.base, when)
            line = self.format(record) + "\n"
            with open(month_file(self.base, when), "a", encoding="utf-8") as fh:
                fh.write(line)
        except Exception:
            self.handleError(record)


def _read_file(path, since):
    events = []
    with open(path, "rb") as fh:
        size = fh.seek(0, os.SEEK_END)
        fh.seek(max(0, size - MAX_READ_BYTES))
        if size > MAX_READ_BYTES:
            fh.readline()  # baris pertama mungkin terpotong
        for raw in fh:
            event = parse_line(raw.decode("utf-8", "replace"))
            if event and (since is None or event["waktu"] >= since):
                events.append(event)
    return events


def read_events(path, since=None):
    """Baca peristiwa dari semua berkas Catatan Pemakaian, urut waktu.

    `path` adalah USAGE_LOG_FILE. Berkas bulan yang seluruhnya sebelum `since` dilewati.
    """
    events = []
    first_month = _month_index(since.year, since.month) if since else None
    for f in usage_files(path):
        m = _MONTH_FILE.search(f)
        if m and first_month is not None and _month_index(int(m.group(1)), int(m.group(2))) < first_month:
            continue
        try:
            events.extend(_read_file(f, since))
        except OSError:
            continue
    events.sort(key=lambda e: e["waktu"])
    return events


def tool_name(path):
    cat_tool = TOOLS_BY_PATH.get(path)
    return cat_tool[1]["name"] if cat_tool else path


def format_tanggal(day, with_weekday=False):
    text = "%d %s %d" % (day.day, _BULAN[day.month - 1], day.year)
    return "%s, %s" % (_HARI[day.weekday()], text) if with_weekday else text


def format_waktu(when):
    return "%s, %02d.%02d" % (format_tanggal(when), when.hour, when.minute)


def period_start(days, now=None):
    now = now or datetime.datetime.now(WIB)
    first_day = now.date() - datetime.timedelta(days=days - 1)
    return datetime.datetime.combine(first_day, datetime.time.min, tzinfo=WIB)


def summarize(events, days, now=None):
    """Ringkas peristiwa dalam `days` hari terakhir (termasuk hari ini, WIB)."""
    now = now or datetime.datetime.now(WIB)
    start = period_start(days, now)
    events = [e for e in events if e["waktu"] >= start]

    pakai = [e for e in events if e["event"] in ("proses", "buka")]
    people = {e["user"] for e in events if "@" in e["user"]}

    per_day = Counter(e["waktu"].date() for e in pakai)
    days_list = [start.date() + datetime.timedelta(days=i) for i in range(days)]
    harian = [{"tanggal": d, "label": format_tanggal(d, True), "jumlah": per_day.get(d, 0)}
              for d in days_list]

    per_tool = defaultdict(lambda: {"proses": 0, "buka": 0, "orang": set()})
    for e in pakai:
        row = per_tool[e["tool"]]
        row[e["event"]] += 1
        if "@" in e["user"]:
            row["orang"].add(e["user"])
    tools = sorted(
        ({"path": p, "nama": tool_name(p), "proses": r["proses"], "buka": r["buka"],
          "total": r["proses"] + r["buka"], "orang": len(r["orang"])}
         for p, r in per_tool.items() if p),
        key=lambda r: (-r["total"], r["nama"]),
    )

    per_user = defaultdict(lambda: {"jumlah": 0, "terakhir": None})
    for e in pakai:
        if "@" not in e["user"]:
            continue
        row = per_user[e["user"]]
        row["jumlah"] += 1
        row["terakhir"] = e["waktu"]
    users = sorted(
        ({"email": u, "jumlah": r["jumlah"], "terakhir": format_waktu(r["terakhir"])}
         for u, r in per_user.items()),
        key=lambda r: (-r["jumlah"], r["email"]),
    )

    esign = Counter()
    for e in events:
        for part in filter(None, e["hasil"].split(",")):
            kode, _, jumlah = part.partition(":")
            esign[kode] += int(jumlah) if jumlah.isdigit() else 1

    return {
        "hari": days,
        "dari": format_tanggal(start.date()),
        "sampai": format_tanggal(now.date()),
        "total_pakai": len(pakai),
        "pengguna_aktif": len(people),
        "masuk": sum(1 for e in events if e["event"] in ("masuk", "masuk-dev")),
        "pengunjung": sum(1 for e in pakai if e["user"] == "pengunjung"),
        "harian": harian,
        "tools": tools,
        "users": users,
        "esign": dict(esign),
        "events": events,
    }


def daily_chart(harian, width=720, height=180):
    """Geometri diagram batang harian (satu seri) untuk SVG di templat."""
    # Ruang di kanan untuk angka skala, supaya tidak tertimpa batang.
    top, bottom, left, right = 12, 24, 0, 36
    plot_h = height - top - bottom
    peak = max((d["jumlah"] for d in harian), default=0)
    # Skala atas dibulatkan ke angka yang enak dibaca.
    scale = 1
    for step in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000, 100000):
        if step * 4 >= peak:
            scale = step * 4
            break
    else:
        scale = peak or 4
    slot = (width - left - right) / max(len(harian), 1)
    gap = 2 if slot >= 6 else 1
    bar_w = max(slot - gap, 1)
    radius = min(4, bar_w / 2)
    bars = []
    for i, day in enumerate(harian):
        h = plot_h * day["jumlah"] / scale if scale else 0
        if day["jumlah"] and h < 2:
            h = 2
        x = left + i * slot + gap / 2
        y = top + plot_h - h
        r = min(radius, h)
        path = ""
        if h > 0:
            path = "M%.2f %.2fV%.2fQ%.2f %.2f %.2f %.2fH%.2fQ%.2f %.2f %.2f %.2fV%.2fZ" % (
                x, top + plot_h, y + r, x, y, x + r, y,
                x + bar_w - r, x + bar_w, y, x + bar_w, y + r, top + plot_h,
            )
        bars.append({
            "path": path, "slot_x": round(left + i * slot, 2), "slot_w": round(slot, 2),
            "label": day["label"], "jumlah": day["jumlah"],
        })
    grid = [{"y": round(top + plot_h - plot_h * k / 4, 2), "nilai": scale * k // 4} for k in range(1, 5)]
    ticks = []
    if harian:
        picks = sorted({0, len(harian) // 2, len(harian) - 1})
        for i in picks:
            d = harian[i]["tanggal"]
            anchor = "start" if i == 0 else ("end" if i == len(harian) - 1 else "middle")
            x = left + i * slot + (0 if i == 0 else slot if i == len(harian) - 1 else slot / 2)
            ticks.append({"x": round(x, 2), "anchor": anchor,
                          "teks": "%d %s" % (d.day, _BULAN[d.month - 1][:3])})
    return {
        "width": width, "height": height, "plot_right": width - right, "top": top, "plot_h": plot_h,
        "baseline": top + plot_h, "bars": bars, "grid": grid, "ticks": ticks, "peak": peak,
    }
