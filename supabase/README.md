# Optional review service

Use the [single initial migration](migrations/202612150001_accessproof.sql) once on a fresh Supabase project. No second setup file is needed. The app works with an empty schema configuration on the phone. No remote database is modified by the tests below.

## Trust and data flow

1. Only authenticated sessions can call the four public functions. `create_workspace(p_name)` assigns its caller as owner. Only that owner can call `add_member(p_org,p_user)` for an existing Auth user. Membership rows have no client mutation grants. The helper schema must remain outside exposed API schemas.
2. `reserve_inspection(p_org,p_payload)` binds the submitted author to auth.uid(), enforces organisation-scoped references and inserts the checkpoint, inspection, decision, observations and two upload slots atomically. Global UUIDs prohibit silently sharing a checkpoint across organisations. Reusing the same inspection UUID requires the same user, organisation and JSONB payload. The checkpoint must also match by name, polygon and reference digest.
3. The client uploads immutable JPEGs under `org/author/visit/{reference,visit}.jpg` in private bucket `inspection-evidence`. A member cannot write another user's slots. No overwrite, update or delete policies are granted. Storage enforces JPEG MIME and a 6 MiB cap. MIME does not validate image contents. Use the authenticated download endpoint and compare SHA-256 with the local files.
4. `finish_inspection(p_org,p_id)` requires two Storage metadata entries of the expected size and type. An interrupted upload stays pending and can be retried. Only the submitting user sees pending inspections. Members can read completed organisation records. A checkpoint name and geometry are member-visible as soon as reserved. Metadata checks cannot guarantee the continued existence of object bytes or the truth of user-submitted observations. Refuse to present unavailable images as verified evidence.

This is a pilot for trusted reviewers. Keep a dedicated project with no overlapping permissive policies. Offboarding, administrative erasure of pending and completed evidence, audit logs, rate limits and retention automation need an operator process before use beyond a supervised trial. Membership references preserve authorship and restrict deleting a member with authored records. Disable that account through Auth and revoke sessions before administrative cleanup.

## Isolated regression test

Run `npm ci` followed by `npm test` in `supabase/tests`. Node runs PostgreSQL in memory via PGlite, creates minimal auth and storage tables and maps session claims to user IDs, then applies the real migration. The test changes roles and attempts prohibited operations as anonymous, member and two tenant owners. It exercises the database engine, constraints, grants and RLS, without GoTrue, PostgREST or Storage HTTP. The stub grants broad table access to Storage so a passing denial must survive RLS. Never run the harness against hosted data.

## Read-only hosted checks

In SQL Editor, verify seven tables with row security, one private JPEG bucket and only the two scoped select/insert policies for this bucket. Inspect other policies for conflicts. Privileged results do not establish user isolation.

```sql
select tablename, rowsecurity from pg_tables where schemaname='public'
  and tablename in ('organizations','memberships','checkpoints','inspections','decisions','findings','evidence');
select id, public, file_size_limit, allowed_mime_types from storage.buckets where id='inspection-evidence';
select policyname, cmd, roles, qual, with_check from pg_policies
  where schemaname='storage' and tablename='objects';
select i.id,i.completed_at,count(o.name) as uploaded from public.inspections i
  join public.evidence e on e.inspection_id=i.id left join storage.objects o
  on o.bucket_id='inspection-evidence' and o.name=e.path group by i.id;
```
