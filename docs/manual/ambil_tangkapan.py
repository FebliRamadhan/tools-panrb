#!/usr/bin/env python3
"""Mengambil tangkapan layar untuk Manual Book Tools PANRB.

Butuh aplikasi yang berjalan di localhost dengan DEV_LOGIN=true, berkas contoh
dari buat_contoh.py di docs/manual/contoh/, dan Google Chrome.

    uv run --with playwright python docs/manual/ambil_tangkapan.py \
        --url http://localhost:5012 [--hanya pdf-merge,esign]

Gambar ditulis ke static/img/panduan/<nama>.png. Nama dan email pengembang
diganti dengan "Nama Pegawai" supaya tidak ada identitas di gambar.
"""
import argparse
import re
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
CONTOH = ROOT / "docs/manual/contoh"
OUT = ROOT / "static/img/panduan"
WIDTH, HEIGHT = 1280, 860

SAMARKAN = """
() => {
  const ganti = [[/Pengembang Lokal/g, 'Nama Pegawai'], [/pengembang@menpan\\.go\\.id/g, 'nama.pegawai@menpan.go.id'],
                 [/Halo, Pengembang/g, 'Halo, Nama']];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { for (const [a, b] of ganti) n.nodeValue = n.nodeValue.replace(a, b); }
  document.querySelectorAll('form[action$="dev-login"]').forEach(e => e.remove());
  // Di produksi baris ini berbunyi "Khusus pegawai: masuk dengan akun @menpan.go.id."
  document.querySelectorAll('.hero-hint').forEach(e => {
    if (e.textContent.includes('Mode pengembangan'))
      e.innerHTML = 'Khusus pegawai: masuk dengan akun <strong>@menpan.go.id</strong>.';
  });
}
"""


def c(name):
    return str(CONTOH / name)


class Kamera:
    def __init__(self, page):
        self.page = page

    def go(self, path):
        self.page.goto(self.base + path)
        self.page.wait_for_load_state("networkidle")

    def shot(self, name, target=None, full=False):
        self.page.evaluate(SAMARKAN)
        self.page.mouse.move(0, 0)
        out = OUT / f"{name}.png"
        if target:
            self.page.locator(target).first.screenshot(path=out, animations="disabled")
        else:
            self.page.screenshot(path=out, full_page=full, animations="disabled")
        print("  ", out.relative_to(ROOT))

    # Pola Tool unggah: halaman awal -> berkas & opsi -> hasil
    def upload_tool(self, key, path, files, fill=None, wait=60_000, save_as=None):
        p = self.page
        self.go(path)
        self.shot(f"{key}-1", ".tool-page")
        if files:
            p.set_input_files("#file-input", [c(f) for f in files])
        if fill:
            fill(p)
        self.shot(f"{key}-2", ".tool-page")
        p.click("#submit-btn")
        p.wait_for_selector("#result-success:visible, #result-text:visible, #result-error:visible", timeout=wait)
        p.wait_for_timeout(400)
        self.shot(f"{key}-3", ".tool-page")
        if save_as:
            with p.expect_download() as d:
                p.click("#download-btn")
            d.value.save_as(CONTOH / save_as)


