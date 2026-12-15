# Illustration and document sources

## Technical report, decks and film

The [presentation media](presentation/media) include public browser captures taken on 15 December 2026 at [AccessProof](https://accessproof-dun.vercel.app). The homepage, Reference, Chair and Low light controls, and their scene-only views show [original web illustrations](../apps/web/app/scene.tsx). The [web notes](../apps/web/README.md) credit the site fonts and icons. No authenticated page, native screenshot, handset photograph or real inspection was used.

The architecture, pipeline, frame-selection, retry and study-allocation diagrams come from editable PowerPoint shapes in [decks.py](../tools/submission/decks.py). The data boundary diagram comes from [data.mjs](../tools/submission/data.mjs). The example frame counts are illustrative. The study allocation is proposed. The report uses original text, with the references given in its final section.

The [narration](../deliverables/AccessProof_Narration.md) is original. The video uses the local [Piper](https://github.com/OHF-Voice/piper1-gpl) synthesiser and the [LJ Speech medium voice](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD) trained on the [public-domain LJ Speech dataset](https://keithito.com/LJ-Speech-Dataset/). No voice model, raw video, soundtrack or font file is redistributed in the repository. See [reproduction and checks](../tools/submission/README.md).

## Original proposal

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
python -m venv "$env:TEMP\accessproof-proposal"
$python = "$env:TEMP\accessproof-proposal\Scripts\python.exe"
& $python -m pip install -r tools/proposal/requirements.txt
& $python tools/proposal/figures.py
& $python tools/proposal/build.py
& $python tools/proposal/export.py
& $python tools/proposal/verify.py
```

The Word generator supports the heading, paired row, paragraph, caption, image and link forms used in this document. The export uses a separate hidden Word instance. The verifier compares links with the Markdown, checks the DOCX archive and embedded figures, checks PDF page labels and content bounds, and renders every page into `%TEMP%\accessproof-pages`. Inspect the PNGs for misplaced labels, readability, unexpected breaks and misleading captions after edits. Network reachability of links is a separate check. Pagination may vary with Office and font versions.
