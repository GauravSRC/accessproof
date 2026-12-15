-- Fresh Supabase project. No direct client writes to inspection data.
begin;
create schema ap_private;
revoke all on schema ap_private from public;
grant usage on schema ap_private to authenticated;

create table public.organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null check (length(trim(name)) between 1 and 120),
  created_by uuid not null references auth.users,
  created_at timestamptz not null default now()
);
create table public.memberships (
  org_id uuid references public.organizations,
  user_id uuid references auth.users,
  role text not null check (role in ('owner','member')),
  primary key(org_id,user_id)
);
create index memberships_user on public.memberships(user_id,org_id);
create table public.checkpoints (
  id uuid primary key,
  org_id uuid not null,
  created_by uuid not null,
  name text not null check (length(trim(name)) between 1 and 200),
  polygon jsonb not null check (jsonb_typeof(polygon)='array' and jsonb_array_length(polygon) between 3 and 256),
  reference_sha256 text not null check (reference_sha256 ~ '^[0-9a-f]{64}$'),
  unique(org_id,id),
  foreign key(org_id,created_by) references public.memberships
);
create table public.inspections (
  id uuid primary key,
  org_id uuid not null,
  checkpoint_id uuid not null,
  created_by uuid not null,
  captured_ms bigint not null check (captured_ms > 0),
  state text not null check (state in ('CANDIDATE','NONE','INSUFFICIENT')),
  model text not null,
  payload jsonb not null check (octet_length(payload::text) <= 131072),
  completed_at timestamptz,
  unique(org_id,id),
  foreign key(org_id,checkpoint_id) references public.checkpoints(org_id,id),
  foreign key(org_id,created_by) references public.memberships
);
create index inspections_by_org on public.inspections(org_id,captured_ms desc);
create table public.findings (
  org_id uuid not null,
  inspection_id uuid not null,
  ordinal int not null,
  detail jsonb not null check(jsonb_typeof(detail)='object'),
  primary key(inspection_id,ordinal),
  foreign key(org_id,inspection_id) references public.inspections(org_id,id)
);
create table public.decisions (
  org_id uuid not null,
  inspection_id uuid primary key,
  outcome text not null check(outcome in ('CONFIRM','CORRECT','MANUAL','NO_FINDING')),
  notes text not null check(length(notes)<=4000),
  foreign key(org_id,inspection_id) references public.inspections(org_id,id)
);
create table public.evidence (
  org_id uuid not null,
  inspection_id uuid not null,
  kind text not null check(kind in ('reference','visit')),
  path text not null unique,
  sha256 text not null check(sha256 ~ '^[0-9a-f]{64}$'),
  bytes integer not null check(bytes between 1 and 6291456),
  primary key(inspection_id,kind),
  foreign key(org_id,inspection_id) references public.inspections(org_id,id)
);

-- No caller-supplied user id in policy helpers. Break recursive policy lookups.
create function ap_private.member_of(workspace uuid) returns boolean
language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.memberships where org_id=workspace and user_id=auth.uid())
$$;
create function ap_private.can_read_visit(visit uuid) returns boolean
language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.inspections i where i.id=visit
    and ap_private.member_of(i.org_id) and (i.completed_at is not null or i.created_by=auth.uid()))
$$;

do $$
declare t text;
begin
  foreach t in array array['organizations','memberships','checkpoints','inspections','findings','decisions','evidence'] loop
    execute format('alter table public.%I enable row level security',t);
    execute format('revoke all on public.%I from public, anon, authenticated',t);
    execute format('grant select on public.%I to authenticated',t);
  end loop;
end $$;
create policy org_read on public.organizations for select to authenticated using (ap_private.member_of(id));
create policy membership_read on public.memberships for select to authenticated using (user_id=(select auth.uid()));
create policy checkpoint_read on public.checkpoints for select to authenticated using (ap_private.member_of(org_id));
create policy visit_read on public.inspections for select to authenticated using (
  ap_private.member_of(org_id) and (completed_at is not null or created_by=(select auth.uid())));
create policy finding_read on public.findings for select to authenticated using (ap_private.can_read_visit(inspection_id));
create policy decision_read on public.decisions for select to authenticated using (ap_private.can_read_visit(inspection_id));
create policy evidence_read on public.evidence for select to authenticated using (ap_private.can_read_visit(inspection_id));

create function public.create_workspace(p_name text) returns uuid
language plpgsql security definer set search_path='' as $$
declare workspace uuid;
begin
  if auth.uid() is null then raise exception 'Sign in required'; end if;
  insert into public.organizations(name,created_by) values(trim(p_name),auth.uid()) returning id into workspace;
  insert into public.memberships values(workspace,auth.uid(),'owner');
  return workspace;
