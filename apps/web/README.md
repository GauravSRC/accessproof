# AccessProof web

The public page at `/` works without a cloud project. The library ramp is an original SVG in [scene.tsx](app/scene.tsx). The controls switch between three synthetic examples. They never access the camera or run a detector. The mark in `app/icon.svg` and `app/brand.tsx` is original. [DM Sans](https://fontsource.org/fonts/dm-sans) (OFL) and [Lucide](https://lucide.dev/license) icons are bundled through npm.

## Reproduce on Windows

Run from the repository root with Node 22.x (tested on 22.14.0) and npm.

```powershell
Set-Location apps/web
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
$env:PLAYWRIGHT_SKIP_BROWSER_GC='1'
npx.cmd playwright install --only-shell chromium
npm.cmd run test:browser
npm.cmd start
```

Open [the local site](http://localhost:3000). Use `npm.cmd run dev` during development. Both dev and production builds copy the checked-in proposal files from `../../docs` to the ignored `public/downloads` directory. Missing files fail the build. Restart the dev command after changing either export.

The browser check starts the production build on loopback port 32417. It exercises keyboard controls and checks document width at six viewport sizes, two automated axe accessibility scans, browser errors, internal anchors and byte-for-byte proposal downloads. It cannot establish complete accessibility. Set `SAVE_SCREENSHOTS=1` to capture local screenshots under `test-results`. Set `TEST_BASE_URL` to an actual deployment origin to run against it instead.

## Vercel

The [live presentation](https://accessproof-dun.vercel.app) and [review route](https://accessproof-dun.vercel.app/review) use Vercel Hobby and [GauravSRC/accessproof](https://github.com/GauravSRC/accessproof) on main. The existing project uses Root Directory `apps/web`, **Include source files outside of the Root Directory in the Build Step**, Next.js, Node 22.x and the framework output default. [Build settings](https://vercel.com/docs/builds/configure-a-build) are in `vercel.json`. Install with `npm ci` and build with `npm run build`. Redeploy after changes to the proposal if the provider skips monorepo builds outside this root.

The [Next.js CSP](https://nextjs.org/docs/app/guides/content-security-policy) uses a fresh nonce on dynamically rendered pages. The SVG uses presentation attributes. `NEXT_PUBLIC_SITE_URL` is optional site metadata. Never place a secret in a public environment variable.

## Optional team console

Configure a Supabase project using the repository migrations. Set the HTTPS project URL and `sb_publishable_` client key from Supabase in `.env.local` using [.env.example](.env.example) or the corresponding Vercel project environment. Rebuild after changes. Only `/review` needs this configuration. With no configuration it explains why team review is unavailable.

The console uses [password authentication](https://supabase.com/docs/reference/javascript/auth-signinwithpassword) for existing users. There is no callback route. Sessions stay in tab memory. Reload clears the browser state. Use **Sign out** before leaving to request server-side revocation of this session. The project URL is the only extra production connection origin allowed on `/review`.

1. Open `/review` and sign in. Select or create a workspace. Use the displayed workspace ID in the phone's sync dialog. An owner can grant access to all workspace evidence by adding another authenticated user's ID, shown under their email. Verify the recipient first.
2. After a phone upload, choose **Refresh** and select a completed inspection. [Private downloads](https://supabase.com/docs/reference/javascript/storage-from-download) use the active session. The browser checks both paths, byte counts, JPEG type, SHA-256 digests and image decoding before showing the reference and revisit side by side. This detects differences from submitted hashes. It does not prove that a submission is truthful.
3. Review the reference polygon, machine state and operator outcome. The console leaves inspection decisions on the phone. Turn off the overlay to inspect unmarked images. Access changes cannot retract evidence that has already been viewed.

### Isolated synthetic console test

Run in a fresh PowerShell session in `apps/web` after installing dependencies and the Playwright browser. Use only the synthetic values below. Browser requests to this test origin are intercepted locally. This exercises the UI and client integrity checks independently of the live service and database policies.

```powershell
$env:NEXT_PUBLIC_SUPABASE_URL = 'https://synthetic-test.supabase.co'
$env:NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_synthetic'
$env:TEST_MOCK_REVIEW = '1'
npm.cmd run build
npm.cmd run test:browser
```

Close the synthetic shell and rebuild with the intended deployment settings before serving the website.
