# Rebuild the presentations, report and film

Run these PowerShell commands from the repository root using Python 3.12 x64 and Node 22. The document generators use Windows fonts including Arial and Georgia. Export uses an existing desktop installation of PowerPoint and Word. The [published files](../../README.md) can be read without running the generators. See [asset credits](../../docs/ASSET_PROVENANCE.md) for illustration and voice sources.

## Environment

```powershell
python -m venv .local/pack
$py = ".\.local\pack\Scripts\python.exe"
& $py -m pip install -r tools/submission/requirements.txt
Push-Location apps/web
npm.cmd ci
npx.cmd playwright install chromium ffmpeg
Pop-Location
```

## Documents

The generators overwrite their outputs. Close existing exports and keep edits in [decks.py](decks.py) and the [report Markdown](../../docs/AccessProof_Technical_Report.md). The report uses a horizontal rule between pages. The presentation notes include timings and evidence references.

```powershell
node tools/submission/data.mjs
& $py tools/submission/decks.py
& $py tools/submission/export.py slides
& $py tools/submission/report.py
& $py tools/submission/export.py report
& $py tools/submission/verify.py
```

The slide export crops five editable diagrams for reuse. Changing slide order or dimensions may require updating the crop coordinates in [export.py](export.py). Check every full slide, figure and report page for legibility and fit in `.local/render/`. To check the existing Round 1 proposal separately, follow its [verification instructions](../../docs/ASSET_PROVENANCE.md#rebuild-the-proposal-on-windows).

## Narrated concept and web walkthrough

The documents can use the committed website images. The film requires a fresh recording. The capture script opens only the anonymous public homepage in a new Chromium context. It refreshes seven public stills and saves the recording and click times to `.local/media/`. Inspect the recording before use. If the public illustrations have changed, refresh the documents after capture for consistency.

```powershell
node tools/submission/capture.mjs
& $py -m piper.download_voices --download-dir .local/media en_US-ljspeech-medium
& $py tools/submission/narrate.py
node tools/submission/scenes.mjs
& $py tools/submission/video.py
& $py tools/submission/check_video.py
```

The voice download is needed once. [narrate.py](narrate.py) checks both voice files by SHA-256 and runs Piper locally. Each second-level heading in the [narration](../../deliverables/AccessProof_Narration.md) starts a scene. Keep one spoken cue per nonblank line and adjust the corresponding highlights in [scenes.mjs](scenes.mjs) and browser cuts in [video.py](video.py) when restructuring scenes. Synthesis and capture timing can vary. Recheck the [storyboard and phone shot list](../../deliverables/AccessProof_Storyboard.md) against the new edit.

The output is `deliverables/AccessProof_Demo.mp4` with burned-in captions and a separate [SRT file](../../deliverables/AccessProof_Demo.srt). The checker compares subtitle timing and text against the script, decodes every frame, measures loudness and writes sample frames to `.local/render/probe.pdf`. Play the film with audio and inspect the transitions, labels and cuts. Keep raw recordings, model files, caches, private evidence and the final MP4 outside version control.
