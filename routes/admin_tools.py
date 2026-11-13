"""Halaman Pengelola: ringkasan dan daftar Catatan Pemakaian.

Bukan Tool, jadi tidak ada di katalog. Hanya Pengelola (email di ADMIN_EMAILS)
yang boleh membukanya; Pengguna lain mendapat 403.
"""

import csv
import io

from flask import (
    Blueprint, Response, current_app, render_template, request,
)

import usage_stats as stats
from auth import current_user, is_admin

bp = Blueprint("pengelola", __name__)

RECENT_ROWS = 50


def _period():
    try:
        days = int(request.args.get("hari", "30"))
    except ValueError:
        days = 30
    return days if days in stats.PERIODS else 30


def _forbidden():
    return render_template("pengelola_tolak.html"), 403


@bp.route("/pengelola/pemakaian")
def usage_page():
    if not is_admin(current_user()):
        return _forbidden()
    days = _period()
    log_file = current_app.config.get("USAGE_LOG_FILE") or ""
    events = stats.read_events(log_file, since=stats.period_start(days))
    summary = stats.summarize(events, days)
    recent = [
        {
            "waktu": stats.format_waktu(e["waktu"]),
            "event": stats.EVENT_LABELS.get(e["event"], e["event"]),
            "user": "Pengunjung" if e["user"] == "pengunjung" else e["user"],
            "tool": stats.tool_name(e["tool"]) if e["tool"] else "",
            "hasil": e["hasil"],
        }
        for e in reversed(summary["events"][-RECENT_ROWS:])
    ]
    return render_template(
        "pengelola_pemakaian.html",
        s=summary, chart=stats.daily_chart(summary["harian"]),
        recent=recent, recent_limit=RECENT_ROWS,
        periods=stats.PERIODS, log_configured=bool(log_file),
    )


@bp.route("/pengelola/pemakaian.csv")
def usage_csv():
    if not is_admin(current_user()):
        return _forbidden()
    days = _period()
    log_file = current_app.config.get("USAGE_LOG_FILE") or ""
    events = stats.read_events(log_file, since=stats.period_start(days))
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["waktu_wib", "peristiwa", "pelaku", "tool", "nama_tool", "hasil"])
    for e in events:
        writer.writerow([
            e["waktu"].strftime("%Y-%m-%d %H:%M:%S"), e["event"], e["user"],
            e["tool"] or "", stats.tool_name(e["tool"]) if e["tool"] else "", e["hasil"],
        ])
    return Response(
        "﻿" + out.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="catatan-pemakaian-%d-hari.csv"' % days},
    )
