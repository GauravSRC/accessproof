// Disposable local PostgreSQL (WASM). Stub only Supabase-managed catalogs and JWT lookup.
import { PGlite } from '@electric-sql/pglite'
import { readFileSync, readdirSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { randomUUID } from 'node:crypto'

const db = new PGlite()
await db.exec(`
  create role authenticated;
  create role anon;
  create schema auth;
  create table auth.users(id uuid primary key);
  create function auth.uid() returns uuid language sql stable as
    $$ select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid $$;
  create schema storage;
  create table storage.buckets(id text primary key, name text, public boolean,
    file_size_limit bigint, allowed_mime_types text[]);
  create table storage.objects(bucket_id text, name text, metadata jsonb, primary key(bucket_id,name));
  alter table storage.objects enable row level security;
  grant usage on schema auth,storage,public to anon, authenticated;
  grant all on storage.objects to anon, authenticated;
  alter default privileges in schema public grant all on tables to anon, authenticated;
`)
for (const file of readdirSync('../migrations').filter(f => f.endsWith('.sql')).sort()) {
  await db.exec(readFileSync('../migrations/' + file, 'utf8'))
}
const [alice,bob,carol,cp,id] = Array.from({length:5}, () => randomUUID())
const query = async (sql,...args) => (await db.query(sql,args)).rows
const scalar = async (...args) => Object.values((await query(...args))[0])[0]
const user = async uid => {
  await db.exec('reset role')
  await query("select set_config('request.jwt.claim.sub',$1,false)",uid || '')
  await db.exec(uid ? 'set role authenticated' : 'set role anon')
}
const denied = async (fn, pattern = /permission denied|row-level security/) => assert.rejects(fn,pattern)
const count = table => scalar('select count(*)::int from ' + table)
const reserve = (org,p) => scalar('select reserve_inspection($1,$2)',org,JSON.stringify(p))
const finish = org => scalar('select finish_inspection($1,$2)',org,id)
const upload = (name,size=42) => query("insert into storage.objects values ('inspection-evidence',$1,$2)",
  name, JSON.stringify({mimetype:'image/jpeg',size}))

await query('insert into auth.users values ($1),($2),($3)',alice,bob,carol)
assert.deepEqual(await query("select public,file_size_limit::int,allowed_mime_types from storage.buckets"),
  [{public:false,file_size_limit:6291456,allowed_mime_types:['image/jpeg']}])
await user(alice)
const a = await scalar("select create_workspace('A')")
await query('select add_member($1,$2)',a,carol)
const payload = {id,checkpoint_id:cp,created_by:alice,name:'Synthetic',polygon:[[0,0],[0,1],[1,1]],
  reference_sha256:'a'.repeat(64),visit_sha256:'b'.repeat(64),visit_bytes:42,reference_bytes:42,
  captured_ms:1700000000000,state:'CANDIDATE',model:'synthetic-test-only',config:'synthetic',
  findings:[{label:'chair'}],decision:'CORRECT',notes:'fixture'}
await denied(() => reserve(a,{...payload,created_by:bob}), /identity/)
await denied(() => reserve(a,{...payload,visit_bytes:6291457}), /check constraint/)
assert.equal(await count('checkpoints'),0)
assert.equal(await reserve(a,payload),id)
assert.equal(await reserve(a,payload),id)
assert.equal(await count('findings'),1)
await denied(() => reserve(a,{...payload,notes:'conflict'}), /Inspection conflict/)
await denied(() => query('update inspections set created_by=$1',bob))
await denied(() => finish(a), /Missing/)
const path = [a,alice,id].join('/') + '/'
await denied(() => upload(path+'other.jpg'))
await upload(path+'reference.jpg')
await denied(() => finish(a), /Missing/)
await user(carol)
assert.equal(await count('inspections'),0)
assert.equal(await count('storage.objects'),0)
await denied(() => query("update memberships set role='owner'"))
await denied(() => query('select add_member($1,$2)',a,bob), /Owner required/)
await denied(() => upload(path+'visit.jpg'))
await user(alice)
await upload(path+'visit.jpg',12)
await denied(() => finish(a), /Missing/)
// Simulate a corrected Storage metadata response from the service.
await db.exec('reset role')
await query("update storage.objects set metadata=jsonb_set(metadata,'{size}','42')")
await user(alice)
await finish(a)
const completed = await scalar('select completed_at::text from inspections')
assert.ok(completed)
await finish(a)
await reserve(a,payload)
assert.equal(await scalar('select completed_at::text from inspections'),completed)
assert.equal(await count('inspections'),1)
assert.equal((await query('delete from storage.objects returning name')).length,0)
await user(carol)
assert.equal(await count('storage.objects'),2)
assert.equal(await count('decisions'),1)
await user(bob)
const b = await scalar("select create_workspace('B')")
for (const t of ['checkpoints','inspections','findings','decisions','evidence','storage.objects'])
  assert.equal(await count(t),0,t)
assert.equal(await count('organizations'),1)
await denied(() => reserve(a,payload), /identity/)
await denied(() => reserve(b,payload), /identity/)
await denied(() => reserve(b,{...payload,created_by:bob,id:randomUUID()}), /Checkpoint conflict/)
await denied(() => finish(a), /Not your/)
await denied(() => upload(path+'visit.jpg'))
await denied(() => query("insert into memberships values ($1,$2,'owner')",a,bob))
await user(null)
assert.equal(await count('storage.objects'),0)
await denied(() => query("select create_workspace('X')"))
await denied(() => query('select * from evidence'))
await denied(() => upload(path+'visit.jpg'))
await db.exec('reset role')
const [audit] = await query(readFileSync('hosted-audit.sql', 'utf8'))
assert.equal(Number(audit.rls_tables), 7)
assert.equal(Number(audit.authenticated_rpcs), 4)
assert.equal(audit.private_jpeg_6mib, true)
assert.equal(audit.object_rls, true)
assert.equal(Number(audit.scoped_object_policies), 2)
assert.equal(Number(audit.other_object_policies), 0)
assert.equal(Number(audit.verified_staged_visits), 1)
assert.equal(Number(audit.invalid_staged_visits), 0)
assert.equal(Number(audit.pending_staged_visits), 0)
assert.equal(Number(audit.numeric_size_fields), 2)
await db.close()
console.log('PASS: grants, RLS, two tenants, membership, owner binding, references, immutable retries, partial uploads, private object access, anonymous denial')
