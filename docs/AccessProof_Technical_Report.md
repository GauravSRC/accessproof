# AccessProof

## Offline AI for repeatable access inspections

Technical report  •  Open Innovation  •  iQOO Builders Cup

![AccessProof public website with the illustrated library ramp. The chair and its outline are synthetic.](presentation/media/homepage.png)

### Executive summary

When two shifts photograph a ramp from different places, the second picture may hide the very change a reviewer needs to see. AccessProof lets a campus operator save a reference, outline the approach and align the next visit with it. A small model on the Android phone suggests chairs and bicycles. A person checks the picture, adds corrections and saves the record locally.

The public website explains the decisions. A separate sign-in allows a team to compare selected visits. A hosted test with two synthetic images verified access restrictions and recovery after an interrupted upload. The offline journey ran in an Android emulator. A physical handset and an independent field study are still needed.

> The primary test is whether another person can judge the same area on both visits. A detector box alone cannot answer that question.

Team outlier  •  Gaurav Singh, lead  •  IIT (BHU) Varanasi  •  15 December 2026

---

## The second photograph

After a library event, a facilities operator sees a chair beside the ramp. Yesterday’s photograph starts at the top landing. Today’s includes the entire approach. The chair appears only in the second picture, but the first photograph leaves its previous location outside the frame. A reviewer cannot tell when the change happened.

![A. The reference includes both rails.](presentation/media/reference-scene.png)
![B. A chair appears inside the same view.](presentation/media/chair-scene.png)

The paired illustrations above come from the public walkthrough. The entrance, the dashed inspection outline and the candidate box are synthetic. Matching the two views makes a change easier to inspect. A single image cannot establish its physical dimensions.

### Who needs the comparison?

| Person | Task at hand | What the record must preserve |
|---|---|---|
| Operator or volunteer | Repeat an earlier visit | A named approach, visible landmarks and a region to match |
| Next shift | Understand a report without another trip | The reference, the new view, capture time and a clear decision |
| Facilities lead | Decide whether the location needs attention | What the operator observed, corrected or could not judge |

### A useful stopping point

If a rail is hidden or the bottom edge is missing, the operator can return to the marked viewpoint before leaving. If the view cannot be reproduced, a fresh reference is safer than treating a new angle as a continuation of the old comparison. A reviewer can still request an on-site assessment.

---

## Existing approaches and the gap

A checklist can ask whether a ramp was inspected. A photograph can show what the operator saw. A second operator still has to decide where to stand, how much of the route to include and whether an earlier judgement applies. AccessProof treats that repeat visit as the unit of work.

### What other work establishes

| Approach | Evidence | Question for AccessProof |
|---|---|---|
| Smartphone mapping | Morra and colleagues describe collecting smartphone imagery to analyse sidewalk features [1]. | Can a reviewer compare the same small region on successive visits? |
| Field photo validation | IQGeo describes visual feedback on field work in telecoms and utilities [2]. | Can an immediate retake prompt prevent an unusable comparison? |
| Photograph plus checklist | This is the proposed low-complexity control for the trial. | How often does a simple record already suffice, and how long does it take? |

No direct comparison with a commercial product has been performed. The research abstract and product description establish related work. Neither predicts the accuracy or value of this prototype.

### The proposed contribution

Combine a fixed reference, a user-confirmed area, early retake guidance, grouping across one scan and a saved human judgement. Each step can add work. The study must measure both the value of the comparison and the time it costs to create.

### Adoption hypothesis

Start with a facilities lead and two shifts at a permitted entrance. Count clarification calls and return visits alongside capture time. Ask whether avoided trips justify checkpoint setup, operator training and supported review. A future service would need suitable hosting terms, access controls and retention procedures. There are no customer, partnership or revenue results.

> A reasonable decision to stop would be a checklist that produces equally usable records with less operator effort.

---

## From registration to review

A checkpoint is a named view of one entrance, passage or ramp approach. The reference belongs to that checkpoint. Each return visit is a separate record.

### First visit

1. Choose an authorised, unoccupied area. Keep the full approach and at least two recognisable landmarks in frame.
2. Capture a reference. Tap 3–10 corners in order around the area to inspect. Save only when the outline covers the intended surface.

### Return visit

3. Open the checkpoint and choose Inspect again. Match the live image to the translucent reference. Check both near and far edges before confirming.
4. Hold still for the scan. Respond to a retake prompt or examine the selected view. Confirm or correct a candidate, record unsupported items manually or discard the scan.

