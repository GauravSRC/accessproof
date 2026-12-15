# AccessProof for Android

An account is optional. Evidence stays in the app's internal directory until a reviewer chooses to associate a reviewed visit with a team workspace and requests upload. Device removal or uninstall can destroy unsynchronised records. Phone owners should use a screen lock and protect the debugging connection. The debug APK is for evaluation.

## Build and test

Use JDK 17 or 21, Android SDK platform 35, Build Tools 35.0.0 and platform-tools. Set `ANDROID_HOME` or `sdk.dir` in untracked `apps/android/local.properties`. The Gradle 8.11.1 wrapper checks its distribution SHA-256. The Android plugin is pinned at 8.9.2. Android 8.0 (API 26) or later is required. Build from this folder.

```powershell
.\gradlew.bat :app:assembleDebug :app:testDebugUnitTest :app:assembleDebugAndroidTest
.\gradlew.bat :app:connectedDebugAndroidTest
```

The second command requires an authorised device or emulator. Linux CI uses `./gradlew`. The debug APK lands in `app/build/outputs/apk/debug/app-debug.apk`. The first build needs network access to the dependency repositories. The installed inspection app includes the model and CPU runtime.

### Optional hosted review

For an upload-enabled build, preserve `sdk.dir` and all other settings in `apps/android/local.properties`. Add only `ACCESSPROOF_SUPABASE_URL` and `ACCESSPROOF_SUPABASE_PUBLISHABLE_KEY` for the dedicated project as described in the [deployment guide](../../docs/DEPLOYMENT_GUIDE.md#native-builds). Rebuild and use `adb install -r` with the same signing key. If the installation fails, preserve the existing app and its data.

The workspace UUID comes from [team review](https://accessproof-dun.vercel.app/review) after sign-in. An operator must choose a reviewed visit and explicitly authorise upload. Use the original account, workspace and visit to retry. A successful HTTP smoke test cannot verify phone camera, local persistence or network transitions. See the [handset checklist](../../docs/MANUAL_STEPS.md) and [observed results](../../docs/DEPLOYMENT_STATUS.md).

The [CI workflow](../../.github/workflows/android.yml) downloads the same checksum-pinned example used in the desktop test into the disposable runner's **instrumentation** assets. It exercises the detector on a positive input and checks overlap with a coarse reference box. The camera rebind and full offline journey checks require that fixture and an emulator fingerprint. CI enables airplane mode and disables Wi-Fi and mobile data before running the tests. These three checks are skipped on an ordinary local test run without the fixture. The application APK does not contain this photograph. A virtual camera cannot establish focus, blur or motion thresholds on a phone.

## Local workflow

The CI journey uses Android Emulator's [imagefile camera source](https://developer.android.com/studio/run/emulator-commandline) to keep the test scene stationary across the five-frame scan. The emulator still delivers frames through CameraX. Quality thresholds, gestures for the inspection area and detector processing are unchanged. The moving default emulator scene is a separate challenge for motion rejection.

1. Register a named checkpoint and photograph a repeatable approach without bystanders. Tap 3–10 corners in order around a convex area occupying at least 2% of the image. Save it.
2. Return to **Inspect again**. Reproduce the camera position, orientation and framing using the translucent reference. Confirm that the same ground region is outlined. Register a new reference if this cannot be done reliably.
3. Select **View and region match · scan**. Keep the phone steady through five suitable inferences. Movement, blur or exposure problems cancel the window. Realign and restart when prompted.
4. Review the selected photograph. A manual note can record an unsupported object or a model failure. It does not turn inadequate automated evidence into a negative detection. Confirm, correct or reject suggested findings. The operator decision applies to the whole visit and corrections are text notes.
5. Reopen the checkpoint and choose a timestamp to compare the saved image with its reference. A missing image is flagged. The history record remains available.

Neither an empty detection list nor a stable frame establishes access, coverage or physical clearance. This tool cannot certify compliance or navigate for the user.

## Coordinate contract

CameraX 1.4.2 sends the latest back-camera analysis frame in RGBA. Each proxy is closed in a `finally` block. A separate executor rotates its full bitmap clockwise by `imageInfo.rotationDegrees`. The same upright bitmap drives the live view and evidence JPEG. The app renders its preview from the analysis stream to eliminate crop discrepancies between separate surfaces. There is no selfie mirroring or digital alignment.

All points are stored as fractions of the upright width and height. For a view of size W × H and image w × h the scale is min(W/w, H/h), with equal padding on opposing edges. Taps remove padding, divide by scaled dimensions and reject letterbox hits. Preview and history apply the inverse mapping. A mismatched reference aspect ratio blocks automatic capture. Confirming the overlay remains essential even when dimensions match.

LiteRT receives a bilinear resize of the entire bitmap to 320 × 320 RGB uint8. The image can stretch. Relative x and y survive this transform independently. The raw heads contain probabilities and offsets for 19,206 anchors. The fixed model uses YXHW order, unit scales and exponential dimensions. For each dimension the centre equals anchor centre plus offset times anchor size, and the size equals anchor size times exp(predicted log size). Corners are clipped to the unit square. Class-specific nonmaximum suppression uses IoU above 0.45. The top 20 proposals at or above score 0.35 enter the region test. Convex polygon overlap is a two-dimensional review heuristic.

## Evidence and resource limits

* Full-frame 128 × 128 luma mean outside 42–218, Laplacian variance below 54, mean absolute change above 17 against the previous or scan anchor frame, or available gyroscope magnitude above 0.32 rad/s prompt retake. These provisional thresholds may reject low-texture scenes or miss movement. No homography or automatic registration is assumed.
* Capture starts with two successive acceptable frames and explicit operator confirmation. One CPU interpreter uses two threads with at most one inference in flight. The minimum interval between analysed detector timestamps is 180 ms. The displayed preview is independent of this cadence. The detector does not implement the proposal's hypothetical scheduling arithmetic.
* Tracks match by label and maximum IoU of at least 0.35, one assignment per track per frame. Exiting, rotating, restarting or failing quality invalidates pending callbacks. The image with most in-region candidates wins, with recency breaking ties. Only boxes visible in that image become review prompts. Counts and first/last monotonic timestamps refer to the window. Transient candidates in other frames can be lost. Single-frame candidates remain reviewable.
* Debug logcat under the `AccessProof` tag records no images, names or notes. The camera session UUID is random. Use `frameNs` for camera time and `tNs` for elapsed real time only when `start.realtime` is true. Preview events count distinct rendered bitmaps at onDraw. They are not a sensor or panel frame rate. Feedback with `submitted=true` is timed at the hardware frame commit callback on API 29+, a surface submission proxy for display. Older/software rendering records draw only. Neither times physical scanout. Keep the deliberate `window.spanNs` separate from inference feedback. Resource samples report app PSS, OS thermal status and coarse battery level every five seconds where available. Debug instrumentation contributes overhead.
* Room records use UUIDs, epoch milliseconds, private JPEG paths, normalised polygons, track JSON, evidence state, quality readings, model/configuration IDs and human decisions. The image is encoded to a temporary file, synced, renamed and directory-synced before insertion. Recovery reconciles orphan files and flags missing paths without removing history. Active camera and review drafts are discarded on process death. Reopen history to check for a completed save. Storage errors leave the operator at review for retry. No account or external storage permission is required.

## Detector provenance

The unmodified [Google MediaPipe EfficientDet-Lite0 INT8 v1 model](https://storage.googleapis.com/mediapipe-models/object_detector/efficientdet_lite0/int8/1/efficientdet_lite0.tflite) is bundled at `app/src/main/assets/efficientdet.tflite`. Its SHA-256 is `0720bf247bd76e6594ea28fa9c6f7c5242be774818997dbbeffc4da460c723bb`. Gradle verifies these bytes and the embedded COCO label slots **1 bicycle** and **61 chair**, zero-based. No other categories are presented. The model is trained on general objects, with no claimed campus performance or hazard-specific training.

The [LiteRT community model card](https://huggingface.co/litert-community/MediaPipe-ObjectDetector-EfficientDet-Lite0) identifies these mirrored weights as Apache-2.0. See the [upstream MediaPipe licence](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) and [included licence text](app/src/main/assets/MEDIAPIPE-LICENSE.txt). The upstream task guide describes [EfficientDet-Lite0](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector). The mirror is secondary licence evidence. Reconfirm redistribution terms before commercial release.

AccessProof uses the [LiteRT Android Interpreter](https://developers.google.com/edge/litert/android) 1.4.2 CPU baseline directly for explicit input geometry, raw-head access and controlled scheduling. Decoding follows the [V001 schema](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/metadata/object_detector_metadata_schema.fbs) and [detector conventions](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/calculators/tensor/tensors_to_detections_calculator.cc). Kotlin code is original. No sample application was copied.

## Desktop smoke test

Optional separate Windows Python 3.11 virtual environment. The public example switch fetches the pinned [Darknet example](https://github.com/pjreddie/darknet/blob/master/data/dog.jpg) into memory, checks its SHA-256 and inspects the bicycle score. The image is not redistributed. Without the switch the check uses only a synthetic neutral input. A desktop CPU smoke test cannot establish native runtime performance or detector accuracy.

```powershell
python -m venv "$env:TEMP\accessproof-model-check"
& "$env:TEMP\accessproof-model-check\Scripts\python.exe" -m pip install ai-edge-litert==2.4.1 numpy==2.4.6 Pillow==13.0.0
& "$env:TEMP\accessproof-model-check\Scripts\python.exe" model_smoke.py --public-example
```
