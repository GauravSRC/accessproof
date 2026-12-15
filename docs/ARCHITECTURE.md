# From a checkpoint to a reviewed record

## Decisions

- The phone owns the workflow. Kotlin and CameraX handle the camera lifecycle. Run bounded analysis work off the main thread and discard superseded frames. A bundled CPU detector avoids a first-run download and external inference service. Keep the supported label set narrow and record model and threshold versions.
- Use a human-aligned reference overlay. A two-dimensional polygon indicates where to look. Alignment, focus and motion checks cannot establish coverage or physical clearance. Reject uncertain observations and require operator confirmation. Automatic homography is out of scope until it beats a manual baseline.
- Preserve the machine observation independently of the operator decision. Poor evidence prompts retake. A candidate or absence of a supported detection prompts review. Manual findings remain possible. Do not infer route usability from any state.
- Store immutable evidence in private application files and index it with Room. Require durable file writes before committing their references. Treat missing files as incomplete records. A cancelled or interrupted scan must never appear reviewed.
- The public Next.js site serves a synthetic walkthrough, the proposal and research without credentials. Optional team review uses a signed-in user, Postgres row security and a private bucket. Never include field data in a public build.
- Sync is explicit. Bind a record to a workspace and identity, then reserve immutable identifiers. Publish only after both reference and visit uploads are available. Retry identical payloads and surface conflicts. The offline record remains authoritative for capture.

## Limits and data minimisation

Frame empty approaches with permission. Avoid faces, nameplates, screens and personal information. Use staged objects away from active routes. Keep the handset locked and avoid shared devices. Clear pilot data on the agreed retention schedule. A campus rollout requires consent, deletion, role offboarding and incident procedures. No navigation, compliance decision or automatic work order follows from a box.

## Implementation map

![Local capture and optional private review](assets/architecture.svg)

The [Android notes](../apps/android/README.md) describe the precise transforms and provisional thresholds. The back camera feeds a latest-frame RGBA analyser. The app draws that same upright buffer for preview so the detector and saved evidence share geometry. Preview updates continue while the detector worker is busy. This trades a full-resolution viewfinder for simpler geometry and makes preview throughput sensitive to bitmap conversion. A scan accepts five suitable observations. The retained frame maximises in-region candidate count, with ties resolved by recency. Detections visible only in other frames may be missed.

The detector uses LiteRT CPU directly so that the application controls the full-frame resize, metadata-based anchor decode and class-specific suppression. Its confidence, motion and sharpness thresholds require tuning. The scheduling chart in the proposal is hypothetical. The implemented scheduler uses a minimum inference interval, a single in-flight call and a quality gate.

Room owns immutable visits and references. A separate SQLite outbox persists the selected workspace and submitter across process death. The [database contract](../supabase/README.md) treats repeated reservations as the same operation only when the full payload agrees. Images are re-downloaded and checked before the phone finalises a record. The [review client](../apps/web/README.md) separately verifies the completed record's two images before displaying them. Authentication sessions are transient. Recovery requires explicit sign-in and retry.
