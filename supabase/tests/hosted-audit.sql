-- Read-only catalog and Storage metadata checks for the dedicated project.
-- Run as the project owner, separately from the ordinary client integration test.
-- Only aggregate counts and booleans are returned.
with app_tables as (
  select relname, relrowsecurity from pg_class
  where relnamespace='public'::regnamespace and relkind='r'
    and relname in ('organizations','memberships','checkpoints','inspections','findings','decisions','evidence')
), app_functions as (
  select oid from pg_proc where pronamespace='public'::regnamespace
    and proname in ('create_workspace','add_member','reserve_inspection','finish_inspection')
), object_policies as (
  select policyname, cmd, roles, lower(coalesce(with_check,qual)) as predicate
  from pg_policies where schemaname='storage' and tablename='objects'
), staged as (
  select i.id, i.completed_at, count(e.path) as expected,
    count(o.name) as stored,
    count(*) filter (where o.metadata->>'mimetype'='image/jpeg'
      and o.metadata->>'size'=e.bytes::text
      and jsonb_typeof(o.metadata->'size') in ('number','string')) as valid,
    count(*) filter (where jsonb_typeof(o.metadata->'size')='number') as numeric_sizes
  from public.inspections i
  left join public.evidence e on e.inspection_id=i.id and e.org_id=i.org_id
  left join storage.objects o on o.bucket_id='inspection-evidence' and o.name=e.path
  where i.model='synthetic-test-only' and i.payload->>'config'='synthetic'
  group by i.id, i.completed_at
)
select
  (select count(*) from app_tables where relrowsecurity) as rls_tables,
  (select count(*) from app_functions where has_function_privilege('authenticated',oid,'execute')
     and not has_function_privilege('anon',oid,'execute')) as authenticated_rpcs,
  exists(select 1 from storage.buckets where id='inspection-evidence' and public=false
     and file_size_limit=6291456 and allowed_mime_types=array['image/jpeg']) as private_jpeg_6mib,
  (select relrowsecurity from pg_class where oid='storage.objects'::regclass) as object_rls,
  -- Check for the expected clauses. The ordinary-user HTTP tests exercise their effect.
  (select count(*) from object_policies
    where roles=array['authenticated']::name[]
    and predicate like '%bucket_id = ''inspection-evidence''%evidence e%path = objects.name%'
    and ((policyname='ap_add' and cmd='INSERT'
      and predicate like '%inspections i%created_by = %auth.uid()%completed_at is null%')
      or (policyname='ap_view' and cmd='SELECT'))) as scoped_object_policies,
  (select count(*) from object_policies
    where policyname not in ('ap_view','ap_add')) as other_object_policies,
  count(*) filter (where completed_at is not null and expected=2 and stored=2 and valid=2) as verified_staged_visits,
  count(*) filter (where completed_at is not null and (expected<>2 or stored<>2 or valid<>2)) as invalid_staged_visits,
  count(*) filter (where completed_at is null) as pending_staged_visits,
  coalesce(sum(numeric_sizes),0) as numeric_size_fields
from staged;
