# Test the inspection, then the detector

**State on 15 December 2026** · No field observations or handset performance measurements. The CSV in fixtures is deliberately synthetic test input. The numbers below are targets and study design choices.

## Primary question

Can an independent reviewer judge the same area across two visits? A usable record has an identifiable checkpoint, matching viewpoint, visible agreed polygon, legible evidence, timestamps and explicit human outcome. Count unusable, aborted and exhausted-retake attempts in the denominator. Ask two reviewers independently, hide the capture method where practical, record disagreement and adjudicate before comparing arms. Report counts by site, lighting and arm alongside pooled counts. Do not count frames as independent users or trials.

## Collection and allocation

Get site permission and participant consent. Use unoccupied areas and staged objects without impeding an active route. Keep clips, identifiers and logs in ignored field-data/ under controlled access. Remove captures containing people. Agree who can view the study and the deletion date before collection.

- Preassign checkpoints A–D to development, E–F to tuning and G–H to held-out evaluation. Ten short clips each gives 40 / 20 / 20. Assign entire sessions uniquely to one split. Keep recaptures, adjacent frames and references together. Freeze thresholds and model hash before opening G–H.
- Per site seek two chair views, two bicycle views, two observable views without either class, one incomplete framing, one moving view and two lighting variations. Annotate what was actually visible. A hidden object is unobservable, never a negative. Include unsupported items as manual cases.
- For algorithm comparisons replay the same clips and log input timing. For guided retakes and human effort run matched live tasks, counterbalance arm order by operator and site, and keep these new trials separate from the 80-clip replay. Do not infer live usability from replay.
- Compare (A) ordinary photograph plus checkpoint checklist, (B) same detector and confidence at a fixed requested cadence without grouping or retake prompts, and (C) guided capture with quality gating and grouping. Predeclare the requested fixed rate, measure actual completions and drops. The production app implements C. A and B are study controls to run separately.

## Scoring sheet

Use one row per arm and unique task/clip ID as in [the synthetic fixture](../fixtures/synthetic-pilot.csv). Label observable supported objects inside the agreed region by class and box on the retained frame before seeing predictions. For comparable clip scoring, define the evaluation instant in advance, record any abstention, and count missed observable objects as FN. Greedily match predictions in descending score to one unused same-class annotation at IoU ≥ 0.50. Extra reports on the same object count as duplicates and FP. Report unsupported/manual corrections separately. Tabulate unusable but observable vs unobservable. For photo-only and unobservable rows use zero detection counts, excluded from detection metrics.

| Measure | Definition |
|---|---|
| Usability and retakes | Usable / all attempts, total repeat captures, attempts with a retake / attempts and reasons |
| Detection | Precision TP/(TP+FP), recall TP/(TP+FN), FP duplicates per scan, by class and checkpoint. Undefined denominators stay null |
| Effort | Start of checkpoint selection to durable save or abandonment, then separate reviewer opening to recorded judgment. Milliseconds, median and nearest-rank p95 with n |
| Feedback | Camera sensor timestamp to hardware frame commit callback on the same monotonic clock. Report each feedback kind separately, count missing/uncommitted frames. Include waiting, analysis and UI work |
| Retake onset | First analysable frame independently judged defective to first matching displayed prompt, including skipped frames and scheduling. Count missed prompts and report delays individually |
| Window | From alignment confirmation to completed scan, plus first to last included sensor timestamps. Report separately from each feedback result |
| Rates | Count preview draws, analysed frames and actual model calls separately per elapsed camera session second. Report active scan intervals too. Analysis callbacks do not reveal all upstream drops |
| Resources | PSS over time, OS thermal status where available, battery percentage points with charging disabled, ambient temperature, device, OS, build, model and initial state |

### Targets and limitations

Aim for p95 ≤ 1,000 ms to rendered feedback, retake guidance ≤ 500 ms from the first analysable problem frame, fresh-install offline capture through reopened history, and 15 minutes of sustained use. A commit callback is a proxy for display submission. Verify actual display timing and retake onset with a synchronised external recording or trace. An onDraw callback alone cannot establish these targets. Unknown timestamp domains, missed prompts or missing trace spans preclude a clean pass. Repeat sustained runs at matched screen brightness, frame size, battery level, radio settings, temperature and cooling intervals. Report observed throttling, interruptions and crashes. Never equate battery percentage with joules.

Two held-out sites cannot establish generalisation. Report raw counts, operator learning effects, scene changes, abstentions and site-level spread. A larger trial should vary campuses, devices and seasons. Do not derive clearance or compliance from these labels.

## Reproduce summaries

From repository root with Python 3.11 or newer, run `python tools/evaluate.py pilot fixtures/synthetic-pilot.csv` to check arithmetic and `python -m unittest discover -s tools` for leakage and timestamp tests. Replace the fixture with an adjudicated CSV for real results. Run `python tools/evaluate.py trace field-data/trace.jsonl` on one raw AccessProof log stream. The tool refuses to align unrelated clocks and reports missing pairs. It cannot adjudicate first defective frame, infer unseen frames or prove a sustained run from a partial trace.

## Scheduling illustration

At 10 calls/s for 900 s the fixed schedule requests 9,000 calls. Assume 3 calls/s during 80% and 10 during 20%. The weighted rate is 4.4 calls/s, yielding 3,960 calls, 56% fewer by arithmetic. This mix is hypothetical. Illustrative scheduling arithmetic; not measured battery, latency, accuracy or energy savings.
