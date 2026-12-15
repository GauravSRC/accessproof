# Verification and publication · 15 December 2026

## Available now

- [Public repository](https://github.com/GauravSRC/accessproof) on main. Anonymous requests to the README and [PDF](https://raw.githubusercontent.com/GauravSRC/accessproof/main/docs/AccessProof_Proposal.pdf) and [DOCX](https://raw.githubusercontent.com/GauravSRC/accessproof/main/docs/AccessProof_Proposal.docx) downloads succeeded. Both responses matched the local originals byte for byte. The [competition copy](ROUND1_SUBMISSION.md) is ready for the team. No submission was made.
- The Windows debug APK is at `apps/android/app/build/outputs/apk/debug/app-debug.apk` on the build machine. It is intentionally untracked. The application ID is `org.accessproof.mobile`. The default build has no Supabase credentials. Android SDK 35 was prepared under `%TEMP%\accessproofAndroid\sdk` with an ignored local.properties. The device list was empty.
- [Live presentation](https://accessproof-dun.vercel.app) and [review route](https://accessproof-dun.vercel.app/review) on **Vercel Hobby**. Verified the owner team's plan via the authenticated API and the project's GitHub source, main branch, build settings and production alias. The initial deployment of 6bb2777 passed anonymous HTTPS and Chromium tests without cloud settings, including both byte-matching proposal downloads, all three walkthrough states, six viewport widths, keyboard navigation, axe scans and browser error checks.
- Supabase integration is pending separate hosted verification. No paid infrastructure was provisioned. See [free limits](FREE_TIER.md), [deployment guide](DEPLOYMENT_GUIDE.md) and [remaining actions](MANUAL_STEPS.md).

## Checks and their scope

| Area | Observed result | Limit |
|---|---|---|
| Documents | Word PDF export and DOCX archive verified. All 14 rendered pages inspected. Both formats share 13 distinct links. Nine embedded diagrams and 12 SVG/PNG pairs including individual views | Concept illustrations only |
| Web | Node 22.14.0, npm lockfile, typecheck and production build. Chromium exercised the walkthrough by keyboard at 320, 390, 768, 868, 1024 and 1440 px. Two axe scans, no horizontal overflow or reported browser errors, both downloads matched, /review handled missing configuration | Automated checks do not establish conformance or hosted access |
| Review and database | [GitHub CI](https://github.com/GauravSRC/accessproof/actions/runs/49493699438) exercised the review UI with intercepted Auth, API and Storage responses, including corrupt-image rejection. PGlite ran the migration as PostgreSQL with synthetic Auth and Storage catalogs. Tests covered tenant isolation, self-promotion, forged identity, cross-workspace references, retries, conflicts, incomplete uploads and anonymous denial | Hosted PostgREST relationships, actual JWT issuance, private object service, account changes and end-to-end uploads still require a test project |
| Model on Windows | LiteRT 2.4.1 CPU ran neutral and public Darknet bicycle example inputs. No supported score reached 0.35 on the neutral input. The bicycle example's maximum raw bicycle score was 0.5234375. Checked 19,206 anchor definitions against the metadata | One positive example is a smoke test. The score is neither accuracy nor a phone result |
| Android package | JDK 21, Gradle 8.11.1, AGP 8.9.2. Debug APK assembled, v2 signature, ZIP alignment, model hash and uncompressed asset verified. ARM and x86, both 32 and 64 bit. Local APK 28,363,569 bytes, SHA-256 `250a73aa2abe777d1526d9230ce162b9824ed4b27463fe388d86558010d4ddd7` | A rebuilt debug APK may differ with signing key or environment |
| Android JVM | Nine tests passed locally on Windows, no skips or failures. Geometry, polygon overlap, decoder, grouping, evidence transitions, quality and queue recovery including identity changes. Debug and instrumentation APK tasks completed | Robolectric exercises the outbox without a live account |
| Android 15 emulator | [Seven instrumented tests passed](https://github.com/GauravSRC/accessproof/actions/runs/49496659105), none skipped. Launch, CameraX frame delivery across close/rebind, rotation, LiteRT neutral and positive bicycle inputs, durable Room history, missing and interrupted files, and offline UI journey | Virtual camera and one pinned example cannot establish field accuracy, responsiveness or thermal performance |
| Evaluation | Four Python tests cover split leakage, unobservable labels, incompatible clocks, incomplete sessions, separate window timing and logcat handling | Synthetic input only |

## What the emulator demonstrated

The [first full journey](https://github.com/GauravSRC/accessproof/actions/runs/49495487337) saved the checkpoint but timed out back at alignment on the default virtual camera. The precise interruption was not captured. The rerun used Android Emulator's fixed-image back camera with the public example and the same app thresholds. The emulator enabled airplane mode and disabled Wi-Fi and mobile data before installing the test build. The UI test confirmed airplane mode, entered a checkpoint name, registered four corners by touch, completed a five-frame scan, saved a manual note and reopened the visit after activity recreation. Both photos and their four-point areas were present. This does not resolve how often real scenes will require retakes.

## Unmeasured

No physical-phone, iQOO 16, campus, battery, thermal endurance, pilot, customer or revenue results. A fresh offline handset trial, sustained camera use, interrupted field transfers and real retake timing remain to be tested. The p95 ≤1,000 ms frame-to-feedback target, ≤500 ms retake prompt, 15-minute trial and 80 clips at eight checkpoints are planned. The 56% call-count example is hypothetical. See [definitions and controls](EVALUATION_PLAN.md).

## Operational limits

The pilot uses provisional brightness, blur and motion thresholds and an operator-confirmed polygon. Visually similar backgrounds and partial views can mislead it. A finding present only outside the retained frame may be lost. The camera uses the analysis buffer for preview and the app logs frame commits as a display proxy. Retrying a queued upload requires selecting the visit and signing in again. Uninstalling can destroy local history. No cloud retention or deletion service, production signing or professional accessibility assessment is provided.
