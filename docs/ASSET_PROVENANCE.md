# Illustration and document sources

The submission uses original vector illustrations made for AccessProof with [figures.py](../tools/proposal/figures.py). The script draws shapes, labels and charts directly in SVG, then renders PNGs at double resolution. The SVGs use presentation attributes with no inline styles, external resources or scripts. Arial, Calibri and Georgia come from the local Windows and Office installation. No standalone fonts, campus photographs, third-party icons, competition logos or device images are distributed.

| Files in [assets](assets) · SVG and PNG | Content and origin |
|---|---|
| cover | Invented south entrance. Both visits, times, chair box and inspection polygon are illustrative. |
| workflow | The proposed six-step operator journey. |
| screens, reference, chair, retake | Three synthetic concept views, grouped and individual. The views illustrate intended decisions. They are distinct from app screenshots and inference outputs. |
| architecture, pipeline | AccessProof design diagrams showing the offline path, optional workspace and failure cases. |
| pilot | The proposed eight-checkpoint allocation from the [study plan](EVALUATION_PLAN.md). No clips have been collected. |
| scheduling | Hypothetical model-call arithmetic. The time mix is assumed. No device or energy measurements appear in this chart. |
| scoring | Original plot of the [published challenge rubric](https://iqoobuilderscup.reskilll.com/). Values are point allocations. |
| roadmap | Team plan against [competition dates](https://iqoobuilderscup.reskilll.com/terms/). Later rounds depend on selection. |

[IDEA.md](IDEA.md) supplies the editable text and figure order for both proposal exports. Its final section contains clickable references. See the [research ledger](RESEARCH_LEDGER.md) for source limitations. The detector within the Android project is a separately attributed third-party model.

## Rebuild the proposal on Windows

Use Python 3.11, desktop Microsoft Word and the fonts listed above. From the repository root in PowerShell, use an isolated environment. Rebuilding overwrites generated figures, DOCX and PDF. Close the exported files first and make text changes in the Markdown source.

```powershell
py -3.11 -m venv "$env:TEMP\accessproof-proposal"
$python = "$env:TEMP\accessproof-proposal\Scripts\python.exe"
& $python -m pip install -r tools/proposal/requirements.txt
& $python tools/proposal/figures.py
& $python tools/proposal/build.py
& $python tools/proposal/export.py
& $python tools/proposal/verify.py
```

The Word generator supports the heading, paired row, paragraph, caption, image and link forms used in this document. The export uses a separate hidden Word instance. The verifier compares links with the Markdown, checks the DOCX archive and embedded figures, checks PDF page labels and content bounds, and renders every page into `%TEMP%\accessproof-pages`. Inspect the PNGs for misplaced labels, readability, unexpected breaks and misleading captions after edits. Network reachability of links is a separate check. Pagination may vary with Office and font versions.
