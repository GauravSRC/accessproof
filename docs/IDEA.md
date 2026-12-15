# AccessProof — Offline AI for Repeatable Access Inspections

**iQOO Builders Cup — India Edition** · Open Innovation · Round 1

![Synthetic comparison of the same entrance at two times. A chair now appears in the marked area.](assets/cover.svg)

*Illustrative scene. Teal marks the inspection area. The amber box is a simulated suggestion.*

> Has the approach changed since the last visit?

AccessProof helps a campus team revisit the same entrance, document what it can see and flag what needs another look.

**Team outlier** · Gaurav Singh, lead · IIT (BHU) Varanasi · 15 December 2026

## The problem with a second photo

> A morning photo shows the full entrance. An afternoon photo shows the door. Did the chair disappear, or did the photographer step past it?

Imagine the entrance on the cover after a campus event. A shift supervisor wants to know whether to send someone back. Even a sharp photo can leave that question open if the approach falls outside the frame.

### What AccessProof would change

An operator registers a checkpoint once. On each visit the Android phone helps reproduce the view, asks for a better observation when necessary and highlights chair or bicycle candidates locally. The operator checks the image, corrects the record and saves it for comparison. No account or network is needed for this design.

- **Facilities operator** Revisit a known entrance, ramp approach or short passage. Capture the part that matters to the next shift.
- **Accessibility volunteer** Flag what the model misses. A delivery carton, for example, needs a manual note even if the detector returns nothing.
- **Shift supervisor** Compare timestamped observations, then decide whether to request a new view, inspect in person or arrange follow-up.

### The test of usefulness

Would another reviewer be able to explain what changed without asking the operator to return? We propose comparing the phone workflow with ordinary photographs and a fixed-rate detector across eight checkpoints. The pilot, device targets and business case remain untested.

*This is an idea submission. All illustrated visits are fictional. No field or handset results are claimed.*

## Repeat the view, then review it

> Start with a location that someone will inspect again. Use stable features in the scene to guide the next visit.

![Register, mark, revisit, observe, review and compare the evidence in six steps.](assets/workflow.svg)

### One checkpoint, two visits

The operator names the south entrance and captures a reference with the threshold and both rails in view. They trace the relevant area as a polygon on that image. A reference records a viewpoint. It makes no claim about conditions at the time.

On the next round, a translucent reference helps the operator match the rails and door frame. They confirm that the outline still covers the approach. If the view has shifted, they realign or record a new reference before relying on the outline.

### A useful handover

Suppose a chair appears in several frames. The phone groups repeated observations during that scan. The operator checks the selected image, records what they see and saves it. A later visit remains a separate record even if the same chair reappears.

*A valid comparison requires visible landmarks and a comparable area. A steady phone pointed at the wrong doorway is still the wrong view.*

## Three possible observations

![Illustrative app screens for no supported match, a chair candidate and an image too dark to review.](assets/screens.svg)

- **No supported object detected** Review required. Check the entire marked area. A missed chair, an unsupported object and an empty approach could produce the same output.
- **Potential obstruction candidate** Review required. Confirm, dismiss or correct the suggestion. A chair behind a railing may overlap the polygon in the image.
- **Insufficient evidence** Capture again. Explain the problem while the operator is present. For example, ask them to hold still, improve lighting or realign.

The saved record distinguishes the automated observation from the human decision. A failed detector must remain visible as an error and allow manual reporting.

*Concept screens only. The illustrations show neither live inference nor captured field evidence.*

## What runs on the phone

> The operator should be able to finish a round in airplane mode, including on the first launch after installation.

![Offline Android capture and review above an optional, explicitly selected sync path.](assets/architecture.svg)

### The local record

Kotlin and CameraX supply a live preview and a separate analysis stream [7]. The design uses a bundled CPU model [8, 9]. Room links checkpoints, polygons, visits and decisions to app-managed evidence files. Keep capture times, class, model version and configuration with each observation.

Write the image durably before committing its database reference. A cancelled scan should leave no completed visit. On restart, surface a missing image as incomplete and let the user retry a failed save after freeing space.

### Optional team review

Only a reviewed record explicitly associated with a workspace can enter the upload queue. A disconnected phone still retains its local history. Public downloads and the illustrated web walkthrough need no cloud account.

## From a frame to a finding

![A quality check precedes detection, overlap filtering, short-term grouping and human review.](assets/pipeline.svg)

### Check the observation first

Analyse the latest available frame off the UI thread. Use luminance to flag exposure, Laplacian variance to flag blur, and frame changes plus available motion sensing to flag movement. Thresholds need tuning. A blank wall can score poorly for sharpness even when in focus.

### Keep coordinates consistent

Start with EfficientDet-Lite0 INT8 at 320 × 320 on the CPU [8, 9]. Map boxes back to upright image coordinates before testing overlap with the operator’s polygon. Limit automatic candidates to chair and bicycle. A two-dimensional intersection only directs attention.

