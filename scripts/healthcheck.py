"""Pemeriksaan kesehatan kontainer, dengan nyala ulang otomatis kalau aplikasi macet.

Docker menjalankan skrip ini setiap 30 detik (lihat HEALTHCHECK di Dockerfile).
Satu kegagalan hanya membuat kontainer berstatus tidak sehat. Kalau kegagalan
berturut-turut mencapai HEALTHCHECK_RESTART_AFTER (bawaan 30 kali = 15 menit),
proses gunicorn dihentikan; kontainer keluar lalu dinyalakan ulang oleh
restart policy Docker.

Kenapa 15 menit: aplikasi hanya punya beberapa pekerja, dan satu konversi video
boleh berjalan sampai 10 menit (batas waktu gunicorn 600 detik). Selama semua
pekerja sibuk, /healthz memang tidak terjawab walaupun aplikasi tidak macet.
Ambang di atas 10 menit memastikan pekerjaan Pengguna yang sah tidak terbunuh.
"""
import os
import signal
import sys
import urllib.request

URL = os.environ.get("HEALTHCHECK_URL", "http://127.0.0.1:5002/healthz")
STATE = os.environ.get("HEALTHCHECK_STATE", "/tmp/healthcheck-fails")
RESTART_AFTER = int(os.environ.get("HEALTHCHECK_RESTART_AFTER", "30"))
FORCE_AFTER = 4   # pemeriksaan tambahan sebelum SIGTERM diganti SIGKILL


def healthy(url=URL, timeout=4):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def gunicorn_master_pids(proc="/proc"):
    """PID proses gunicorn induk: yang induknya PID 1 (docker-init) atau PID 1 itu sendiri."""
    found = []
    for name in os.listdir(proc):
        if not name.isdigit():
            continue
        try:
            with open(os.path.join(proc, name, "cmdline"), "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ")
            with open(os.path.join(proc, name, "stat")) as fh:
                ppid = int(fh.read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        is_init = b"docker-init" in cmd or b"tini" in cmd
        if b"gunicorn" in cmd and not is_init and (name == "1" or ppid == 1):
            found.append(int(name))
    return found


def read_fails(path=STATE):
    try:
        with open(path) as fh:
            return int(fh.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def write_fails(n, path=STATE):
    try:
        with open(path, "w") as fh:
            fh.write(str(n))
    except OSError:
        pass


def run(check=healthy, kill=os.kill, masters=gunicorn_master_pids, state=STATE,
        restart_after=RESTART_AFTER):
    if check():
        if read_fails(state):
            write_fails(0, state)
        return 0
    fails = read_fails(state) + 1
    write_fails(fails, state)
    if fails >= restart_after:
        sig = signal.SIGKILL if fails >= restart_after + FORCE_AFTER else signal.SIGTERM
        print("tidak sehat %d kali berturut-turut: menghentikan gunicorn (%s)"
              % (fails, sig.name), file=sys.stderr)
        for pid in masters():
            try:
                kill(pid, sig)
            except OSError as exc:
                print("gagal menghentikan PID %d: %s" % (pid, exc), file=sys.stderr)
    else:
        print("tidak sehat %d kali berturut-turut (nyala ulang pada %d)"
              % (fails, restart_after), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(run())
