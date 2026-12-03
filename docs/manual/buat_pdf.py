#!/usr/bin/env python3
"""Menyusun PDF Manual Book Tools PANRB dari docs/manual/panduan.md.

    uv run --with reportlab python docs/manual/buat_pdf.py

Hasil: docs/manual/manual-book-tools-panrb.pdf

Markdown yang dikenali sengaja sedikit: frontmatter sederhana, # (bab),
## dan ### (subbab), paragraf, daftar bernomor/berpoin (bertingkat dengan
3 spasi), gambar ![keterangan](path), kutipan > (kotak catatan), dan tabel
pipa. Teks sebaris: **tebal**, *miring*, `kode`.
"""
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = HERE / "panduan.md"
OUT = HERE / "manual-book-tools-panrb.pdf"
LOGO = ROOT / "static/img/logo-panrb.png"

MERAH = colors.HexColor("#B3262E")
GELAP = colors.HexColor("#1F1A1A")
ABU = colors.HexColor("#6B6363")
GARIS = colors.HexColor("#D9D2D0")
LATAR = colors.HexColor("#F6F1EF")
CATATAN = colors.HexColor("#FFF5DC")


# ── Huruf ────────────────────────────────────────────────
def _daftar_huruf():
    kandidat = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Italic.ttf", "/System/Library/Fonts/Supplemental/Courier New.ttf"),
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "C:/Windows/Fonts/ariali.ttf", "C:/Windows/Fonts/cour.ttf"),
    ]
    for reg, bold, ital, mono in kandidat:
        if all(Path(p).exists() for p in (reg, bold, ital, mono)):
            pdfmetrics.registerFont(TTFont("Isi", reg))
            pdfmetrics.registerFont(TTFont("Isi-Tebal", bold))
            pdfmetrics.registerFont(TTFont("Isi-Miring", ital))
            pdfmetrics.registerFont(TTFont("Kode", mono))
            pdfmetrics.registerFontFamily("Isi", normal="Isi", bold="Isi-Tebal", italic="Isi-Miring",
                                          boldItalic="Isi-Tebal")
            return
    raise SystemExit("Huruf TTF (DejaVu Sans atau Arial) tidak ditemukan.")


_daftar_huruf()

S = {
    "isi": ParagraphStyle("isi", fontName="Isi", fontSize=10.5, leading=15, textColor=GELAP, spaceAfter=6),
    "bab_no": ParagraphStyle("bab_no", fontName="Isi-Tebal", fontSize=12, leading=16, textColor=MERAH,
                             spaceAfter=2),
    "bab": ParagraphStyle("bab", fontName="Isi-Tebal", fontSize=22, leading=28, textColor=GELAP, spaceAfter=16),
    "h2": ParagraphStyle("h2", fontName="Isi-Tebal", fontSize=14, leading=19, textColor=GELAP, spaceBefore=12,
                         spaceAfter=6),
    "h3": ParagraphStyle("h3", fontName="Isi-Tebal", fontSize=11.5, leading=16, textColor=GELAP, spaceBefore=8,
                         spaceAfter=4),
    "sel": ParagraphStyle("sel", fontName="Isi", fontSize=9.5, leading=13, textColor=GELAP),
    "sel_kepala": ParagraphStyle("sel_kepala", fontName="Isi-Tebal", fontSize=9.5, leading=13, textColor=GELAP),
    "keterangan": ParagraphStyle("keterangan", fontName="Isi-Miring", fontSize=9, leading=12, textColor=ABU,
                                 alignment=TA_CENTER, spaceBefore=3, spaceAfter=10),
    "catatan": ParagraphStyle("catatan", fontName="Isi", fontSize=10, leading=14, textColor=GELAP),
    "toc1": ParagraphStyle("toc1", fontName="Isi-Tebal", fontSize=11, leading=16, leftIndent=0, spaceBefore=4),
    "toc2": ParagraphStyle("toc2", fontName="Isi", fontSize=10, leading=14, leftIndent=18),
}


# ── Teks sebaris ─────────────────────────────────────────
def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"`([^`]+)`", r'<font name="Kode" backColor="#F0EAE8">\1</font>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    return t