![Review the area.](presentation/media/reference.png)
![Check the candidate.](presentation/media/chair.png)
![Retake in better light.](presentation/media/low-light.png)

These are screenshots of the three interactive states on the deployed website. The drawings explain the decisions. No browser inference, Android recording or measured detection is shown.

### After review

5. Reopen the timestamped visit in history and compare it with the reference. A saved local inspection needs no account.
6. For an approved team review, select the destination, sign in and explicitly authorise both photos and the record. An unshared visit stays on the phone.

---

## System architecture

Kotlin implements the Android application. CameraX supplies camera frames, LiteRT executes the bundled model and Room indexes local records in a database. The upper path below completes an inspection even when the network is unavailable.

![The upper path runs on Android. After operator approval, the lower path runs from the upload queue through Supabase to a signed-in reviewer.](presentation/media/architecture.png)

### Where decisions happen

The operator controls viewpoint, the outline and the recorded outcome. The phone computes quality signals and candidate boxes. The workspace receives a selected record after review. It has no role in running the detector or deciding that an approach is clear.

### Two different web audiences

The public Next.js homepage on Vercel serves an illustrated walkthrough, research context and proposal downloads. The separate /review route signs in a pre-created user, lists authorised workspaces and checks completed comparisons. The same website origin serves both routes.

### Failure boundary

If the optional service pauses or the network drops, keep the local history. Reopening a saved visit still works. Synchronisation requires a deliberate retry. The missing remote comparison is never evidence that a checkpoint was not visited.

---

## Camera geometry and quality

The camera supplies the latest available frame and discards superseded work. CameraX delivers colour pixels. The app rotates the image upright and uses that same geometry for the preview, evidence and analysis [3]. A separate worker runs detection so the preview can continue while the model is busy.

![Quality checks precede a model call. A failed observation sends the operator back to alignment.](presentation/media/pipeline.png)

### Keep the marked area consistent

The outline must be convex, with distinct ordered vertices and an area of at least 2% of the image. Coordinates are fractions of upright width and height. The preview scales uniformly and centres the image. Touches in the padding are ignored. This preserves display geometry but cannot undo a changed camera position.

### Provisional retake rules

The quality meter samples a 128 × 128 brightness image. Two successive suitable observations and explicit confirmation precede a scan. A problem during capture interrupts it.

| Signal | Current trigger | Intended response |
|---|---|---|
| Mean brightness | Below 42 or above 218 on an 8-bit scale | Add light or reduce glare |
| Edge detail | Laplacian variance below 54 | Check focus and clean the lens |
| Image change | Mean absolute difference above 17 versus the previous or anchor frame | Realign and hold still |
| Rotation | Gyroscope magnitude above 0.32 radians per second when available | Stabilise the phone |

A plain surface can look soft even when focused. A still camera can point at the wrong place. The thresholds require calibration on real devices.

---

## Detection and frame selection

The bundled EfficientDet-Lite0 model uses eight-bit quantisation. The app maps the model from an uncompressed asset into memory and runs the LiteRT 1.4.2 interpreter on the phone’s processor with two threads [4, 5]. No model download or remote prediction request is needed.

### One call at a time

During a scan, the app skips frames while a call is in progress. Selected camera timestamps must be at least 180 milliseconds apart. Five suitable observations complete a scan. The minimum interval is a scheduling rule. It cannot establish the achieved frame rate, latency, energy consumption or thermal behaviour.

![Example only. Frame four has the most in-region candidates. A tie would favour the later frame.](presentation/media/selection.png)

### From scores to a review image

1. Resize the upright image to 320 × 320 red, green and blue pixels. Decode the model’s offsets from 19,206 predefined reference boxes called anchors.
2. Use only bicycle and chair scores of at least 0.35. In score order, suppress a same-class box when its intersection over union exceeds 0.45 with a kept box. Keep up to 20. Intersection over union is the shared area divided by the combined area.
3. Keep candidates overlapping the marked region. Even a narrow overlap qualifies for a human check. Pair each observation with an available same-class track at overlap of at least 0.35. A track can match only once per frame.
4. Retain the frame with the most in-region candidates. Use its boxes with the grouping history from the scan. A transient candidate confined to another frame may disappear.

> The proposal’s adaptive scheduling example is hypothetical. This implementation uses a minimum interval, one outstanding call and a quality check.

---

## Human judgement and uncertainty

A machine observation describes the selected evidence. An operator decision records what a person concluded after looking at it. The app keeps these fields separate so a correction remains visible without rewriting the detector’s original observation.

