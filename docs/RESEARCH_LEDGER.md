# Evidence and decision ledger

All links checked **15 December 2026**. Dates below are publication or page-update dates where identified. “Undated” means none verified. Vendor and project descriptions establish precedent, not independent performance results.

| Source · organisation · date | Kind | Supported claim and decision | Limit / open question |
|---|---|---|---|
| [Terms and Conditions](https://iqoobuilderscup.reskilll.com/terms/) · iQOO / Reskilll · 10 Dec 2026 | Official rules | Idea due 15 Dec 2026 at 23:59 IST. Original work during the event, attributed libraries and models, final repository freeze. Preserve commits and provenance. | Read full eligibility, rights and venue terms. The precise freeze time comes at the venue. |
| [Builders Cup India programme, scoring and FAQ](https://iqoobuilderscup.reskilll.com/) · iQOO / Reskilll · 2026 edition | Official rules | Teams of 1–3. Any Android phone for prototype, iQOO 16 at final. AI location flexible, phone central. Four equal idea criteria. Prioritise a phone demo. | No published performance guarantee. Form field limits come from the team brief, recheck in portal. |
| [Mapping sidewalk accessibility with smartphone imagery and Visual AI](https://pubmed.ncbi.nlm.nih.gov/39533904/) · Diego Morra et al., Philosophical Transactions A · online 13 Nov 2024, issue 16 Dec 2024 | Research evidence, abstract | Sidewalk AI Scanner combines participatory smartphone imagery with sidewalk feature analysis. Mobile visual accessibility analysis has prior art. | Does not establish chair detection performance, reviewer benefit or transfer to campus entrances. |
| [Open Walks](https://senseable.mit.edu/wip/open-walks/) · MIT Senseable City Lab · undated | Research project description | Browser-based sidewalk data collection, geolocated obstacle and surface analysis, multimodal interpretation. Distinguish our repeated fixed views and human decisions from a mapping objective. | Project description, no comparative evaluation here. |
| [NetLux AI](https://www.iqgeo.com/products/netlux-ai) · IQGeo · undated | Vendor material | Telecom and utility field photo analysis and work quality validation. Field quality feedback is established practice. | No inference about campus performance, pricing, feature absences or return on investment. |
| [Road Condition Monitoring System](https://roadbounce.com/) · RoadBounce · undated | Vendor material | Describes phone road surveys and camera-based pothole reporting. A useful adjacent example of mobile collection and reporting. | Road surveys have different targets and viewpoints. Vendor claims untested here. |
| [Object Detector](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector) · Google AI Edge · undated | Implementation documentation | MediaPipe exposes EfficientDet-Lite0 detection and box results. Use a supported CPU runtime and verify labels directly from the artifact. | Detector scores do not determine blockage. Validate runtime, exact model licence and domain shift separately. |
| [Image analysis](https://developer.android.com/media/camera/camerax/analyze) · Android Developers · 1 Dec 2026 | Implementation documentation | Latest-frame backpressure avoids a growing work queue. Release each ImageProxy. | Skipping frames affects the observation window. Measure time to feedback, not just inference. |
| [Thermal API](https://developer.android.com/games/optimize/adpf/thermal) · Android Developers · 25 Nov 2026 | Implementation documentation | OS thermal status and headroom can contextualise sustained load and trigger reduced work. | Availability varies. These are not direct battery energy measurements. |
| [Configuring a Build](https://vercel.com/docs/builds/configure-a-build) · Vercel · 28 Aug 2026 | Implementation documentation | Root Directory, framework and install/build settings determine the build context. Point the project at apps/web. | Local build cannot prove deployed file availability or production access. |
| [API keys](https://supabase.com/docs/guides/getting-started/api-keys) · Supabase · 18 Nov 2026 | Implementation documentation | Publishable keys belong in clients. Elevated keys bypass access controls. | The key does not identify a signed-in user. Check JWT identity and RLS. |
| [Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security) · Supabase · 7 Dec 2026 | Implementation documentation | Policies can scope rows to auth.uid(). Pair with explicit grants and constrained membership. | Test actual roles and attempts to change ownership. Privileged SQL alone is insufficient. |
| [Control access to Storage files](https://supabase.com/docs/guides/storage/security/access-control) · Supabase · 9 Dec 2026 | Implementation documentation | Storage operations depend on policies on storage.objects. Authorise reads and insertions separately. | A database test cannot establish hosted MIME, size enforcement or byte integrity. |

## Further implementation sources

Accessed 15 December 2026. These are implementation documents, with limits on what they establish.

| Source · organisation · date | Decision | Limit |
|---|---|---|
| [LiteRT for Android](https://developers.google.com/edge/litert/android) · Google AI Edge · version table | Use the CPU Interpreter API to control image scaling and decode the outputs directly. | The documented API alone does not validate the app’s decoder. |
| [EfficientDet-Lite0 model card](https://huggingface.co/litert-community/MediaPipe-ObjectDetector-EfficientDet-Lite0) · LiteRT Community · undated | Model family is labelled Apache 2.0 and includes INT8. Retain attribution and licence. | Use the actual Android asset checksum and label file for identity and class indices. |
| [Monorepo FAQ](https://vercel.com/docs/monorepos/monorepo-faq) · Vercel · 11 Aug 2026 and [Node versions](https://vercel.com/docs/functions/runtimes/node-js/node-js-versions) · 27 Feb 2026 | Enable build access to sibling docs and select Node 22.x. | Hosted patch version and build output require deployment checks. |
| [Database functions](https://supabase.com/docs/guides/database/functions) · Supabase · undated | Qualify relations and set an empty search path for narrowly granted definer functions. | Privileged functions require their own authorisation checks. |
| [Standard uploads](https://supabase.com/docs/guides/storage/uploads/standard-uploads) and [downloads](https://supabase.com/docs/guides/storage/serving/downloads) · Supabase · undated | Use JPEG POST and authenticated downloads to verify retry contents. | Local RLS tests do not exercise HTTP object storage. |
| [Password authentication](https://supabase.com/docs/guides/auth/passwords) and [sign out](https://supabase.com/docs/guides/auth/signout) · Supabase · undated | Sign in pre-created users and close the phone session with local scope. | Existing access tokens may remain valid until expiry. |

## Testable contribution

Compare repeated visits to the same registered area. Ask whether guiding a retake before review, grouping only observations within one scan and persisting the operator’s decision together improve the fraction of comparable records, without unacceptable delay or thermal load. Neither guided photography, local detection nor before/after records alone establish novelty. The initial pilot cannot establish general applicability or willingness to pay.

## Calendar and scoring

All dates in December 2026. Shortlist 16, prototype 16–20, top 15 on 22, in-person Bengaluru final 26–27 (30 hours). Idea points are 25 each for innovation, mobile relevance, feasibility and impact. Prototype weights are technical feasibility 35, innovation 20, viability 20, phone readiness 15 and presentation 10. Final weights are working iQOO 16 solution 30, AI and phone 20, HackTracker 10, innovation and fit 15, viability 15 and pitch 10. Preserve the integrity of telemetry. Do not infer final scores from development tests.
