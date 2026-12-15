# Android handset validation

Use a permitted, staged scene with no people, private information or obstruction of a working route. These are validation steps. The current [verification record](DEPLOYMENT_STATUS.md) distinguishes emulator and hosted checks from handset evidence.

## 1 · Connect a test handset

Use Android 8.0 or later with a rear camera. Install Android SDK platform 35, Build Tools 35.0.0 and platform-tools in Android Studio. Set `ANDROID_HOME` to the SDK Location shown there. From the repository root, build the [debug APK](../apps/android/README.md#build-and-test). Preserve any existing `sdk.dir` and unrelated local settings.

Enable developer options and USB debugging, connect a data cable and authorise this computer on the handset. In PowerShell run the following.

```powershell
$adb = Join-Path $env:ANDROID_HOME 'platform-tools/adb.exe'
& $adb devices -l
```

Check that only the intended handset is connected and its status is **device**. Stop if authorisation is missing. Keep device IDs and logs private.

## 2 · Install safely and test offline

For a first-install test, use a test handset or profile where AccessProof has never run. For an existing installation, record the number of saved visits and use the update command below. Stop on a signature conflict or downgrade error. Never uninstall, clear app data or delete history to make installation succeed. Turn on airplane mode, turn Wi-Fi off and keep USB connected. The offline inspection workflow needs no sign-in.

```powershell
& $adb install -r .\apps\android\app\build\outputs\apk\debug\app-debug.apk
if ($LASTEXITCODE) { throw 'Installation failed. Preserve the existing app and its data.' }
& $adb shell am start -n org.accessproof.mobile/.MainActivity
```

Expect **Success** and the Checkpoints screen. After an update, verify existing visits and images first. Verify camera denial and recovery through system Settings, then grant access. In an authorised empty test area, register a checkpoint, capture a lit reference, tap 3–10 ordered corners of a convex area and save. Inspect again. Move the camera, darken the scene and briefly lose focus. Confirm specific guidance, then realign and confirm the region. Rotate and background the phone during a scan. Returning must not apply stale boxes or automatically save.

Run visits with a staged chair, bicycle, empty observable area and unsupported item. Check that any boxes align with the saved photograph. Log misses honestly. Review each result, correct or add a note, discard one scan and save two others. Force-stop only after saving, relaunch and compare timestamps, photos, polygon, machine state and operator decision in history. The discarded scan should be absent. Do not obstruct an active route.

```powershell
& $adb shell am force-stop org.accessproof.mobile
& $adb shell am start -n org.accessproof.mobile/.MainActivity
```

## 3 · Measure sustained use

Use a debug build. Start the following capture before opening a camera session. Run repeated inspections for 15 minutes under controlled settings. Finish the last session, press Ctrl+C in PowerShell, then run the Python command. Keep these logs outside Git. USB charging invalidates a battery comparison. For battery trials repeat untethered under matched conditions and note starting/ending levels separately.

```powershell
New-Item -ItemType Directory -Force field-data | Out-Null
& $adb logcat -T 1 -v raw 'AccessProof:I' '*:S' | Out-File -Encoding utf8 field-data\trace.jsonl
python tools\evaluate.py trace field-data\trace.jsonl
```

Review trace coverage, unpaired frames, clock support, memory and thermal samples. Independently time first defective frame to first correct prompt and actual rendered feedback. Use [the protocol](EVALUATION_PLAN.md) for denominators, target comparisons and the later 80-clip study. Keep USB debugging enabled only during device testing.

## 4 · Verify phone upload and recovery

Use the [pilot build settings](DEPLOYMENT_GUIDE.md#native-builds) for this test. If the build from step 2 lacks those settings, rebuild and update it using the same signing key and the installation command in step 2. [Team review](https://accessproof-dun.vercel.app/review) requires an authorised pilot login. Use synthetic evidence only. The existing automated test workspace already includes both accounts, so use a **new workspace** for this trial.

1. Restore connectivity and sign in to the live console as the owner. Create a workspace, copy its UUID and keep the second account uninvited.
2. On the phone, open a staged, reviewed visit. Choose **Team review · optional**, enter that workspace UUID and sign in as the owner.
3. Check the destination. Explicitly authorise both photos and the record. Wait for **Synchronised**.
4. On the web, choose **Refresh**. Select the same checkpoint and capture time. Compare both images, area, operator notes and machine state with the phone. Verify that the visit is still available offline.
5. With a second staged visit, interrupt connectivity after reservation if practical. Check that the unfinished visit stays out of the completed list. Restore connectivity and verify that a different account cannot resume the transfer.
6. Retry the original visit with the original account and workspace. Verify one completed visit with two images. Sign out on the web and check that the comparison disappears. Disable USB debugging.

If the Free project pauses, follow the [restore steps](FREE_TIER.md). Before any field use, review consent, retention, deletion, offboarding and access logs.
