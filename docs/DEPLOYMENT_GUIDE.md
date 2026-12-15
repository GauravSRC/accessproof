# Build and deployment reference

[Current status](DEPLOYMENT_STATUS.md) · [Remaining manual steps](MANUAL_STEPS.md)

## Source and prerequisites

The source is [GauravSRC/accessproof](https://github.com/GauravSRC/accessproof) on main. Keep the repository intact. Both downloads are copied from docs/ during the Next.js build. No Python service, paid AI API or backend is required for the public proposal or local inspection.

The PowerShell commands below assume `C:\Users\HP\Desktop\accessproof`. Use Node 22.x (local 22.14.0), npm with the committed lockfiles, Python 3.11 and JDK 21. Public variables are configuration visible in downloaded code. Never place database passwords, server secret keys, service-role keys, tokens or signing credentials in a client or commit.

## Public web app

The existing [Vercel Hobby site](https://accessproof-dun.vercel.app) is connected to main. Use that project for subsequent deployments. The public site and [review console](https://accessproof-dun.vercel.app/review) share the same origin. Do not create a second project. See [free service limits](FREE_TIER.md).

```powershell
Set-Location C:\Users\HP\Desktop\accessproof
Push-Location apps\web
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
npx.cmd playwright install chromium
npm.cmd run test:browser
npm.cmd run start
```

Open http://localhost:3000/ and /review. Stop the local server with Ctrl+C and use `Pop-Location` before running root commands. CI tests a fresh checkout with no local configuration. Keep the pilot machine's existing settings intact. The public presentation includes an interactive, synthetic three-state illustration. No browser camera or model runs there.

| Vercel project setting | Value |
|---|---|
| Repository / production branch | GauravSRC/accessproof / main |
| Root Directory / framework | apps/web / Next.js |
| Include source files outside of the Root Directory in the Build Step | Enabled, for the two proposal files |
| Node / install / build | 22.x / npm ci / npm run build |
| Output | Next.js default |
| Required variables for public proposal | None |

See [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build) and [monorepo settings](https://vercel.com/docs/monorepos/monorepo-faq). The public package needs no separate static deployment. After a deployment, from repository root use `python tools/check_public.py --site $origin` with the real HTTPS production origin copied into `$origin`. This compares both anonymous downloads byte for byte with the local exports. For full public browser checks run the production test in apps/web with `$env:TEST_BASE_URL = $origin`, then remove that temporary process variable. The test detects whether the public site links to a configured review console. Use synthetic interception only with the separate local test build in the [web notes](../apps/web/README.md).

## Optional team review

The current project is already configured. **Do not reapply migration 202612150001.** Its version is recorded in the hosted migration history. Use a new version for any schema change. [Verified results](DEPLOYMENT_STATUS.md#hosted-review-test) cover two ordinary accounts on the live site. Use the [restore procedure](FREE_TIER.md) if the Free project pauses.

| Configuration location | Current values |
|---|---|
| `apps/web/.env.local` and Vercel → accessproof → Settings → Environment Variables → Production | `NEXT_PUBLIC_SITE_URL` is https://accessproof-dun.vercel.app. `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` are the project origin and publishable key. |
| Supabase → Authentication | Site URL matches the production homepage. Password login is enabled for existing users. Signup is off and email confirmation is on. |
| `apps/android/local.properties` | `ACCESSPROOF_SUPABASE_URL` and `ACCESSPROOF_SUPABASE_PUBLISHABLE_KEY` match the web project. Keep `sdk.dir` and other local settings intact. |

The [migration and tests](../supabase/README.md) are designed for one fresh dedicated Supabase project. Use the single versioned SQL migration once. Its private helpers are outside the public API schema. Email/password login uses pre-created users and does not implement sign-up, OAuth, password recovery, magic links or redirects. The exact web route is `/review`. There is no callback path in either client.

Check the [organisation plan and limits](FREE_TIER.md) before provisioning. Inspect the project and its migration history before applying SQL. Keep public signup disabled and email confirmation enabled. Use https://accessproof-dun.vercel.app as the Supabase Auth Site URL and as `NEXT_PUBLIC_SITE_URL` in Vercel → accessproof → Settings → Environment Variables → Production. The localhost example below is for local development.

For local development, create **apps/web/.env.local** from [.env.example](../apps/web/.env.example) only if absent. Provide the public project URL and publishable key as a pair. Restart dev or rebuild production after changes. Use the same variables in the Vercel Production environment and redeploy to inline them. The site URL is the actual web origin.

```dotenv
NEXT_PUBLIC_SITE_URL=http://localhost:3000
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=
```

### Native builds

From repository root, point ANDROID_HOME to the SDK with platform 35, Build Tools 35.0.0 and platform-tools. This machine's local SDK was prepared in the following temporary directory. Keep an existing sdk.dir in local.properties if it points to an equivalent installation.

```powershell
$env:ANDROID_HOME = "$env:TEMP\accessproofAndroid\sdk"
Push-Location apps\android
.\gradlew.bat verifyModel assembleDebug testDebugUnitTest assembleDebugAndroidTest
Pop-Location
```

Debug APK path is `apps/android/app/build/outputs/apk/debug/app-debug.apk`. This is a development package. Signing for store release is outside the pilot. See the [Android notes](../apps/android/README.md) for the runtime and coordinate model.

For optional sync, add these two **public** values to **apps/android/local.properties**, preserving unrelated lines. Use the project origin without a path and a key starting with `sb_publishable_`. A new APK and install are necessary for changes.

```properties
ACCESSPROOF_SUPABASE_URL=
ACCESSPROOF_SUPABASE_PUBLISHABLE_KEY=
```

From reviewed visit details the operator explicitly selects a workspace and logs in. The queue database stores project, user ID, workspace ID, visit ID and state. It stores no password or bearer token. Retry by reopening the same visit after restoring connectivity and signing in again. A queued or interrupted job cannot be transferred under another account. The interaction is foreground and user-initiated. There is no automatic background uploader.

The app reserves the reviewed payload and two image slots, then verifies each private object by downloading it and matching its bytes before finalisation. Retries can reuse identical uploads. If a digest, owner or payload differs, investigate it instead of changing the bucket to public or overwriting an object. No privileged server key is required.

## Rollback and verification

Use the previous verified Vercel deployment if a new build fails. Preserve database contents and use forward migrations for schema fixes. Do not reapply the fresh migration or reset a live project. The [access tests](../supabase/tests/run.mjs) are isolated and need no connection.

Once the local settings match Production, run the [catalog audit](../supabase/tests/hosted-audit.sql) before and after the [supervised hosted check](../apps/web/README.md#supervised-hosted-check). The test signs in two ordinary accounts, writes two small synthetic JPEGs and grants the second account access only to the new test workspace. Keep this separate from CI and from any workspace containing real evidence. See [verification status](DEPLOYMENT_STATUS.md) for actual results.
