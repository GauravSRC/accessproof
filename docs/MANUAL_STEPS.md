# Remaining actions · 15 December 2026

The public idea link and both proposal files have already been checked anonymously. **Only step 1 is needed for Round 1.** Do not wait for a cloud deployment or the phone trial. Steps 2–4 verify the physical prototype. Steps 5–9 are optional. Run PowerShell commands from `C:\Users\HP\Desktop\accessproof` unless noted. Keep credentials local and private.

## 1 · Submit the idea personally

Open [the competition portal](https://iqoobuilderscup.reskilll.com/) and sign in. Confirm eligibility, team **outlier** and **Open Innovation**. Copy the title and idea from [ROUND1_SUBMISSION.md](ROUND1_SUBMISSION.md) into their respective fields. Paste **https://github.com/GauravSRC/accessproof** as the public idea link. Leave the optional live/video field empty. Review the submission, submit by **15 December 2026, 23:59 IST**, and verify the portal acknowledgement. No build or secret is needed for the public link. The form has not been submitted by this project.

## 2 · Connect a test handset

Use a dedicated Android 8.0+ phone with a rear camera. In Settings → About phone, enable Developer options by tapping Build number seven times if needed. Enable USB debugging and authorise this computer on the handset. Use a data cable and run the following.

```powershell
Set-Location C:\Users\HP\Desktop\accessproof
$env:ANDROID_HOME = "$env:TEMP\accessproofAndroid\sdk"
$adb = "$env:ANDROID_HOME\platform-tools\adb.exe"
& $adb devices -l
```

Expect one authorised row marked **device**. If the temporary SDK has been removed, use Android Studio → SDK Manager to install API 35, Android SDK Build-Tools 35.0.0 and Android SDK Platform-Tools. Substitute the displayed SDK Location for ANDROID_HOME and set $adb again. Update only the `sdk.dir` line in apps/android/local.properties to that path using forward slashes before rebuilding. No account key belongs in the SDK settings.

## 3 · Test a fresh offline install

Use a test handset or clean profile where AccessProof has never run. Avoid overwriting field records. Turn on airplane mode, turn Wi-Fi off and keep USB connected. The default debug APK needs no cloud settings.

```powershell
& $adb install .\apps\android\app\build\outputs\apk\debug\app-debug.apk
& $adb shell am start -n org.accessproof.mobile/.MainActivity
```

Expect **Success** and the Checkpoints screen. Verify camera denial and recovery through system Settings, then grant access. In an authorised empty test area, register a checkpoint, capture a lit reference, tap 3–10 ordered corners of a convex area and save. Inspect again. Move the camera, darken the scene and briefly lose focus. Confirm specific guidance, then realign and confirm the region. Rotate and background the phone during a scan. Returning must not apply stale boxes or automatically save.

Run visits with a staged chair, bicycle, empty observable area and unsupported item. Check that any boxes align with the saved photograph. Log misses honestly. Review each result, correct or add a note, discard one scan and save two others. Force-stop only after saving, relaunch and compare timestamps, photos, polygon, machine state and operator decision in history. The discarded scan should be absent. Do not obstruct an active route.

```powershell
& $adb shell am force-stop org.accessproof.mobile
& $adb shell am start -n org.accessproof.mobile/.MainActivity
```

## 4 · Measure sustained use

Use a debug build. Start the following capture before opening a camera session. Run repeated inspections for 15 minutes under controlled settings. Finish the last session, press Ctrl+C in PowerShell, then run the Python command. Keep these logs outside Git. USB charging invalidates a battery comparison. For battery trials repeat untethered under matched conditions and note starting/ending levels separately.

```powershell
New-Item -ItemType Directory -Force field-data | Out-Null
& $adb logcat -T 1 -v raw 'AccessProof:I' '*:S' | Out-File -Encoding utf8 field-data\trace.jsonl
python tools\evaluate.py trace field-data\trace.jsonl
```

Review trace coverage, unpaired frames, clock support, memory and thermal samples. Independently time first defective frame to first correct prompt and actual rendered feedback. Use [the protocol](EVALUATION_PLAN.md) for denominators, target comparisons and the later 80-clip study. Disable USB debugging after testing.

## 5 · Optional private review service

Skip to step 6 for a public-only website. In Supabase Dashboard create a dedicated empty project within an approved free plan. Keep the generated database password in a password manager. Never put it in the app. In SQL Editor run [the initial migration](../supabase/migrations/202612150001_accessproof.sql) **once**. Do not also run a CLI migration on the same database. Run the [read-only checks](../supabase/README.md) and confirm seven RLS-enabled tables and the private JPEG-only bucket. In Authentication → Providers enable email/password. In Authentication → Users create confirmed pilot users with private passwords. Use separate owner and outsider accounts. The clients only sign in existing accounts. No email callback, OAuth redirect or deep link is implemented.

In Project Settings → API Keys obtain the **publishable** key starting with `sb_publishable_`. Obtain the HTTPS project URL from Connect. Both are public client settings. Keep elevated keys out of both client configurations.

## 6 · Optional Vercel site

In Vercel → New Project import **GauravSRC/accessproof**, branch **main**, Root Directory **apps/web**, Framework **Next.js**, Node **22.x**. Enable **Include source files outside of the Root Directory in the Build Step**. Install command **npm ci**, Build command **npm run build**, output default. Deploy with no variables for public-only use. Stay within an approved free plan. Copy the real production HTTPS origin from the successful deployment. Test it without an authenticated session, including both downloads and all three illustration states.

```powershell
$origin = Read-Host 'Paste the actual production HTTPS origin'
python tools\check_public.py --site $origin
```

Expect two matching published downloads on each host. Only use a live link if anonymous access succeeds. No Vercel deployment is needed for the GitHub idea link.

## 7 · Optional web configuration

For hosted review, set Vercel → Settings → Environment Variables → Production. Set **NEXT_PUBLIC_SITE_URL** to the production origin, **NEXT_PUBLIC_SUPABASE_URL** to the project URL and **NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY** to the publishable key. Redeploy. In Supabase Authentication → URL Configuration use the actual site origin as Site URL. No extra redirect URLs are used. For local-only review, copy apps/web/.env.example to **apps/web/.env.local** if absent, retain http://localhost:3000 as site origin, add the same two Supabase values and restart or rebuild per [deployment guide](DEPLOYMENT_GUIDE.md). Never overwrite unrelated local settings.

Open **/review**, sign in as the owner, create a workspace and copy its UUID for the phone. Only add authorised members by their Supabase user UUID. Keep the outsider uninvited.

## 8 · Optional Android upload

In **apps/android/local.properties** preserve existing lines. Set `ACCESSPROOF_SUPABASE_URL` to the same HTTPS project origin and `ACCESSPROOF_SUPABASE_PUBLISHABLE_KEY` to the same publishable key, one key=value per line. Reconnect debugging, use the PowerShell variables from step 2, then rebuild and update the test installation.

```powershell
Push-Location apps\android
.\gradlew.bat assembleDebug
Pop-Location
& $adb install -r .\apps\android\app\build\outputs\apk\debug\app-debug.apk
```

Restore connectivity. On a staged reviewed visit choose **Team review · optional**, enter the workspace UUID and sign in with the owner account. Authorise both photos and the record. Verify **Synchronised** and the reference, visit, operator notes and machine state at /review.

## 9 · Verify hosted isolation before using real records

Use only staged images. Interrupt a second transfer after reservation. The incomplete record must stay out of the completed review list. Retry from the same phone under a different identity and verify refusal. Retry with the original identity and verify one inspection with two images. Confirm the uninvited account cannot see the workspace or retrieve a private object. From Supabase Storage copy an object **path**, never a signed URL. Open the project origin plus `/storage/v1/object/public/inspection-evidence/` and that path in a private window. No image should be served. Confirm member access only after an owner grant, then sign out and check that records disappear. Review storage retention, deletion, offboarding, consent and access logs before any field trial.
