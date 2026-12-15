# AccessProof

**Offline AI for Repeatable Access Inspections**

iQOO Builders Cup · India Edition · Open Innovation

Team **outlier** · Gaurav Singh, lead · IIT (BHU) Varanasi

[Try the public walkthrough](https://accessproof-dun.vercel.app) · [Team review](https://accessproof-dun.vercel.app/review) · [Free service limits](docs/FREE_TIER.md)

[Read the proposal (PDF)](docs/AccessProof_Proposal.pdf) · [Editable Word document](docs/AccessProof_Proposal.docx) · [Read on GitHub](docs/IDEA.md) · [Round 1 copy](docs/ROUND1_SUBMISSION.md)

![Illustration of the same approach on two visits, with a chair appearing in the inspection area](docs/assets/cover.png)

*Illustrative checkpoint. All illustrations are synthetic. No field measurements or customer claims.*

## Did the entrance change, or did the camera move?

A facilities team checking a ramp after an event needs to see the same stretch of ground as the last shift. A photo of the doorway alone might miss a chair on the approach. AccessProof gives an operator a reference view and an inspection area to match on every visit.

1. **Register** a checkpoint, photograph the reference and trace the area to inspect.
2. **Revisit** with the reference overlay. Confirm the framing and follow specific prompts for motion, poor light or blur.
3. **Review** chair and bicycle suggestions grouped within the scan. Correct mistakes or record an unsupported observation by hand.
4. **Compare** timestamped images and decisions in local history. Share only selected records with a team workspace.

| What the phone reports | What the operator does |
|---|---|
| Potential obstruction candidate | Check the image and confirm or correct the finding |
| No supported object detected | Review the area for missed items and unsupported hazards |
| Insufficient evidence | Capture again with better alignment, stability or lighting |

An empty detection does **not** establish a clear route. This assistant cannot certify accessibility, infer physical clearance, guarantee usability, navigate for someone or replace a professional assessment.

## What we aim to learn

The test is whether combining repeat views, actionable retake guidance and short-term grouping improves the records another person can use. Compare ordinary photographs and a checklist, a fixed-rate detector and guided capture across **8 proposed checkpoints and 80 clips**. Measure review time, duplicate findings and phone resource use alongside detection quality. These are plans, not results.

[Study design](docs/EVALUATION_PLAN.md) · [Prior work and source limits](docs/RESEARCH_LEDGER.md) · [Architecture](docs/ARCHITECTURE.md) · [Illustration sources](docs/ASSET_PROVENANCE.md) · [Delivery ledger](docs/DELIVERY_PLAN.md)

## Run the prototype

| Component | Starting point |
|---|---|
| [Native Android](apps/android/README.md) | In `apps/android` with JDK 21 and Android SDK 35 run `.\gradlew.bat assembleDebug testDebugUnitTest`. The app packages EfficientDet-Lite0 INT8 and LiteRT for CPU inference. The debug APK is in `app/build/outputs/apk/debug/`. |
| [Public site](apps/web/README.md) | In `apps/web` with Node 22 run `npm ci` then `npm run dev`. Open [localhost:3000](http://localhost:3000/). The illustrated walkthrough and downloads work without credentials. |
| [Optional team service](supabase/README.md) | [Team review](https://accessproof-dun.vercel.app/review) is live on Vercel Hobby with Supabase Free. Sign in with a pre-created pilot account. A two-account hosted test passed with synthetic JPEGs. Physical Android upload remains untested. In `supabase/tests` run `npm ci` then `npm test` for isolated PostgreSQL policies. |

Use [the three-minute demo](docs/DEMO_SCRIPT.md) to walk through a staged inspection. Keep field images, credentials and personal details out of the repository.

[Verification results and limits](docs/DEPLOYMENT_STATUS.md) · [Build and deployment guide](docs/DEPLOYMENT_GUIDE.md) · [Remaining actions](docs/MANUAL_STEPS.md)