### Reduce repeated alerts

Associate same-class boxes by intersection over union, the shared box area divided by their combined area. Reset after a substantial viewpoint change. Keep a timestamped frame for review. Test adjacent chairs and brief appearances for mistaken merges or misses.

*Detection confidence, image quality and operator judgment answer different questions. Keep all three separate.*

## What the idea builds on

> Smartphone surveys, guided photography, offline detection and before-and-after records all have precedents.

### Research and related products

- **Sidewalk AI Scanner** Morra and colleagues describe crowd participation with smartphone imagery and analysis of sidewalk features [3]. This supports studying phone-based observations.
- **Open Walks** MIT Senseable City Lab proposes a browser-based sidewalk mapping workflow with multimodal analysis [4]. Its unit of interest is a sidewalk segment.
- **NetLux AI** IQGeo describes automated field photo checks, offline analysis and immediate feedback for telecom and utility work [5].
- **RoadBounce** The vendor describes phone camera detection and reporting of potholes [6]. A road survey and a repeat entrance check have different review tasks.

*The first source is a research publication. The second is a project description. The last two describe vendor capabilities. None gives a performance estimate for AccessProof.*

### The question we can test

We combine one registered view, an operator-confirmed region, specific retake prompts, local object candidates, grouping within the scan and a human decision. The test is whether that combination improves evidence another person can use at a reasonable cost in time and phone resources.

A simpler process could work as well. If a consistent checklist produces equally useful records with less effort, retain it and reconsider the detection step.

## A pilot with eight checkpoints

> Plan ten short clips per location. Keep each checkpoint and its capture sessions in a single partition.

![Proposed development split of 40, tuning split of 20 and held-out split of 20, across eight locations.](assets/pilot.svg)

### What to collect

With permission, vary lighting, movement and framing. Include visible supported objects, observable scenes without them, unsupported objects and views where an answer is impossible. Stage examples away from active routes. Keep repeated takes and near-duplicate frames together.

### How to compare

- **A · Photo and checklist** Photograph the checkpoint and record the finding without app guidance. Use the same inspection brief in every condition.
- **B · Fixed-rate detector** Run the same model on a fixed schedule with no guidance or temporal grouping. Count repeated suggestions.
- **C · Guided inspection** Align, check quality, group candidates and ask for a separate operator decision.

Use paired live tasks to test retakes and time. Replay identical clips for detector comparisons. Rotate task order across operators. Freeze thresholds after tuning and open the two held-out locations once. Report their counts separately. They cannot establish general performance across campuses.

## What counts as evidence

> The primary outcome is the fraction of attempted inspections that produce a record another person can use.

### Review the record before scoring the model

Ask two reviewers to label the reference and visit independently, hiding the workflow where possible. Require a matched location, visible region, sufficient detail and a timestamped decision. Keep failures in the denominator. Adjudicate disagreements and report how often they occurred.

- **Usable records** Divide usable records by all attempts. Also report attempts requiring a retake and the number of extra captures per attempt.
- **Precision and recall** Match suggestions to visible same-class objects one to one at an intersection over union of at least 0.50. Divide matches by suggestions for precision and by eligible objects for recall. Report per class.
- **Duplicate findings** Count additional suggestions for an already matched object per scan. Keep those suggestions in the precision denominator.
- **Time and burden** Time checkpoint selection through durable save. Separately time a reviewer from opening the pair to a decision. Include retries and report abandoned tasks.

### When the scene cannot be judged

A cropped-out approach is unobservable. Report it separately from a visible approach with no supported object. Count false reassurance on inadequate views, including any that reach the ordinary no-detection path.

*Report raw numerators and denominators, including rejected views. Mark zero-denominator rates undefined. Do not pool near-identical frames as independent visits.*

## How fast is useful?

- **Feedback target** Aim for p95 ≤1,000 ms from the source frame timestamp to rendered feedback. Include scheduling, processing and rendering. Report any deliberate multi-frame window separately.
- **Retake target** Show the prompt within 500 ms of the first analysable frame exhibiting the problem. Preserve onset times, misses and delayed prompts.
- **Endurance target** Run for 15 minutes and check capture, review, save and reopening offline. Test first launch separately with a fresh install.

### What call counts can tell us

![Hypothetical fixed and adaptive model calls over 900 seconds with a shared zero baseline.](assets/scheduling.svg)

At 10 calls per second for 900 seconds, the fixed schedule requests 9,000 calls. Assume 3 calls per second for 80% of the time and 10 for 20%. That averages 4.4 per second, or 3,960 calls, a 56% arithmetic reduction. The workload mix is hypothetical.

### Compare like with like

