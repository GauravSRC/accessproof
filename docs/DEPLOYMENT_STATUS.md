# Verification and publication · 15 December 2026

## Available now

- [Public repository](https://github.com/GauravSRC/accessproof) on main. Anonymous requests to the README and [PDF](https://raw.githubusercontent.com/GauravSRC/accessproof/main/docs/AccessProof_Proposal.pdf) and [DOCX](https://raw.githubusercontent.com/GauravSRC/accessproof/main/docs/AccessProof_Proposal.docx) downloads succeeded. Both responses matched the local originals byte for byte. The [competition copy](ROUND1_SUBMISSION.md) is ready for the team.
- [Presentation](https://accessproof-dun.vercel.app) and [team review](https://accessproof-dun.vercel.app/review) are live on **Vercel Hobby**. Verified the owner team via the authenticated API, the GitHub connection to main, build settings, production alias and all three Production variables. Public access and downloads passed before and after enabling review.
- **Supabase Free** is confirmed by the organisation dashboard. The CLI matched the organisation and the healthy AccessProof project in London. The initial schema ran once. The site URL matches the production homepage. Public signup is off and email confirmation is on. See [free limits](FREE_TIER.md), [deployment guide](DEPLOYMENT_GUIDE.md) and [handset validation](MANUAL_STEPS.md).
- The Windows debug APK at `apps/android/app/build/outputs/apk/debug/app-debug.apk` includes the public project settings and the offline model. It is intentionally untracked. The application ID is `org.accessproof.mobile`. No physical handset was available.

## Hosted review test

The [supervised smoke test](../apps/web/README.md#supervised-hosted-check) ran once through the production console and real Supabase HTTP services with two confirmed, ordinary email/password accounts. The administrative API was used separately to provision the pilot users. No personal photos or credentials were published.

1. Both users signed in. PostgREST rejected the private helper schema. The owner created a new workspace in the browser through `create_workspace`.
2. The test called `reserve_inspection` and uploaded a synthetic reference JPEG. With the second JPEG missing, `finish_inspection` refused completion. The pending row stayed out of the completed query.
3. The uninvited account could not list the workspace, read the inspection or evidence, upload into the owner's slots, resume, change authorship or finish the visit. Anonymous and public object requests failed.
4. The owner retried the same identity and payload. The existing upload resisted overwrite. The second JPEG uploaded and both downloads matched their expected MIME type, byte length and SHA-256. Repeating reservation and finalisation preserved one completed inspection, two evidence rows and the original completion time.
5. The owner viewed the comparison and explicitly granted membership through `add_member`. The new member could read both images and the completed visit. Neither authorship nor finalisation could be taken over. Both browser comparisons decoded both JPEGs and displayed the polygons. Sign-out cleared private UI state. Fresh unauthenticated requests for the record and image failed.

The [read-only audit](../supabase/tests/hosted-audit.sql) verified seven RLS-enabled tables, four authenticated RPCs, object RLS, two scoped Storage policies and no extra object policies. The private `inspection-evidence` bucket accepts JPEGs up to 6 MiB each. Two objects totalled **5,399 bytes**. Each real `metadata.mimetype` was the string `image/jpeg` and each `metadata.size` was a JSON number matching the reservation. One complete synthetic inspection remained, with zero pending or mismatched fixtures.

The interruption was staged between HTTP uploads. Only the browser and HTTP clients were exercised against the live service. Android transfer, radio interruptions and performance still need a handset.

## Checks and their scope

| Area | Observed result | Limit |
|---|---|---|
| Documents | Word PDF export and DOCX archive verified. All 14 rendered pages inspected. Both formats share 13 distinct links. Nine embedded diagrams and 12 SVG/PNG pairs including individual views | Concept illustrations only |
| Web | Node 22.14.0, npm lockfile, typecheck and production build. Chromium exercised the walkthrough by keyboard at 320, 390, 768, 868, 1024 and 1440 px. Two axe scans, no horizontal overflow or reported browser errors, both downloads matched, /review showed sign-in when configured | Automated checks do not establish conformance |
| Review and database | [GitHub CI](https://github.com/GauravSRC/accessproof/actions/runs/49493699438) exercised the review UI with intercepted Auth, API and Storage responses, including corrupt-image rejection. PGlite ran the migration as PostgreSQL with synthetic Auth and Storage catalogs. Tests covered tenant isolation, self-promotion, forged identity, cross-workspace references, retries, conflicts, incomplete uploads and anonymous denial | These are local regression tests. See the separate hosted results above |
| Model on Windows | LiteRT 2.4.1 CPU ran neutral and public Darknet bicycle example inputs. No supported score reached 0.35 on the neutral input. The bicycle example's maximum raw bicycle score was 0.5234375. Checked 19,206 anchor definitions against the metadata | One positive example is a smoke test. The score is neither accuracy nor a phone result |
| Android package | JDK 21, Gradle 8.11.1, AGP 8.9.2. Debug APK assembled, v2 signature, ZIP alignment, model hash and uncompressed asset verified. ARM and x86, both 32 and 64 bit. Local APK 28,456,177 bytes, SHA-256 `e665fa5d5cbd4866f5d3affc7df8a53f68be6e5548baa1c8c44a335699604e95` | A rebuilt debug APK may differ with signing key or environment |
| Android JVM | Nine tests passed locally on Windows with the pilot configuration, no skips or failures. Geometry, polygon overlap, decoder, grouping, evidence transitions, quality and queue recovery including identity changes. Debug and instrumentation APK tasks completed | Robolectric exercises the outbox without a live account |
| Android 15 emulator | [Seven instrumented tests passed](https://github.com/GauravSRC/accessproof/actions/runs/49511198869), none skipped. Launch, CameraX frame delivery across close/rebind, rotation, LiteRT neutral and positive bicycle inputs, durable Room history, missing and interrupted files, and offline UI journey | Virtual camera and one pinned example cannot establish field accuracy, responsiveness or thermal performance |
| Evaluation | Four Python tests cover split leakage, unobservable labels, incompatible clocks, incomplete sessions, separate window timing and logcat handling | Synthetic input only |

## Verification history

- **Initial build** · The proposal, web presentation and local policy tests passed the [Linux verification run](https://github.com/GauravSRC/accessproof/actions/runs/49493699438). The [initial Android run](https://github.com/GauravSRC/accessproof/actions/runs/49494405301) covered six emulator tests.
- **Offline journey** · The [fixed-camera run](https://github.com/GauravSRC/accessproof/actions/runs/49496659105) added the seventh passing test after the alignment timeout described below. The quality thresholds stayed unchanged.
- **Public deployment** · The [Hobby site checks](https://github.com/GauravSRC/accessproof/actions/runs/49507936013) were followed by the hosted review test, the configured Android build and [web and database regression checks](https://github.com/GauravSRC/accessproof/actions/runs/49515696520).
- **Presentation package** · The [technical report](AccessProof_Technical_Report.pdf) and [two presentations](presentation) are separate from the original proposal. The [walkthrough storyboard](../deliverables/AccessProof_Storyboard.md) identifies public web footage and illustrations. No native screen recording or field footage is included.

## What the emulator demonstrated

The [first full journey](https://github.com/GauravSRC/accessproof/actions/runs/49495487337) saved the checkpoint but timed out back at alignment on the default virtual camera. The precise interruption was not captured. The rerun used Android Emulator's fixed-image back camera with the public example and the same app thresholds. The emulator enabled airplane mode and disabled Wi-Fi and mobile data before installing the test build. The UI test confirmed airplane mode, entered a checkpoint name, registered four corners by touch, completed a five-frame scan, saved a manual note and reopened the visit after activity recreation. Both photos and their four-point areas were present. This does not resolve how often real scenes will require retakes.

## Unmeasured

No physical-phone, iQOO 16, campus, battery, thermal endurance, field pilot, customer or revenue results. A fresh offline handset trial, sustained camera use, interrupted field transfers and real retake timing remain to be tested. The p95 ≤1,000 ms frame-to-feedback target, ≤500 ms retake prompt, 15-minute trial and 80 clips at eight checkpoints are planned. The 56% call-count example is hypothetical. See [definitions and controls](EVALUATION_PLAN.md).

## Operational limits

The pilot uses provisional brightness, blur and motion thresholds and an operator-confirmed polygon. Visually similar backgrounds and partial views can mislead it. A finding present only outside the retained frame may be lost. The camera uses the analysis buffer for preview and the app logs frame commits as a display proxy. Retrying a queued upload requires selecting the visit and signing in again. Uninstalling can destroy local history. No cloud retention or deletion service, production signing or professional accessibility assessment is provided.
