"""Export the controlled Markdown subset in docs/IDEA.md as an editable Word proposal."""
import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT

DOCS = Path(__file__).resolve().parents[2] / "docs"
OUT = DOCS / "AccessProof_Proposal.docx"
INK, TEAL, GRAY, PALE, MINT = "102D3A", "06685D", "415B65", "EFF5F3", "CDE9E0"
BODY, DISPLAY = "Calibri", "Georgia"
WIDTH = 495
TOPICS = (
    "ROUND 1    /    OPEN INNOVATION", "EXECUTIVE SUMMARY", "INSPECTION WORKFLOW",
    "CONCEPT SCREENS", "SYSTEM ARCHITECTURE", "CAMERA AND VISION", "RELATED WORK",
    "PROPOSED PILOT", "EVALUATION DESIGN", "DEVICE TARGETS", "ADOPTION AND PRIVACY",
    "BUILD SCHEDULE", "COMPETITION ALIGNMENT", "REFERENCES",
)
doc = Document()
section = doc.sections[0]
section.page_height, section.page_width = Mm(297), Mm(210)
section.top_margin, section.bottom_margin = Pt(65), Pt(57)
section.left_margin, section.right_margin = Pt(50), Pt(50)
section.header_distance, section.footer_distance = Pt(24), Pt(24)
style = doc.styles["Normal"]
style.font.name, style.font.size = BODY, Pt(12.5)
style.paragraph_format.space_after = Pt(0)
style.paragraph_format.widow_control = False
for k in ("Heading 1", "Heading 2"):
    props = doc.styles[k].element.get_or_add_pPr()
    for border in props.findall(qn("w:pBdr")):
        props.remove(border)


def element(tag, **attrs):
    x = OxmlElement("w:" + tag)
    for k, v in attrs.items():
        x.set(qn("w:" + k), str(v))
    return x


def run(p, text, size=12, c=INK, bold=False, font=BODY):
    r = p.add_run(text)
    f = r.font
    f.name, f.size, f.color.rgb, f.bold = font, Pt(size), RGBColor.from_string(c), bold
    return r


def space(p, leading, after=0, before=0):
    fmt = p.paragraph_format
    fmt.line_spacing, fmt.space_before, fmt.space_after = Pt(leading), Pt(before), Pt(after)
    return p


def paragraph(text, size=12.5, leading=17, after=10, before=0, color=INK, bold=False, font=BODY, role=None):
    p = space(doc.add_paragraph(style=role), leading, after, before)
    for i, s in enumerate(text.split("**")):
        run(p, s, size, color, bold or bool(i % 2), font)
    return p


def furniture():
    h = space(section.header.paragraphs[0], 17)
    h.style = "Normal"
    h.paragraph_format.tab_stops.add_tab_stop(Pt(WIDTH), WD_TAB_ALIGNMENT.RIGHT)
    run(h, "AccessProof", 13, TEAL, True)
    run(h, "\tTEAM OUTLIER     /     15 DEC 2026", 10, GRAY, True)
    lines = element("pBdr")
    lines.append(element("bottom", val="single", sz="12", space="5", color=MINT))
    h._p.get_or_add_pPr().append(lines)
    f = space(section.footer.paragraphs[0], 15)
    f.style = "Normal"
    f.paragraph_format.tab_stops.add_tab_stop(Pt(WIDTH), WD_TAB_ALIGNMENT.RIGHT)
    run(f, "iQOO Builders Cup     /     India Edition", 10, GRAY)
    run(f, "\tOPEN INNOVATION      •      ", 10, TEAL, True)
    f._p.append(element("fldSimple", instr="PAGE"))
    run(f, "  /  14", 10, GRAY, True)


def link(title, url):
    p = space(doc.add_paragraph(), 16, 7)
    h = element("hyperlink")
    h.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = run(p, title, 12, TEAL)
    r.font.underline = True
    h.append(r._r)
    p._p.append(h)


