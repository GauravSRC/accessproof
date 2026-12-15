"""Export via desktop Word in a separate hidden application instance on Windows."""
from pathlib import Path

from win32com.client import DispatchEx

DOCS = Path(__file__).resolve().parents[2] / "docs"

if __name__ == "__main__":
    word = DispatchEx("Word.Application")
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        proposal = word.Documents.Open(str(DOCS / "AccessProof_Proposal.docx"), False, True, False)
        try:
            # PDF, print quality, all pages, include document properties, bookmarks and structure tags.
            pdf = str(DOCS / "AccessProof_Proposal.pdf")
            proposal.ExportAsFixedFormat(pdf, 17, False, 0, 0, 1, 14, 0, True, True, 1, True)
        finally:
            proposal.Close(0)
    finally:
        word.Quit(0)