# ── Dokumen ──────────────────────────────────────────────
class Dok(BaseDocTemplate):
    def __init__(self, path, meta):
        super().__init__(str(path), pagesize=A4, leftMargin=2.5 * cm, rightMargin=2.2 * cm,
                         topMargin=2.4 * cm, bottomMargin=2.2 * cm, title=meta["judul"],
                         author="Kementerian PANRB", subject=meta.get("subjudul", ""))
        self.meta = meta
        f = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([
            PageTemplate("sampul", [f], onPage=self._sampul),
            PageTemplate("isi", [f], onPageEnd=self._kepala_kaki),
        ])
        self.bab_aktif = ""

    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph) and hasattr(fl, "_toc"):
            level, teks, kunci = fl._toc
            self.canv.bookmarkPage(kunci)
            self.canv.addOutlineEntry(teks, kunci, level=level, closed=level > 0)
            self.notify("TOCEntry", (level, teks, self.page, kunci))
            if level == 0:
                self.bab_aktif = teks

    def _sampul(self, c, doc):
        w, h = A4
        c.saveState()
        c.setFillColor(MERAH)
        c.rect(0, h - 1.2 * cm, w, 1.2 * cm, stroke=0, fill=1)
        c.rect(0, 0, w, 0.6 * cm, stroke=0, fill=1)
        if LOGO.exists():
            img = ImageReader(str(LOGO))
            iw, ih = img.getSize()
            lw = 4.2 * cm
            c.drawImage(img, (w - lw) / 2, h - 9.5 * cm, lw, lw * ih / iw, mask="auto")
        c.setFillColor(GELAP)
        c.setFont("Isi-Tebal", 30)
        c.drawCentredString(w / 2, h - 12.6 * cm, self.meta["judul"])
        c.setFont("Isi", 15)
        c.setFillColor(ABU)
        c.drawCentredString(w / 2, h - 13.7 * cm, self.meta.get("subjudul", ""))
        c.setStrokeColor(MERAH)
        c.setLineWidth(2)
        c.line(w / 2 - 2 * cm, h - 14.6 * cm, w / 2 + 2 * cm, h - 14.6 * cm)
        c.setFillColor(GELAP)
        c.setFont("Isi-Tebal", 12)
        c.drawCentredString(w / 2, 5.0 * cm, "KEMENTERIAN PENDAYAGUNAAN APARATUR NEGARA")
        c.drawCentredString(w / 2, 4.4 * cm, "DAN REFORMASI BIROKRASI")
        c.setFont("Isi", 11)
        c.setFillColor(ABU)
        c.drawCentredString(w / 2, 3.2 * cm, f"Versi {self.meta['versi']} · {self.meta['tanggal']}")
        c.restoreState()

    def _kepala_kaki(self, c, doc):
        w, h = A4
        c.saveState()
        c.setStrokeColor(GARIS)
        c.setLineWidth(0.6)
        c.line(self.leftMargin, h - 1.6 * cm, w - self.rightMargin, h - 1.6 * cm)
        c.line(self.leftMargin, 1.5 * cm, w - self.rightMargin, 1.5 * cm)
        c.setFont("Isi", 8.5)
        c.setFillColor(ABU)
        c.drawString(self.leftMargin, h - 1.35 * cm, f"{self.meta['judul']} · Versi {self.meta['versi']}")
        c.drawRightString(w - self.rightMargin, h - 1.35 * cm, self.bab_aktif)
        c.drawString(self.leftMargin, 1.0 * cm, "Kementerian PANRB")
        c.drawRightString(w - self.rightMargin, 1.0 * cm, f"Halaman {doc.page - 1}")
        c.restoreState()


# ── Pengurai Markdown ───────────────────────────────────
def baca_frontmatter(teks):
    m = re.match(r"---\n(.*?)\n---\n", teks, re.S)
    meta, revisi = {}, []
    for baris in m.group(1).splitlines():
        if baris.startswith("  - "):
            revisi.append([x.strip().strip('"') for x in baris[4:].strip("[]").split('", "')])
        elif ":" in baris and not baris.startswith(" "):
            k, v = baris.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    meta["revisi"] = revisi
    return meta, teks[m.end():]