def table(rows):
    t = doc.add_table(rows=len(rows), cols=2)
    t.autofit = False
    t._tbl.tblPr.append(element("tblInd", w=195, type="dxa"))
    widths = (143, WIDTH - 143)
    for c, w in zip(t.columns, widths):
        c.width = Pt(w)
    m = element("tblCellMar")
    for side in ("top", "bottom", "left", "right"):
        m.append(element(side, w=155 if side in ("top", "bottom") else 195, type="dxa"))
    t._tbl.tblPr.append(m)
    for i, (row, values) in enumerate(zip(t.rows, rows)):
        row._tr.get_or_add_trPr().append(element("cantSplit"))
        for j, (cell, value) in enumerate(zip(row.cells, values)):
            cell.width = Pt(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            fill = (MINT, PALE) if i % 2 == 0 else ("DDF2EA", "F8FAF9")
            cell._tc.get_or_add_tcPr().append(element("shd", fill=fill[j]))
            run(space(cell.paragraphs[0], 15.5), value, 12, TEAL if j == 0 else INK, j == 0)
    space(doc.add_paragraph(), 9)


def picture(alt, path):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(5), Pt(10)
    p.paragraph_format.line_spacing = 1.0
    shape = p.add_run().add_picture(str((DOCS / path).with_suffix(".png")), width=Pt(WIDTH))
    shape._inline.docPr.set("descr", alt)


def make_page(page, blocks):
    label = paragraph(f"{page:02}     /     {TOPICS[page-1]}", 11, 15, 11, color=TEAL, bold=True)
    if page > 1:
        label.paragraph_format.page_break_before = True
    for block in blocks:
        if block.startswith("# "):
            t1, t2 = block[2:].split(" — ")
            paragraph(t1, 54, 65, 4, 9, INK, True, DISPLAY, "Heading 1")
            paragraph(t2, 22, 29, 10, color=TEAL, bold=True)
        elif block.startswith("## "):
            paragraph(block[3:], 27, 35, 15, 0, INK, True, DISPLAY, "Heading 1")
        elif block.startswith("### "):
            paragraph(block[4:], 15, 20, 5, 6, TEAL, True, BODY, "Heading 2")
        elif block.startswith("> "):
            p = paragraph(block[2:], 16, 22, 16, 3, TEAL, False, DISPLAY)
            border = element("pBdr")
            border.append(element("left", val="single", sz=32, space=7, color="F2AA4C"))
            p._p.get_or_add_pPr().append(border)
            p.paragraph_format.left_indent, p.paragraph_format.right_indent = Pt(11), Pt(8)
            space(doc.add_paragraph(), 11)
        elif block.startswith("- "):
            rows = [re.fullmatch(r"- \*\*(.+?)\*\* (.+)", item).groups() for item in block.splitlines()]
            table(rows)
        elif block.startswith("!["):
            picture(*re.fullmatch(r"!\[(.+?)\]\((.+)\)", block).groups())
        elif block.startswith("["):
            link(*re.fullmatch(r"\[(.+?)\]\((.+)\)", block).groups())
        elif block.startswith("*") and not block.startswith("**"):
            paragraph(block.strip("*"), 11, 14, 11, 2, GRAY)
        elif page == 1:
            if block.startswith("**Team"):
                paragraph(block, 12, 17, 0, 12, TEAL)
            elif block.startswith("**iQOO"):
                paragraph(block, 13, 17, 22, 0, GRAY)
            else:
                paragraph(block, 14, 20, 10)
        else:
            paragraph(block)


if __name__ == "__main__":
    md = (DOCS / "IDEA.md").read_text(encoding="utf-8").strip()
    pages = re.split(r"\n\n(?=## )", md)
    assert len(pages) == len(TOPICS)
    meta = doc.core_properties
    meta.title = md.splitlines()[0][2:]
    meta.author, meta.last_modified_by = "Team outlier", "Team outlier"
    meta.created = meta.modified = datetime(2026, 12, 15)
    meta.subject = "Open Innovation · Round 1 proposal"
    meta.comments = ""
    furniture()
    for page, text in enumerate(pages, 1):
        make_page(page, text.split("\n\n"))
    doc.save(OUT)