| Machine observation | What it means | Next action |
|---|---|---|
| Potential obstruction candidate | A supported object box overlaps the inspection area in the image. | Inspect its actual position. Confirm or correct the finding, or add a manual note. |
| No supported object detected | No qualifying chair or bicycle was retained. | Check the whole scene for misses and other objects. Record a manual finding if needed. |
| Insufficient evidence | The scan could not support a normal automated judgement. | Follow the retake advice. Keep any manual observation distinct from automatic evidence. |

### Three ways a picture can mislead

**A chair beside the rail.** Perspective can project its box into the marked surface. A person must judge whether it affects movement and check any physical dimensions separately.

**A carton on the landing.** The detector does not propose cartons. A person can describe the item manually. An empty result must never substitute for reviewing the view.

**A doorway in shadow.** An image-wide brightness check can pass even when one area is hard to see. The operator can reject the capture and try again with a clearer view.

### What is saved

The operator can confirm a candidate, correct the finding, save a manual observation or record no finding when appropriate. Corrections and manual observations require text. The decision covers the visit as a whole. Discarding the scan leaves it out of history.

> AccessProof cannot measure clearance, determine compliance, certify accessibility or guide a person along a route.

---

## What stays on the phone

A saved visit includes a checkpoint reference, time, machine state, quality measurements, model and configuration identifiers, candidate details, the operator outcome and notes. The local database stores paths to private JPEG files. A separate queue remembers a selected upload destination and its state.

![Data boundary. Preview frames are transient. Only the pair and record selected by the operator cross into the team workspace.](presentation/media/data.png)

### A durable save

The application writes each image to a temporary file, flushes it and renames it before committing its database reference. Recovery checks for orphan files and flags missing evidence. A camera session or unsaved review draft can be lost when the process ends. A discarded scan should never appear as a saved inspection.

### A limited disclosure

Signing in alone does not authorise a transfer. The operator chooses a reviewed visit and approves its two images and associated record. The local queue binds the visit to the project, workspace and submitting user. Passwords and bearer tokens do not belong in that queue.

### Retention responsibility

Use a lock screen and restrict physical access. Uninstalling or clearing data can destroy unsynchronised history. A team member who already viewed an image may retain it after access changes. Define permission, retention, deletion and offboarding responsibilities before field collection. Avoid bystanders, names and sensitive locations.

---

## Recovering an interrupted upload

A transfer runs in the foreground at the operator’s request. Every retry must describe the same visit and evidence. This makes the effect of a successful retry predictable even if the first server response went missing.

![An approved upload reserves two slots. A retry returns to the same reservation and the service publishes only after both files pass its checks.](presentation/media/retry.png)

### A single reviewed visit

1. Sign in and verify workspace membership. The reserve_inspection database function binds the author and checks the checkpoint, polygon, reference digest and full submitted record.
2. Upload reference.jpg and visit.jpg into private paths scoped to the workspace, author and visit. Each slot is immutable. An existing file can satisfy a retry only if the downloaded bytes match the local bytes.
3. Call finish_inspection. The service checks for both object records and matches the expected byte counts and JPEG types. Only a completed record appears in the team comparison list.
4. Reopen the visit in the browser. The client checks each expected path, type, length and SHA-256 digest, a fingerprint of the bytes. It also decodes both images before showing a comparison.

### What an interruption means

With only one file present, finalisation fails and the reservation remains pending. Return to the original visit with the same account and workspace. If the payload, owner or file differs, investigate the conflict. Never replace the evidence to force completion. A matching hash detects altered bytes but cannot prove that the photographed scene is truthful.

---

## Who may see a visit?

The hosted pilot uses two pre-created, confirmed email and password users. Public signup is off and email confirmation remains enabled. Session state in the review browser stays in memory. Only the project URL and publishable key belong in a client build. User identity and workspace membership determine access.

### Workspace permissions

| Principal | Allowed | Denied or restricted |
|---|---|---|
| Anonymous visitor | View the public story and proposal | Read inspection rows or retrieve private evidence |
| Uninvited account | Sign in and use its own workspaces | List this workspace, claim a queued visit or fetch its photos |
| Submitting owner | Reserve, upload and finish an owned visit. Grant membership. | Overwrite a reserved image or change the original submission on retry |
| Invited member | Read completed visits in the shared workspace | Take over another author’s inspection or grant membership as a non-owner |

### Database and file boundaries

PostgreSQL row-level security evaluates access rules for each record [6]. All seven application tables have it enabled. Four authenticated database functions create a workspace, add a member, reserve an inspection and finish it. Helper functions stay in a schema outside the web data interface. The real hosted data interface rejected a request for that schema.

