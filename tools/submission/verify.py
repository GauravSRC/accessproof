"""Check exported documents against their editable sources from the repository root."""
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile

import pymupdf as pdf
from docx import Document
from pptx import Presentation

DOCS = Path("docs")
SITE = "https://accessproof-dun.vercel.app"
REPO = "https://github.com/GauravSRC/accessproof"


def compact(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return "".join(c for c in normalized if c.isalnum())


def check_export(file, expected_pages, targets):
    with ZipFile(file) as archive:
        assert archive.testzip() is None, file
        for name in archive.namelist():
            if name.endswith(".rels"):
                assert b'file:/' not in archive.read(name).lower(), (file, name)

    with pdf.open(file.with_suffix(".pdf")) as output:
        assert len(output) == expected_pages, file
        assert output.metadata["author"] == "Team outlier", file
        found = set()
        pages = []
        for page in output:
            for link in page.get_links():
                found.add(link["uri"].rstrip("/"))
            for block in page.get_text("blocks"):
                assert page.rect.contains(pdf.Rect(block[:4])), (file, page.number + 1, block[:4])
            pages.append(compact(page.get_text()))
        assert found == {url.rstrip("/") for url in targets}, (file, found)
    print(file.stem, len(pages), "pages and", len(found), "distinct PDF links")
    return pages


def check_slides(stem, count):
    file = DOCS / "presentation" / f"AccessProof_{stem}.pptx"
    pages = check_export(file, count, [SITE, REPO])
    deck = Presentation(file)
    assert len(deck.slides) == count
    assert abs(deck.slide_width / deck.slide_height - 16 / 9) < .001
    seconds = 0
    for i, slide in enumerate(deck.slides):
        notes = slide.notes_slide.notes_text_frame.text
        seconds += int(re.match(r"Allow (\d+) seconds", notes)[1])
        assert "https://" in notes and len(notes.split()) >= 20, (file, i + 1)
        for shape in slide.shapes:
            if shape.has_text_frame:
                assert compact(shape.text) in pages[i], (file, i + 1, shape.text)
    print("Checked editable text and speaker notes for", seconds, "seconds")


def check_report():
    file = DOCS / "AccessProof_Technical_Report.docx"
    source = file.with_suffix(".md").read_text(encoding="utf8")
    targets = set(re.findall(r"\]\((https://[^)]+)\)", source))
    assert len(targets) == 15
    pages = check_export(file, 16, targets)
    report = Document(file)
    assert len(report.inline_shapes) == source.count("![") == 12
    headings = re.findall(r"^## (.+)$", source, re.M)
    assert headings == [p.text for p in report.paragraphs if p.style.name == "Heading 1"]
    assert len(headings) == len(pages)
    for i, title in enumerate(headings):
        assert compact(title) in pages[i], (i + 1, title)
    assert {r.target_ref for r in report.part.rels.values() if r.is_external} == targets
    print("Checked report headings, figures and Word links")


if __name__ == "__main__":
    check_slides("Final_Presentation", 14)
    check_slides("Short_Deck", 6)
    check_report()