Log preview and inference rates separately. Track memory, available thermal status [10], battery change and interruptions. Match brightness, starting charge and temperature, camera settings, connectivity and scenes. Record missing signals. Check when the phone actually displays the prompt with a synchronised recording. A slower schedule could miss short appearances.

## Who would adopt it?

> The first decision for a campus team is whether a better handover is worth the extra capture and review time.

### Proposed trial with facilities staff

Invite a facilities coordinator and accessibility volunteers to choose recurring checkpoints. Agree on a review rubric and an escalation owner before collection. After a short trial, compare requests for additional photographs, time to a decision and rejected records. Ask which prompts helped and which interrupted the round.

A possible buyer is a campus facilities office that already coordinates recurring inspections. Test willingness to fund shared review, onboarding and support. Compare staff time saved against training, retakes, device support, storage and oversight. No users, interviews, price acceptance or revenue are assumed.

### Deployment and privacy

- **On the handset** Obtain site permission, avoid people and identifying details, lock the device and agree on a deletion date. Use staged scenes for public demos.
- **On the web** Publish the proposal and synthetic walkthrough with Next.js on Vercel. Keep field images outside the repository and public pages.
- **If the team opts in** Bind queued uploads to the user and workspace. Require database policies and private storage [11, 12]. Check both images before marking a record complete. Test isolation and retries before field use.

*The app cannot certify compliance, measure physical clearance, determine a person’s ability to use a route, navigate autonomously or replace a professional assessment.*

## From proposal to phone demo

![December 2026 schedule, including the conditional prototype round and final.](assets/roadmap.svg)

### Competition milestones

The idea deadline is 15 December 2026 at 23:59 IST. The shortlist follows on 16 December. Shortlisted teams can prototype on any Android phone during 16–20 December. The organisers announce the top 15 on 22 December [1, 2].

For finalists, the Bengaluru build lasts 30 hours on 26–27 December 2026. The competition provides the iQOO 16. Demonstrate the app on that phone and preserve the build history. Use original Cup work and attribute third-party tools and models. Keep personal accounts and data off the competition device [2].

### A demonstration that can fail honestly

Start offline. Register the entrance, introduce a chair in a controlled scene, then show a poor view. Retake, correct one finding and reopen the saved pair after a restart. If the model misses the chair, keep the miss visible and enter the observation manually.

*The pilot depends on permission and suitable sites. Staged demonstration data stays separate from pilot evaluation.*

## How the proposal fits the Cup

![The published idea, prototype and final scoring allocations sum to 100 in each round.](assets/scoring.svg)

*Published rubric [1]. Bars share a scale of points per criterion. The chart shows possible points only.*

### Open Innovation

The idea combines repeat capture with an explicit reason to retake. The phone supplies the viewpoint, motion signals, inference and offline history. A narrow class list makes the first trial feasible. The impact test asks whether another person can use the record.

### What to show the judges

Pair a live inspection with a failure case, a resource trace and a timed review. Explain what a campus team would pay to maintain. During the final, respect HackTracker and the announced build freeze. Local measurements cannot substitute for the organiser’s device record [2].

## Sources and further reading

*Sources accessed 15 December 2026. Select a title to open the source. The repository research ledger records scope and limitations.*

### Programme and rules

[1 · Reskilll — iQOO Builders Cup, India Edition. Programme, FAQ and scoring](https://iqoobuilderscup.reskilll.com/)

[2 · Reskilll — Terms and Conditions for participants. Updated 10 December 2026](https://iqoobuilderscup.reskilll.com/terms/)

### Related work

[3 · D. Morra et al. — Mapping sidewalk accessibility with smartphone imagery and Visual AI. Philosophical Transactions A, 2024. DOI 10.1098/rsta.2024.0106](https://pubmed.ncbi.nlm.nih.gov/39533904/)

[4 · MIT Senseable City Lab — Open Walks. Project description](https://senseable.mit.edu/wip/open-walks/)

[5 · IQGeo — NetLux AI. Field photo analysis and feedback](https://www.iqgeo.com/products/netlux-ai)

[6 · RoadBounce — Road condition monitoring and PotholeGuard](https://roadbounce.com/)

### Implementation guides

[7 · Android Developers — CameraX image analysis](https://developer.android.com/media/camera/camerax/analyze)

[8 · Google AI Edge — Object Detector. EfficientDet-Lite0 model options](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector)

[9 · Google AI Edge — LiteRT for Android. Interpreter API](https://developers.google.com/edge/litert/android)

[10 · Android Developers — Thermal API](https://developer.android.com/games/optimize/adpf/thermal)

[11 · Supabase — Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security)

[12 · Supabase — Control access to Storage files](https://supabase.com/docs/guides/storage/security/access-control)

### Project materials

[AccessProof repository · Proposal, research ledger, source and verification notes](https://github.com/GauravSRC/accessproof)
