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
