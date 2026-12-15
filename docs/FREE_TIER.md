# Free service limits · 15 December 2026

| Service | Verification | Limits for this pilot |
|---|---|---|
| [Vercel Hobby](https://vercel.com/docs/plans/hobby) | Authenticated team API showed Hobby, owner access and no trial. The production project belongs to that team. | Personal noncommercial hackathon presentation. Use the [included 100 GB/month fast data transfer](https://vercel.com/pricing) and provider domain. Accept a limit or pause instead of upgrading. |
| [Supabase Free](https://supabase.com/pricing) | The organisation dashboard showed Free. The authenticated CLI matched the organisation and its healthy AccessProof project in London. Both active slots were in use including AccessProof. No other project was changed. | [Up to two active free projects across owner/admin organisations](https://supabase.com/docs/guides/platform/billing-on-supabase), 500 MB database per project, 1 GB file storage, 5 GB egress and 5 GB cached egress. |
| [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | Public repository and standard Ubuntu runners verified. | Standard hosted compute is free for public repositories. Keep reports small and short-lived. Do not use larger billed runners. |

Use just two compressed, staged JPEGs per smoke run. Upload verification downloads each file again. Opening a comparison also consumes egress. Avoid repeated tests, videos and the planned dataset on this service. Keep pre-created email/password pilot users and avoid [SMTP dependencies](https://supabase.com/docs/guides/auth/auth-smtp).

A [low-activity Free database](https://supabase.com/docs/guides/platform/free-project-pausing) can pause after seven days. Open Supabase Dashboard, choose the organisation and AccessProof project, select **Restore project** and wait for healthy status. The documented restore window is one year after pausing. Check an existing comparison after restoration. Do not reapply the migration, create a duplicate or schedule artificial traffic. If the service is unavailable, retain local records and retry manually after restoration.

Plan limits may change. Check the project and parent organisation again before future changes. If a quota is exhausted, stop the affected cloud operation. No paid plan, trial, overage, external model service or custom domain is required.
