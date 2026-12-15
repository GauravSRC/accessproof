import type { SupabaseClient } from "@supabase/supabase-js";
import { useEffect, useState } from "react";

type Decision = { outcome: string; notes: string };
type Evidence = { kind: "reference" | "visit"; path: string; sha256: string; bytes: number };
type Finding = { detail: { label?: unknown; score?: unknown; hits?: unknown } };
type Visit = {
  id: string;
  org_id: string;
  created_by: string;
  captured_ms: number;
  state: "CANDIDATE" | "INSUFFICIENT" | "NONE";
  model: string;
  checkpoints: { name: string; polygon: unknown[] };
  decisions: Decision | Decision[];
  findings: Finding[];
  evidence: Evidence[];
};

const pageSize = 15;

export function Visits({ client, workspace }: { client: SupabaseClient; workspace: string }) {
  const [page, setPage] = useState(0);
  const [visits, setVisits] = useState<Visit[]>();
  const [selected, select] = useState("");
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let live = true;
    client.from("inspections")
      .select("id,org_id,created_by,captured_ms,state,model,checkpoints(name,polygon),decisions(outcome,notes),findings(detail),evidence(kind,path,sha256,bytes)")
      .eq("org_id", workspace)
      .not("completed_at", "is", null)
      .order("captured_ms", { ascending: false }).order("id")
      .range(page * pageSize, (page + 1) * pageSize)
      .overrideTypes<Visit[], { merge: false }>()
      .then(({ data, error }) => {
        if (!live) return;
        if (error) setFailed(true);
        setVisits(data ?? []);
      });
    return () => { live = false; };
  }, [client, workspace, page]);
  function turn(delta: number) {
    select("");
    setVisits(undefined);
    setPage(value => value + delta);
  }
  if (failed) return <p role="alert">Could not load inspections. Check access and refresh.</p>;
  if (!visits) return <p role="status">Reading inspections…</p>;
  const current = visits.find(visit => visit.id === selected);
  return <section className="visits">
    <h2>Reviewed visits</h2>
    <p>Only completed uploads appear here. Select a visit to verify both images.</p>
    {visits.length ? <label>Checkpoint and capture time
      <select value={selected} onChange={event => select(event.target.value)}>
        <option value="">Select a visit</option>
        {visits.slice(0, pageSize).map(visit => <option key={visit.id} value={visit.id}>
          {visit.checkpoints?.name} · {new Date(Number(visit.captured_ms)).toLocaleString()} · {visit.id.slice(0,8)}
        </option>)}
      </select>
    </label> : <p>No visits on this page.</p>}
    <div className="review-row">
      {page > 0 && <button className="outline" onClick={() => turn(-1)}>Newer visits</button>}
      {visits.length > pageSize && <button className="outline" onClick={() => turn(1)}>Older visits</button>}
    </div>
    {current && <Comparison key={current.id} client={client} visit={current}/>}
  </section>;
}

async function verify(client: SupabaseClient, visit: Visit, kind: Evidence["kind"]) {
  const meta = visit.evidence.find(item => item.kind === kind);
  const expected = [visit.org_id, visit.created_by, visit.id, kind + ".jpg"].join("/");
  if (!meta || meta.path !== expected) throw new Error("Invalid evidence path");
  const { error, data } = await client.storage.from("inspection-evidence").download(meta.path);
  if (error || data.size !== meta.bytes || data.type !== "image/jpeg") throw new Error("Invalid evidence");
  const hash = await crypto.subtle.digest("SHA-256", await data.arrayBuffer());
  const digest = Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, "0")).join("");
  if (digest !== meta.sha256) throw new Error("Evidence checksum mismatch");
  const bitmap = await createImageBitmap(data);
  bitmap.close();
  return data;
}

const states = {
  CANDIDATE: "Potential obstruction candidate — review required",
  NONE: "No supported object detected — review required",
  INSUFFICIENT: "Insufficient evidence — capture again",
};

function Comparison({ client, visit }: { client: SupabaseClient; visit: Visit }) {
  const [images, setImages] = useState<string[]>();
  const [failed, setFailed] = useState(false);
  const [showArea, setShowArea] = useState(true);
  useEffect(() => {
    let live = true;
    const urls: string[] = [];
    Promise.all([verify(client, visit, "reference"), verify(client, visit, "visit")])
      .then(files => {
        if (!live) return;
        for (const file of files) urls.push(URL.createObjectURL(file));
        setImages(urls);
      }).catch(() => { if (live) setFailed(true); });
    return () => {
      live = false;
      for (const url of urls) URL.revokeObjectURL(url);
    };
  }, [client, visit]);

  const decision = Array.isArray(visit.decisions) ? visit.decisions[0] : visit.decisions;
  const polygon = visit.checkpoints?.polygon;
  const valid = polygon?.every(point => Array.isArray(point) && point.length === 2 &&
    point.every(c => typeof c === "number" && c >= 0 && c <= 1));
  if (failed || !decision) return <p role="alert">Evidence unavailable or verification failed. Do not rely on this visit. Check access and refresh.</p>;
  if (!images) return <p role="status">Verifying both images…</p>;
  return <article>
    <h3>{visit.checkpoints.name}</h3>
    {valid && <label className="toggle">
      <input type="checkbox" checked={showArea} onChange={event => setShowArea(event.target.checked)}/>
      Show reference area on both views
    </label>}
    <div className="comparison">
      {images.map((url, i) => {
        const label = i === 0 ? "Reference" : "Visit";
        return <figure key={url}>
          <figcaption>{label}</figcaption>
          <div>
            <img src={url} alt={label + " evidence for " + visit.checkpoints.name} onError={() => setFailed(true)}/>
            {valid && showArea && <svg aria-hidden="true" viewBox="0 0 1 1" preserveAspectRatio="none">
              <polygon points={polygon.join(" ")} fill="#06b18f" fillOpacity=".13" stroke="#65ffce"
                strokeWidth="3" strokeDasharray="9 6" vectorEffect="non-scaling-stroke"/>
            </svg>}
          </div>
        </figure>;
      })}
    </div>
    <dl>
      <dt>Automated evidence</dt><dd>{states[visit.state]}</dd>
      <dt>Operator decision</dt><dd>{decision.outcome.replaceAll("_", " ")}</dd>
      <dt>Notes</dt><dd>{decision.notes || "No notes recorded"}</dd>
      <dt>Model</dt><dd>{visit.model}</dd>
      <dt>Grouped candidates</dt>
      <dd>{visit.findings.length || "None recorded"}</dd>
    </dl>
    {visit.findings.length > 0 && <ul>
      {visit.findings.map(({ detail }, i) => <li key={i}>
        {typeof detail.label === "string" ? detail.label : "Candidate"}
        {typeof detail.hits === "number" && " · " + detail.hits + " sightings"}
        {typeof detail.score === "number" && " · model score " + detail.score.toFixed(2)}
      </li>)}
    </ul>}
    <p className="status">The marked area is a visual guide. Detection and image overlap cannot establish clearance or certify accessibility.</p>
  </article>;
}
