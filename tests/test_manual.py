"""Manual Book (docs/manual/panduan.md) harus mengikuti katalog Tool."""
import re
from pathlib import Path

import catalog

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "docs/manual/panduan.md"


def _bagian():
    """Kategori (#) beserta judul Tool (##) di bawahnya."""
    hasil, kategori = {}, None
    for baris in MANUAL.read_text(encoding="utf-8").splitlines():
        if baris.startswith("# "):
            kategori = baris[2:].strip()
            hasil[kategori] = set()
        elif baris.startswith("## ") and kategori:
            hasil[kategori].add(re.sub(r"\s*\(langkah demi langkah\)$", "", baris[3:].strip()))
    return hasil


def test_setiap_tool_punya_bagian_di_kategorinya():
    bagian = _bagian()
    hilang = []
    for cat in catalog.TOOL_CATEGORIES:
        for tool in cat["tools"]:
            if tool["path"] == "/verifikasi-esign":
                if "Verifikasi Esign" not in bagian:
                    hilang.append("Verifikasi Esign (bab sendiri)")
            elif tool["name"] not in bagian.get(cat["name"], set()):
                hilang.append(f"{cat['name']} › {tool['name']}")
    assert not hilang, "Tool belum ada di Manual Book: " + ", ".join(hilang)


def test_gambar_yang_dirujuk_ada():
    teks = MANUAL.read_text(encoding="utf-8")
    rujukan = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", teks)
    assert rujukan
    hilang = [r for r in rujukan if not (MANUAL.parent / r).resolve().exists()]
    assert not hilang, f"Gambar tidak ada: {hilang}"