end $$;

create function public.add_member(p_org uuid,p_user uuid) returns void
language plpgsql security definer set search_path='' as $$
begin
  if not exists(select 1 from public.memberships where org_id=p_org and user_id=auth.uid() and role='owner')
    then raise exception 'Owner required'; end if;
  insert into public.memberships values(p_org,p_user,'member') on conflict do nothing;
end $$;

-- Retry only when the entire canonical JSON payload and authenticated owner agree.
create function public.reserve_inspection(p_org uuid,p_payload jsonb) returns uuid
language plpgsql security definer set search_path='' as $$
declare
  actor uuid := auth.uid();
  visit uuid := (p_payload->>'id')::uuid;
  cp uuid := (p_payload->>'checkpoint_id')::uuid;
  k text;
begin
  if not ap_private.member_of(p_org) or actor is distinct from (p_payload->>'created_by')::uuid
    then raise exception 'Invalid membership or identity'; end if;
  if jsonb_typeof(p_payload->'findings') is distinct from 'array'
    then raise exception 'Expected findings array'; end if;
  insert into public.checkpoints(id,org_id,created_by,name,polygon,reference_sha256)
    values(cp,p_org,actor,p_payload->>'name',p_payload->'polygon',p_payload->>'reference_sha256')
    on conflict(id) do nothing;
  if not exists(select 1 from public.checkpoints where id=cp and org_id=p_org
    and name=p_payload->>'name' and polygon=p_payload->'polygon'
    and reference_sha256=p_payload->>'reference_sha256')
    then raise exception 'Checkpoint conflict'; end if;
  insert into public.inspections(id,org_id,checkpoint_id,created_by,captured_ms,state,model,payload)
    values(visit,p_org,cp,actor,(p_payload->>'captured_ms')::bigint,p_payload->>'state',p_payload->>'model',p_payload)
    on conflict(id) do nothing;
  if not found then
    if exists(select 1 from public.inspections where id=visit and org_id=p_org and created_by=actor and payload=p_payload)
      then return visit; end if;
    raise exception 'Inspection conflict';
  end if;
  insert into public.decisions values(p_org,visit,p_payload->>'decision',p_payload->>'notes');
  insert into public.findings(org_id,inspection_id,ordinal,detail)
    select p_org,visit,n,value from jsonb_array_elements(p_payload->'findings') with ordinality as f(value,n);
  foreach k in array array['reference','visit'] loop
    insert into public.evidence values(p_org,visit,k,
      p_org::text||'/'||actor::text||'/'||visit::text||'/'||k||'.jpg',
      p_payload->>(k||'_sha256'), (p_payload->>(k||'_bytes'))::integer);
  end loop;
  return visit;
end $$;

insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
  values('inspection-evidence','inspection-evidence',false,6291456,array['image/jpeg']);
create policy ap_view on storage.objects for select to authenticated using (
  bucket_id='inspection-evidence' and exists(select 1 from public.evidence e where e.path=objects.name));
create policy ap_add on storage.objects for insert to authenticated with check (
  bucket_id='inspection-evidence' and exists(
    select 1 from public.evidence e join public.inspections i on e.inspection_id=i.id
    where e.path=objects.name and i.created_by=(select auth.uid()) and i.completed_at is null));

-- Storage itself owns object metadata. Clients verify downloaded bytes against SHA-256.
create function public.finish_inspection(p_org uuid,p_id uuid) returns uuid
language plpgsql security definer set search_path='' as $$
begin
  if not ap_private.member_of(p_org) or not exists(select 1 from public.inspections
    where id=p_id and org_id=p_org and created_by=auth.uid()) then raise exception 'Not your inspection'; end if;
  if (select count(*) from public.evidence e join storage.objects o
      on o.bucket_id='inspection-evidence' and o.name=e.path
      where e.inspection_id=p_id and o.metadata->>'mimetype'='image/jpeg'
        and (o.metadata->>'size')::bigint=e.bytes) <> 2
    then raise exception 'Missing or invalid uploads'; end if;
  update public.inspections set completed_at=now() where id=p_id and completed_at is null;
  return p_id;
end $$;

revoke all on all functions in schema ap_private from public,anon;
grant execute on all functions in schema ap_private to authenticated;
revoke all on function public.create_workspace(text), public.add_member(uuid,uuid),
  public.reserve_inspection(uuid,jsonb), public.finish_inspection(uuid,uuid) from public,anon;
grant execute on function public.create_workspace(text), public.add_member(uuid,uuid),
  public.reserve_inspection(uuid,jsonb), public.finish_inspection(uuid,uuid) to authenticated;
commit;
