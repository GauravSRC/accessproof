"use client";

import { createClient, type SupabaseClient, type User } from "@supabase/supabase-js";
import { useEffect, useState, type FormEvent } from "react";
import { cloud } from "../../cloud";
import { Visits } from "./visits";

// Tab-local, in-memory sessions keep a shared browser from restoring evidence
// after reload. Each new user gets a fresh workspace and evidence component tree.
export function Console() {
  const [client, setClient] = useState<SupabaseClient>();
  const [user, setUser] = useState<User | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!cloud) return;
    const api = createClient(cloud.origin, cloud.key, {
      auth: { detectSessionInUrl: false, persistSession: false },
      global: { fetch: (url, init) => fetch(url, { ...init, cache: "no-store" }) },
    });
    const { data } = api.auth.onAuthStateChange((_, session) => setUser(session?.user ?? null));
    setClient(api);
    const restore = (event: PageTransitionEvent) => { if (event.persisted) location.reload(); };
    window.addEventListener("pageshow", restore);
    return () => {
      data.subscription.unsubscribe();
      void api.auth.stopAutoRefresh();
      window.removeEventListener("pageshow", restore);
    };
  }, []);

  async function login(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!client || busy) return;
    const fields = new FormData(event.currentTarget);
    setError("");
    setBusy(true);
    try {
      const { error } = await client.auth.signInWithPassword({
        email: String(fields.get("email")).trim(),
        password: String(fields.get("password")),
      });
      if (error) setError("Sign-in failed. Check your account details and connection.");
    } catch {
      setError("Cannot reach the workspace. Check your connection.");
    } finally { setBusy(false); }
  }

  async function logout() {
    if (!client) return;
    setBusy(true);
    setUser(null);
    try {
      const { error } = await client.auth.signOut({ scope: "local" });
      if (error) throw error;
    } catch {
      // A reload drops the in-memory session even if server revocation failed.
      location.reload();
    } finally { setBusy(false); }
  }

  if (!client) return <p role="status">Preparing sign-in…</p>;
  if (!user) return <form className="review-panel" onSubmit={login} method="post">
    <p>Sign in with your team account. Reloading the page ends this browser session.</p>
    <label>Email<input name="email" type="email" autoComplete="email" required/></label>
    <label>Password<input name="password" type="password" autoComplete="current-password" required/></label>
    {error && <p role="alert">{error}</p>}
    <button className="button" disabled={busy}>Sign in</button>
  </form>;
  return <>
    <div className="review-row">
      <div>Signed in as <strong>{user.email}</strong><p>Your user ID <code>{user.id}</code></p></div>
      <button className="outline" onClick={logout}>Sign out</button>
    </div>
    <Workspaces key={user.id} client={client} userId={user.id}/>
  </>;
}

type Workspace = { id: string; name: string; created_by: string };

function Workspaces({ client, userId }: { client: SupabaseClient; userId: string }) {
  const [spaces, setSpaces] = useState<Workspace[]>([]);
  const [selected, select] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [iteration, reload] = useState(0);
  useEffect(() => {
    let live = true;
    setBusy(true);
    client.from("organizations").select("id,name,created_by").order("name")
      .then(({ data, error }) => {
        if (!live) return;
        setBusy(false);
        if (error) setMessage("Could not load workspaces. Check access and retry.");
        setSpaces(data ?? []);
        select(id => data?.some(space => space.id === id) ? id : data?.[0]?.id ?? "");
      });
    return () => { live = false; };
  }, [client, iteration]);
  const current = spaces.find(space => space.id === selected);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const name = fields.get("name")?.toString().trim();
    const member = fields.get("member")?.toString().trim();
    if (busy || (!name && !member)) return;
    setBusy(true);
    setMessage("");
    try {
      const { data, error } = name
        ? await client.rpc("create_workspace", { p_name: name })
        : await client.rpc("add_member", { p_org: selected, p_user: member });
      if (error) throw error;
      form.reset();
      if (name) {
        select(data);
        reload(n => n + 1);
      } else setMessage("Member access granted.");
    } catch {
      setMessage("Request failed. Refresh and check your workspace, permissions and input before retrying.");
    } finally { setBusy(false); }
  }

  return <>
    <div className="review-row">
      <label>Workspace
        <select disabled={busy || !spaces.length} value={selected} onChange={event => {
          setMessage("");
          select(event.target.value);
        }}>
          {!spaces.length && <option value="">No workspaces</option>}
          {spaces.map(space => <option key={space.id} value={space.id}>{space.name}</option>)}
        </select>
      </label>
      <button className="outline" disabled={busy} onClick={() => { setMessage(""); reload(n => n + 1); }}>Refresh</button>
    </div>
    {current && <p>Workspace ID for Android <code>{current.id}</code></p>}
    <details>
      <summary>Create a workspace</summary>
      <form className="review-row" onSubmit={submit}>
        <label>Name<input name="name" required maxLength={120} pattern=".*\S.*"/></label>
        <button className="button" disabled={busy}>Create workspace</button>
      </form>
    </details>
    {current?.created_by === userId && <details key={selected}>
      <summary>Grant member access</summary>
      <p>This gives the selected user access to all evidence in <strong>{current.name}</strong>. Verify their ID first.</p>
      <form className="review-row" onSubmit={submit}>
        <label>User ID<input name="member" required pattern="[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"/></label>
        <button className="button" disabled={busy}>Add member</button>
      </form>
    </details>}
    {message && <p role="status">{message}</p>}
    {current && !busy && <Visits key={selected} client={client} workspace={selected}/>}
  </>;
}
