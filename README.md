# AccessProof

AccessProof helps campus facilities teams and accessibility volunteers inspect the same entrance, ramp or passage across shifts. The Android app guides the operator back to a saved view, suggests chairs and bicycles offline, and keeps the operator’s judgement alongside the original observation.

**Team outlier** · Gaurav Singh, lead · IIT (BHU) Varanasi · iQOO Builders Cup · Open Innovation

[Try the illustrated walkthrough](https://accessproof-dun.vercel.app) · [Private team review](https://accessproof-dun.vercel.app/review) · [Verification record](docs/DEPLOYMENT_STATUS.md)

| Read or present | Files |
|---|---|
| Two-minute pitch · 6 slides | [PDF](docs/presentation/AccessProof_Short_Deck.pdf) · [Editable slides with notes](docs/presentation/AccessProof_Short_Deck.pptx) |
| Full presentation · 14 slides | [PDF](docs/presentation/AccessProof_Final_Presentation.pdf) · [Editable slides with notes](docs/presentation/AccessProof_Final_Presentation.pptx) |
| Technical report · 16 pages | [PDF](docs/AccessProof_Technical_Report.pdf) · [Word](docs/AccessProof_Technical_Report.docx) · [Markdown](docs/AccessProof_Technical_Report.md) |
| Original proposal · 14 pages | [PDF](docs/AccessProof_Proposal.pdf) · [Word](docs/AccessProof_Proposal.docx) · [Markdown](docs/IDEA.md) |

## Did the chair move, or did the camera?

A photo taken halfway up the ramp can omit the very area the next shift needs to check. A repeatable view lets a reviewer see what changed and where evidence is missing.

1. **Register** a named checkpoint. Photograph the approach and mark the area to inspect.
2. **Revisit** with the reference overlay. Match the landmarks and confirm the area.
3. **Scan locally** after checks for lighting, sharpness and motion. Retake an inadequate view.
4. **Review** the selected picture. Confirm or correct suggestions and add unsupported observations manually.
5. **Save** the timestamped record and reopen both photos in local history.
6. **Share by choice** with a signed-in workspace. An approved upload includes both images and the record.

## Why the phone matters

The camera, motion signals, model and local history travel together. Android runs bundled EfficientDet-Lite0 INT8 through LiteRT 1.4.2 on two CPU threads. The app permits one model call at a time with at least 180 ms between selected frame timestamps. It groups repeated sightings over five suitable observations and keeps the image with the most in-area candidates. These are implementation settings. Device speed and battery use remain unmeasured.

![CameraX feeds local analysis, operator review and private Room history. Only an approved transfer goes through the upload queue to Supabase and the signed-in web console.](docs/presentation/media/architecture.png)

| Status | Scope |
|---|---|
| Implemented | Offline capture, retake guidance, human review, history and optional foreground sync. The public web demo uses synthetic scenes. |
| Verified | Nine local Android tests, seven emulator tests, public downloads and a two-account hosted review with synthetic JPEGs, access denials and an interrupted retry. |
| Pending | Physical-phone capture and upload, timing, battery, heat, field accuracy and the proposed 80-clip study across eight checkpoints. |

**A human must check every result.** Image overlap cannot establish physical blockage or measure clearance. A missing detection cannot establish accessibility. The app cannot certify compliance or provide autonomous navigation.

## Run locally

Use the repository root. The offline app and public walkthrough need no cloud credentials.

**Android** · Use JDK 21, Android SDK 35, Build Tools 35.0.0 and platform-tools. Configure `ANDROID_HOME` or the ignored `apps/android/local.properties` SDK path.

```powershell
Push-Location apps/android
.\gradlew.bat assembleDebug testDebugUnitTest
Pop-Location
```

The debug APK is under `apps/android/app/build/outputs/apk/debug/`. Use [Android setup](apps/android/README.md) and [device validation](docs/MANUAL_STEPS.md) for installation and testing.

**Website** · Use Node 22 and npm. Open [localhost](http://localhost:3000) after starting the app.

```sh
cd apps/web
npm ci
npm run dev
```

See [web checks](apps/web/README.md), [private review policies](supabase/README.md), [deployment](docs/DEPLOYMENT_GUIDE.md) and [free service limits](docs/FREE_TIER.md).

## Evidence and contributions

[Architecture](docs/ARCHITECTURE.md) · [Study design](docs/EVALUATION_PLAN.md) · [Research sources](docs/RESEARCH_LEDGER.md) · [Asset credits](docs/ASSET_PROVENANCE.md) · [Presentation and video sources](tools/submission/README.md)

For changes, run the relevant component tests and describe what you verified. Use synthetic fixtures. Keep personal photographs, credentials and device logs outside Git.
