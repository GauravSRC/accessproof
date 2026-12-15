"""Render all pages for manual review, then verify document, page and reference structure."""
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import pymupdf

DOCS = Path(__file__).resolve().parents[2] / "docs"
SOURCE = (DOCS / "IDEA.md").read_text(encoding="utf-8")
OUTPUT = Path(tempfile.gettempdir()) / "accessproof-pages"
OUTPUT.mkdir(exist_ok=True)
print(f"Review PNGs in {OUTPUT}")

with pymupdf.open(DOCS / "AccessProof_Proposal.pdf") as pdf:
    urls = set()
    problems = []
    for p in pdf:
        p.get_pixmap(matrix=pymupdf.Matrix(1.35, 1.35)).save(OUTPUT / f"page-{p.number+1:02}.png")
        title = next((s for s in p.get_text().splitlines() if re.match(r"^\d{2}\s+/", s)), None)
        bounds = [b[3] for b in p.get_text("blocks") if 52 < b[1] < 791]
        print(p.number+1, title, "body bottom", round(max(bounds, default=0)))
        if title is None or not title.startswith(f"{p.number+1:02d}") or max(bounds, default=0) > 789:
            problems.append(f"Check page {p.number+1}.")
        urls.update(item.get("uri") for item in p.get_links() if "uri" in item)
    expected = set(re.findall(r"\]\((https://[^\)]+)\)", SOURCE))
    assert urls == expected, (expected - urls, urls - expected)
    assert len(pdf) == 14 and not problems, (len(pdf), problems)
    print("PDF", len(pdf), "pages,", len(urls), "distinct links,", len(pdf.get_toc()), "bookmarks")

with ZipFile(DOCS / "AccessProof_Proposal.docx") as z:
    assets = [x for x in z.namelist() if x.startswith("word/media/")]
    relationships = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    assert {r.attrib["Target"] for r in relationships if r.get("TargetMode") == "External"} == expected
    assert len(assets) == 9 and z.testzip() is None
    print("Word document intact,", len(assets), "embedded diagrams and all links accounted for.")