The private inspection-evidence bucket accepts only JPEG uploads of up to six mebibytes (6 MiB) each. Two Storage policies govern viewing and insertion [7]. The submitting author can read pending evidence. Other members may see checkpoint details once reserved, but only completed visits enter the comparison list.

### Signing out

Sign-out removes the comparison and requests revocation of the current session. A reload drops in-memory state. Previously issued access tokens can remain valid until expiry. The hosted test verified fresh anonymous requests after sign-out. It did not measure revocation delays.

---

## Verification record

The following checks describe prototype behaviour on 15 December 2026. Test counts describe software exercises. They cannot estimate field accuracy or energy consumption.

| Setting | Observed result | Boundary |
|---|---|---|
| Android local build | Nine Java Virtual Machine tests passed. The signed debug package included the uncompressed model and public project settings. | No phone installation or transfer |
| Android 15 emulator | Seven instrumented tests passed. A fixed camera image supported an offline save and reopened history. | No natural camera movement or physical heat |
| Isolated database | In-memory PostgreSQL exercised grants, policies, conflicts and partial uploads with simulated identity and storage. | No live web service in this test |
| Public website | Three illustrative states, six browser widths, two automated accessibility scans and both byte-matching downloads passed. | No accessibility certification |
| Live team review | Two ordinary users exercised authentication, reservation, object upload, finalisation, invitation and sign-out. | Synthetic data and browser requests only |

### One real service transaction

The uninvited user could not see the workspace or take over the reservation. With only the reference uploaded, completion failed. The original user retried and completed one inspection with two JPEGs totalling 5,399 bytes. Repeating finalisation preserved a single completion time.

The real file metadata contained the string image/jpeg and numeric byte counts matching both reservations. An independent audit found no pending or mismatched fixtures. After the owner granted access, the member could retrieve both images. Signed-out and public requests were denied.

> The earlier emulator run with a moving default scene timed out during alignment. A fixed test image made the repeat view reproducible. Real retake frequency is still unknown.

---

## Proposed evaluation

The primary question is whether a reviewer can judge the same area across visits. A usable record has an identifiable checkpoint, matched viewpoint, visible agreed region, legible evidence, timestamps and an explicit human outcome. Include abandoned and exhausted-retake attempts in the denominator.

![Proposed allocation of 80 clips. Keep ten clips from each of eight checkpoints together. The two held-out sites remain unseen during tuning.](presentation/media/allocation.png)

### Three comparison arms

| Arm | Method | Question |
|---|---|---|
| A | One ordinary photograph and a checkpoint checklist | How often is the simplest method sufficient? |
| B | The same model and score threshold at a fixed requested rate, without grouping or retake prompts | What does detection alone contribute? |
| C | Reference alignment, quality checks and within-scan grouping | Does guidance improve the final record enough to justify its cost? |

### Collection and separation

At each approved site, seek two chair scenes, two bicycle scenes, two observable views without either class, one incomplete view, one moving view and two lighting variants. Keep adjacent frames, references, recaptures and entire sessions in one split. Freeze the model and thresholds before opening sites G and H.

Replay the same clips for detector comparisons. Run a separate live exercise for guidance and operator effort. Vary the order across operators and locations. Two reviewers judge each record independently, with the capture method hidden where practical. Record disagreements before adjudication.

> The 80 clips are a sampling plan. No field dataset has been collected, and two held-out sites cannot establish broad generalisation.

---

## Metrics and device targets

Report denominators, missing observations and spread across locations. Avoid treating repeated frames from one scan as independent inspections. Preserve corrections and unsupported objects separately from machine predictions.

### Record usefulness and detection

| Measure | Calculation and interpretation |
|---|---|
| Usability | Usable records divided by all attempted visits. Report retakes, abandonments and reasons by site and arm. |
| Precision | Correct matched predictions divided by all predictions. Extra predictions for the same object count as false positives and duplicates. |
| Recall | Correct matched predictions divided by supported objects that were actually observable. Hidden objects are unobservable, never negatives. |
| Effort | Measure selection to save or abandonment, then reviewer opening to judgement. Report median, 95th percentile and sample count. |

For detection scoring, order predictions by score. Match each to one unused same-class annotation at intersection over union of at least 0.50. Report an undefined denominator as unavailable. This scoring threshold is separate from the app’s tracking and suppression thresholds.

### Proposed device checks