def run(base, only):
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")

        def context():
            ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1,
                                      locale="id-ID", accept_downloads=True)
            ctx.add_init_script("try{localStorage.setItem('tp-theme','light')}catch(e){}")
            return ctx

        want = lambda k: not only or k in only

        # ── Pengunjung ────────────────────────────────────────
        ctx = context()
        k = Kamera(ctx.new_page()); k.base = base
        if want("umum"):
            k.go("/"); k.shot("umum-landing")
        if want("esign"):
            k.go("/verifikasi-esign"); k.shot("esign-1", "main")
            k.page.set_input_files("#file-input", c("dokumen-ber-tte-uji.pdf"))
            k.shot("esign-2", "main")
            k.page.click("#submit-btn")
            k.page.wait_for_selector("#esign-result .esign-summary", timeout=60_000)
            k.page.wait_for_timeout(300)
            k.shot("esign-3", "#esign-result")
            k.go("/verifikasi-esign")
            k.page.set_input_files("#file-input", c("lampiran.pdf"))
            k.page.click("#submit-btn")
            k.page.wait_for_selector("#esign-result .esign-summary", timeout=60_000)
            k.shot("esign-4", "#esign-result")
        ctx.close()

        # ── Pengguna ──────────────────────────────────────────
        ctx = context()
        page = ctx.new_page()
        k = Kamera(page); k.base = base
        k.go("/")
        page.evaluate("""() => { const f = document.querySelector('form[action$="dev-login"]'); f.submit(); }""")
        page.wait_for_url(re.compile(r"/tools$"))

        if want("umum"):
            k.go("/tools"); k.shot("umum-beranda")
            page.fill("#tool-search", "kompres")
            k.shot("umum-cari")
            k.go("/pdf/merge"); k.shot("umum-tool")
            k.shot("umum-kepala", ".topbar, header")
            k.go("/tools")
            page.click(".nav-category-btn:has-text('Konversi Dokumen')")
            page.wait_for_timeout(300)
            box = page.locator("#sidebar").bounding_box()
            page.evaluate(SAMARKAN)
            page.screenshot(path=OUT / "umum-sidebar.png", clip={"x": 0, "y": 0, "width": box["width"], "height": 620})

        T = []
        def tool(key, *a, **kw):
            if want(key):
                print(key); T.append(key); k.upload_tool(key, *a, **kw)

        def sel(**v):
            def f(p):
                for name, val in v.items():
                    loc = p.locator(f"#opt-{name}")
                    tag = loc.evaluate("e => e.tagName + ':' + (e.type || '')")
                    if tag.startswith("SELECT"):
                        try:
                            loc.select_option(val)
                        except Exception:
                            loc.select_option(label=val)
                    elif tag.endswith("checkbox"):
                        loc.set_checked(bool(val))
                    elif tag.endswith("file"):
                        loc.set_input_files(c(val))
                    elif tag.endswith("range"):
                        loc.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }", str(val))
                    else:
                        loc.fill(str(val))
            return f

        # PDF
        tool("pdf-merge", "/pdf/merge", ["laporan-bagian-1.pdf", "laporan-bagian-2.pdf", "lampiran.pdf"])
        tool("pdf-split", "/pdf/split", ["dokumen-contoh.pdf"], sel(pages="1-2, 5"))
        tool("pdf-compress", "/pdf/compress", ["laporan-bergambar.pdf"], sel(quality="low"))
        tool("pdf-sign", "/pdf/sign", ["dokumen-contoh.pdf"],
             sel(signature="gambar-tanda-tangan.png", pages="6", position="bottom-right"))
        tool("pdf-protect", "/pdf/protect", ["lampiran.pdf"], sel(user_password="Contoh-123"),
             save_as="lampiran-terkunci.pdf")
        tool("pdf-unlock", "/pdf/unlock", ["lampiran-terkunci.pdf"], sel(password="Contoh-123"))
        if want("pdf-unlock"):
            k.go("/pdf/unlock")
            page.set_input_files("#file-input", c("lampiran-terkunci.pdf"))
            sel(password="salah")(page)
            page.click("#submit-btn")
            page.wait_for_selector("#result-error:visible", timeout=30_000)
            k.shot("pdf-unlock-gagal", "#result-area")
        if want("esign-pengguna"):
            k.go("/verifikasi-esign"); k.shot("esign-pengguna", ".tool-page, main")

        # Konversi Dokumen
        tool("convert-to-pdf", "/convert/to-pdf", ["nota-kegiatan.docx", "foto-kegiatan-1.jpg", "foto-kegiatan-2.jpg"])
        tool("convert-pdf-to-word", "/convert/pdf-to-word", ["dokumen-contoh.pdf"])
        tool("convert-ocr-pdf", "/convert/ocr-pdf", ["surat-hasil-pindai.pdf"],
             sel(mode="searchable", lang="Indonesian"), wait=180_000)

        # Spreadsheet
        tool("sheet-excel-to-pdf", "/spreadsheet/excel-to-pdf", ["rekap-januari.xlsx"],
             sel(size="A4", orientation="Landscape"))
        tool("sheet-merge", "/spreadsheet/merge", ["rekap-januari.xlsx", "rekap-februari.xlsx"], sel(prefix=True))

        # Gambar
        tool("image-compress", "/image/compress", ["foto-resolusi-tinggi.jpg"], sel(quality=60))
        tool("image-resize", "/image/resize", ["foto-resolusi-tinggi.jpg"], sel(mode="dimensions", width=1280))
        tool("image-remove-bg", "/image/remove-bg", ["objek-berlatar.jpg"], wait=600_000)

        # Audio & Video
        tool("media-compress-video", "/media/compress-video", ["rekaman-rapat.mp4"],
             sel(quality="Medium (28 – balanced)"), wait=300_000)
        tool("media-trim", "/media/trim", ["rekaman-rapat.mp4"], sel(start="00:00:05", end="00:00:12"),
             wait=300_000)

        # QR & Barcode (masukan teks)
        if want("qr-generate"):
            print("qr-generate")
            k.go("/qr/generate"); k.shot("qr-generate-1", ".tool-page")
            page.fill("#text-input", "https://tools.menpan.go.id")
            k.shot("qr-generate-2", ".tool-page")
            page.click("#submit-btn")
            page.wait_for_selector("#result-success:visible", timeout=30_000)
            page.wait_for_timeout(400)
            k.shot("qr-generate-3", ".tool-page")

        # Arsip
        tool("archive-zip", "/archive/zip", ["catatan.txt", "foto-kegiatan-1.jpg", "lampiran.pdf"],
             sel(archive_name="berkas-rapat"))

        # Kalkulator Tanggal
        if want("calc-date"):
            print("calc-date")
            k.go("/calc/date"); k.shot("calc-date-1", "main")
            page.fill("#d1-start", "2026-01-02")
            page.fill("#d1-end", "2026-12-31")
            page.dispatch_event("#d1-end", "change")
            page.fill("#d2-date", "2026-12-03")
            page.fill("#d2-days", "30")
            page.dispatch_event("#d2-days", "input")
            page.wait_for_timeout(300)
            k.shot("calc-date-2", "main")

        # Bandingkan Teks
        if want("text-diff"):
            print("text-diff")
            k.go("/text/text-diff"); k.shot("text-diff-1", "main")
            page.fill("#diff-left", "Rapat dilaksanakan pada hari Senin.\nTempat: Ruang Rapat Lantai 2.\nPeserta: 12 orang.")
            page.fill("#diff-right", "Rapat dilaksanakan pada hari Selasa.\nTempat: Ruang Rapat Lantai 2.\nPeserta: 15 orang.\nKonsumsi disediakan.")
            page.click("text=Compare")
            page.wait_for_timeout(300)
            k.shot("text-diff-2", "main")

        # Pembuat Kata Sandi
        if want("security-password"):
            print("security-password")
            k.go("/security/password-generator"); k.shot("security-password-1", "main")
            page.locator("#pw-length").evaluate("e => { e.value = 20; e.dispatchEvent(new Event('input')); }")
            page.click("button:has-text('Generate')")
            page.wait_for_timeout(300)
            k.shot("security-password-2", "main")

        ctx.close()
        browser.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:5002")
    ap.add_argument("--hanya", default="", help="daftar kunci dipisah koma, mis. pdf-merge,esign")
    a = ap.parse_args()
    run(a.url.rstrip("/"), {x for x in a.hanya.split(",") if x})