class Penyusun:
    def __init__(self, lebar):
        self.lebar = lebar
        self.out = []
        self.bab = 0
        self.sub = 0
        self.gambar = 0
        self.kunci = 0

    def _judul(self, teks, gaya, level, tampil=None):
        self.kunci += 1
        p = Paragraph(inline(tampil or teks), gaya)
        p._toc = (level, teks, f"k{self.kunci}")
        return p

    def gambar_fl(self, path, ket, indent=0):
        p = (HERE / path).resolve()
        if not p.exists():
            raise SystemExit(f"Gambar tidak ada: {path}")
        iw, ih = ImageReader(str(p)).getSize()
        maks_w = self.lebar - indent
        w = min(maks_w, iw * 0.55)
        h = w * ih / iw
        if h > 11.5 * cm:
            h = 11.5 * cm
            w = h * iw / ih
        self.gambar += 1
        img = Image(str(p), width=w, height=h)
        bingkai = Table([[img]], colWidths=[w + 8])
        bingkai.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.6, GARIS),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ]))
        bingkai.hAlign = "CENTER"
        cap = Paragraph(inline(f"Gambar {self.bab}.{self.gambar} {ket}"), S["keterangan"])
        if not indent:
            return KeepTogether([Spacer(1, 4), bingkai, cap])
        wrap = Table([[bingkai], [cap]], colWidths=[self.lebar - indent])
        wrap.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                  ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        wrap.hAlign = "RIGHT"
        return wrap

    def tabel(self, baris):
        sel = [[c.strip() for c in b.strip().strip("|").split("|")] for b in baris]
        kepala, isi = sel[0], [r for r in sel[2:]]
        tanpa_kepala = not any(kepala)
        data = ([] if tanpa_kepala else [[Paragraph(inline(c), S["sel_kepala"]) for c in kepala]])
        data += [[Paragraph(inline(c), S["sel"]) for c in r] for r in isi]
        n = len(kepala)
        lebar_kolom = [self.lebar * (0.3 if n == 2 else 1 / n)] + [self.lebar * (0.7 if n == 2 else 1 / n)] * (n - 1)
        t = Table(data, colWidths=lebar_kolom, repeatRows=0 if tanpa_kepala else 1)
        gaya = [
            ("GRID", (0, 0), (-1, -1), 0.5, GARIS),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
        if not tanpa_kepala:
            gaya.append(("BACKGROUND", (0, 0), (-1, 0), LATAR))
        else:
            gaya.append(("BACKGROUND", (0, 0), (0, -1), LATAR))
        t.setStyle(TableStyle(gaya))
        return [t, Spacer(1, 8)]

    def catatan(self, teks):
        p = Paragraph(inline(teks), S["catatan"])
        t = Table([[p]], colWidths=[self.lebar])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), CATATAN),
            ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor("#E0A800")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        return [Spacer(1, 2), t, Spacer(1, 8)]

    def susun(self, md):
        baris = md.splitlines()
        i = 0
        while i < len(baris):
            b = baris[i]
            s = b.strip()
            if not s:
                i += 1
                continue
            if b.startswith("# "):
                self.bab += 1
                self.sub = 0
                self.gambar = 0
                judul = b[2:].strip()
                if self.bab > 1:
                    self.out.append(PageBreak())
                self.out.append(Paragraph(f"BAB {self.bab}", S["bab_no"]))
                self.out.append(self._judul(f"{self.bab}. {judul}", S["bab"], 0, judul))
            elif b.startswith("## "):
                self.sub += 1
                judul = b[3:].strip()
                self.out.append(self._judul(f"{self.bab}.{self.sub} {judul}", S["h2"], 1))
            elif b.startswith("### "):
                self.out.append(Paragraph(inline(b[4:].strip()), S["h3"]))
            elif s.startswith("!["):
                m = re.match(r"!\[(.*?)\]\((.*?)\)", s)
                self.out.append(self.gambar_fl(m.group(2), m.group(1)))
            elif s.startswith(">"):
                kumpul = []
                while i < len(baris) and baris[i].strip().startswith(">"):
                    kumpul.append(baris[i].strip().lstrip(">").strip())
                    i += 1
                self.out += self.catatan(" ".join(kumpul))
                continue
            elif s.startswith("|"):
                kumpul = []
                while i < len(baris) and baris[i].strip().startswith("|"):
                    kumpul.append(baris[i])
                    i += 1
                self.out += self.tabel(kumpul)
                continue
            elif re.match(r"(\d+\.|-)\s", s):
                i = self.daftar(baris, i)
                continue
            else:
                kumpul = [s]
                i += 1
                while i < len(baris) and baris[i].strip() and not re.match(r"(#|!\[|>|\||\d+\.\s|-\s)", baris[i].strip()):
                    kumpul.append(baris[i].strip())
                    i += 1
                # Baris "**Judul?**" diikuti jawaban: pertahankan pemisah baris.
                self.out.append(Paragraph("<br/>".join(inline(k) for k in kumpul), S["isi"]))
                continue
            i += 1
        return self.out

    def daftar(self, baris, i):
        """Daftar bertingkat. Gambar dan paragraf berindentasi ikut item di atasnya."""
        while i < len(baris):
            b = baris[i]
            s = b.strip()
            if not s:
                # Daftar berlanjut kalau baris berikut yang berisi masih berindentasi atau item baru.
                j = i + 1
                while j < len(baris) and not baris[j].strip():
                    j += 1
                if j < len(baris) and (baris[j].startswith("   ") or re.match(r"(\d+\.|-)\s", baris[j])):
                    i = j
                    continue
                return j
            indent = len(b) - len(b.lstrip())
            tingkat = indent // 3
            m = re.match(r"(\d+\.|-)\s+(.*)", s)
            kiri = 14 + tingkat * 16
            if m:
                tanda = m.group(1) if m.group(1) != "-" else ("•" if tingkat == 0 else "–")
                gaya = ParagraphStyle(f"li{tingkat}", parent=S["isi"], leftIndent=kiri + 6, bulletIndent=kiri - 8,
                                      spaceAfter=3)
                self.out.append(Paragraph(inline(m.group(2)), gaya, bulletText=tanda))
            elif s.startswith("!["):
                g = re.match(r"!\[(.*?)\]\((.*?)\)", s)
                self.out.append(self.gambar_fl(g.group(2), g.group(1), indent=kiri + 6))
            elif s.startswith(">"):
                self.out += self.catatan(s.lstrip(">").strip())
            elif indent == 0:
                return i
            else:
                gaya = ParagraphStyle("lanjut", parent=S["isi"], leftIndent=kiri + 6)
                self.out.append(Paragraph(inline(s), gaya))
            i += 1
        return i


def main():
    meta, md = baca_frontmatter(SRC.read_text(encoding="utf-8"))
    doc = Dok(OUT, meta)
    cerita = [NextPageTemplate("isi"), PageBreak()]

    # Riwayat revisi
    cerita.append(Paragraph("Riwayat Revisi", S["bab"]))
    data = [[Paragraph(x, S["sel_kepala"]) for x in ("Versi", "Tanggal", "Keterangan")]]
    data += [[Paragraph(inline(x), S["sel"]) for x in r] for r in meta["revisi"]]
    t = Table(data, colWidths=[2.5 * cm, 4 * cm, doc.width - 6.5 * cm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, GARIS), ("BACKGROUND", (0, 0), (-1, 0), LATAR),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    cerita += [t, PageBreak()]

    # Daftar isi
    cerita.append(Paragraph("Daftar Isi", S["bab"]))
    toc = TableOfContents()
    toc.levelStyles = [S["toc1"], S["toc2"]]
    toc.dotsMinLevel = 0
    cerita += [toc, PageBreak()]

    cerita += Penyusun(doc.width).susun(md)
    doc.multiBuild(cerita)
    print(OUT.relative_to(ROOT), f"{OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