- Target the 95th percentile of frame-to-feedback time at or below 1,000 milliseconds. Aim for a retake prompt within 500 milliseconds of the first analysable defect.
- Run repeated inspections for 15 minutes. Record handset, operating system, brightness, charging state, ambient conditions, memory, thermal status and battery percentage points.
- Count preview draws, analysed frames and completed model calls separately. Report the five-frame scan length independently of individual feedback delays.

Use comparable clock sources. The app’s frame commit callback approximates display submission. Time visible prompts with a synchronised external camera. Missing traces and clock mismatches prevent a clean timing claim. Battery percentage changes are not measurements in joules.

---

## Reproduction and operations

Use the source repository with the checked-in dependency locks, Android wrapper and model. The public presentation and private console already share one deployment. The initial database migration is recorded as applied. Preserve it and use a new version for schema changes.

### Reproduce the checks

| Area | Starting point |
|---|---|
| Android | In apps/android use JDK 21 and Android SDK 35. Run the Gradle wrapper with verifyModel, assembleDebug and testDebugUnitTest. The offline path requires no credentials. |
| Web | In apps/web use Node 22. Run npm ci, npm run typecheck, npm run build and npm run test:browser with Playwright Chromium installed. |
| Database | In supabase/tests run npm ci and npm test for isolated checks. The supervised hosted test writes a synthetic workspace and two small images. |
| Study tooling | From the root run python -m unittest discover -s tools. Only the supplied synthetic fixture is suitable for an arithmetic check. |

### Free pilot limits

Vercel Hobby hosts the noncommercial presentation. Its pricing page lists 100 GB of monthly fast data transfer [8]. Supabase Free lists 500 MB database size per project, 1 GB file storage, 5 GB egress and 5 GB cached egress [9]. These terms were checked on 15 December 2026. Recheck them before a larger trial.

Verification downloads and repeated comparisons consume transfer. Use small staged JPEGs. Keep videos and study clips outside the hosted pilot. If a Free project pauses after low activity over seven days, use Restore project in the Supabase dashboard and wait for healthy status. The documented restoration window is one year [10].

### Next decision

Validate a fresh offline save, an in-place update preserving history and a real interrupted upload on a permitted phone. Agree retention, operator training and removal of access before field use. Stop expansion if staff cannot reliably reproduce a view or the review burden outweighs the benefit.

---

## Sources and asset credits

### Prior work and implementation

[1. Morra et al. (2024). Smartphone imagery and sidewalk accessibility. Philosophical Transactions A.](https://pubmed.ncbi.nlm.nih.gov/39533904/)

[2. IQGeo. NetLux AI field image validation. Vendor description.](https://www.iqgeo.com/products/netlux-ai)

[3. Android Developers. CameraX image analysis.](https://developer.android.com/media/camera/camerax/analyze)

[4. Google AI Edge. LiteRT for Android and the interpreter interface.](https://developers.google.com/edge/litert/android)

[5. LiteRT Community. EfficientDet-Lite0 model card and Apache 2.0 listing.](https://huggingface.co/litert-community/MediaPipe-ObjectDetector-EfficientDet-Lite0)

[6. Supabase. Row-level security in PostgreSQL.](https://supabase.com/docs/guides/database/postgres/row-level-security)

[7. Supabase. Storage access control.](https://supabase.com/docs/guides/storage/security/access-control)

### Hosting and project evidence

[8. Vercel. Plan allowances and data transfer.](https://vercel.com/pricing)

[9. Supabase. Free plan quotas.](https://supabase.com/pricing)

[10. Supabase. Pausing and restoring a project.](https://supabase.com/docs/guides/platform/free-project-pausing)

[11. AccessProof. Implementation and verification record.](https://github.com/GauravSRC/accessproof/blob/main/docs/DEPLOYMENT_STATUS.md)

[12. AccessProof. Study protocol and measurement definitions.](https://github.com/GauravSRC/accessproof/blob/main/docs/EVALUATION_PLAN.md)

[13. AccessProof. Android implementation and detector attribution.](https://github.com/GauravSRC/accessproof/tree/main/apps/android)

[14. AccessProof. Review database contract, policies and tests.](https://github.com/GauravSRC/accessproof/tree/main/supabase)

### Visual sources

Team outlier created the library entrance artwork and technical diagrams for AccessProof. The website captures use the anonymous synthetic walkthrough. The model is distributed separately with its licence and checksum in the Android project. No protected Android screen, participant photograph or private team workspace is reproduced.

[Public walkthrough and proposal downloads](https://accessproof-dun.vercel.app)
