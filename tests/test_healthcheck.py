"""Nyala ulang otomatis hanya setelah kegagalan berturut-turut melewati ambang."""
import os
import signal
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import healthcheck as hc  # noqa: E402


def run(tmp_path, ok, kills, restart_after=3):
    return hc.run(check=lambda: ok, kill=lambda pid, sig: kills.append((pid, sig)),
                  masters=lambda: [7], state=str(tmp_path / "fails"), restart_after=restart_after)


def test_gagal_sesekali_tidak_menyalakan_ulang(tmp_path):
    kills = []
    assert run(tmp_path, False, kills) == 1
    assert run(tmp_path, False, kills) == 1
    assert run(tmp_path, True, kills) == 0          # pulih: hitungan kembali nol
    assert run(tmp_path, False, kills) == 1
    assert kills == [] and hc.read_fails(str(tmp_path / "fails")) == 1


def test_macet_terus_dihentikan_lalu_dipaksa(tmp_path):
    kills = []
    for _ in range(3 + hc.FORCE_AFTER):
        run(tmp_path, False, kills)
    assert kills[0] == (7, signal.SIGTERM)
    assert kills[-1] == (7, signal.SIGKILL)
    assert sum(1 for _, s in kills if s == signal.SIGTERM) == hc.FORCE_AFTER


def test_ambang_bawaan_di_atas_batas_waktu_gunicorn():
    # 30 pemeriksaan x 30 detik = 15 menit, di atas batas 600 detik satu permintaan.
    assert hc.RESTART_AFTER * 30 > 600


def test_menemukan_gunicorn_induk(tmp_path):
    def proc(pid, ppid, cmd):
        d = tmp_path / str(pid)
        d.mkdir()
        (d / "cmdline").write_bytes(cmd.replace(" ", "\0").encode())
        (d / "stat").write_text("%d (x y) S %d 0 0" % (pid, ppid))
    proc(1, 0, "/sbin/docker-init -- gunicorn app:app")
    proc(8, 1, "/opt/venv/bin/python /opt/venv/bin/gunicorn app:app")
    proc(9, 8, "/opt/venv/bin/python /opt/venv/bin/gunicorn app:app")
    (tmp_path / "self").mkdir()
    assert hc.gunicorn_master_pids(str(tmp_path)) == [8]      # bukan docker-init, bukan pekerja


def test_tanpa_init_gunicorn_adalah_pid_1(tmp_path):
    d = tmp_path / "1"
    d.mkdir()
    (d / "cmdline").write_bytes(b"/opt/venv/bin/python\0/opt/venv/bin/gunicorn\0app:app")
    (d / "stat").write_text("1 (gunicorn) S 0 0 0")
    assert hc.gunicorn_master_pids(str(tmp_path)) == [1]
