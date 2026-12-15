"""Summarise *observations*, never fabricate device timings or fill in hidden frames."""
import argparse
import csv
import json
import math
from collections import defaultdict
from statistics import median
from pathlib import Path


def ratio(n, d):
    return n / d if d else None


def stats(sample):
    sample = sorted(sample)
    return {"n": len(sample), "median": median(sample) if sample else None,
            "p95": sample[math.ceil(len(sample) * .95) - 1] if sample else None}


def load_trace(lines):
    sessions = defaultdict(list)
    for line in lines:
        if line.strip() and not line.lstrip().startswith("---------"):
            row = json.loads(line[line.index("{"):])
            sessions[row["session"]].append(row)
    if not sessions:
        raise ValueError("No AccessProof sessions found")
    return {key: summarize(rows) for key, rows in sessions.items()}


def summarize(rows):
    rows = sorted(rows, key=lambda r: r["tNs"])
    groups = defaultdict(list)
    for r in rows:
        groups[r["event"]].append(r)
    starts, stops = groups["start"], groups["stop"]
    intact = len(starts) == len(stops) == 1 and stops[0]["tNs"] > starts[0]["tNs"]
    duration = (stops[0]["tNs"] - starts[0]["tNs"]) / 1e9 if intact else None
    real = len(starts) == 1 and starts[0].get("realtime") is True
    analysis = {r["frameNs"] for r in groups["frame"]}
    feedback = groups["feedback"]
    latencies, rendered = defaultdict(list), set()
    rejected = 0
    for r in feedback:
        delta = (r["tNs"] - r["frameNs"]) / 1e6
        if (not real or r.get("submitted") is not True or delta < 0
                or r["frameNs"] not in analysis):
            rejected += 1
            continue
        latencies[r["kind"]].append(delta)
        rendered.add(r["frameNs"])
    resources = groups["resources"]
    def samples(field):
        return [r[field] for r in resources if r.get(field, -1) >= 0]
    battery = samples("batteryPct")
    windows, elapsed = [], []
    start = None
    for row in rows:
        if row["event"] == "begin":
            start = row["tNs"]
        if row["event"] == "window":
            windows.append(row["spanNs"] / 1e6)
            if start is not None:
                elapsed.append((row["tNs"] - start) / 1e6)
                start = None
    return {
        "session_seconds": duration, "camera_clock_realtime": real,
        "counts": {k: len(groups[k]) for k in ("frame", "preview", "inference", "feedback", "resources")},
        "events_per_session_second": {k: ratio(len(groups[k]), duration)
                                      for k in ("frame", "preview", "inference")},
        "unpaired_analysis_frames": len(analysis - rendered),
        "excluded_feedback": rejected,
        "frame_to_commit_ms": {k: stats(v) for k, v in latencies.items()},
        "accepted_frame_span_ms": stats(windows),
        "confirmation_to_scan_result_ms": stats(elapsed),
        "scan_starts": len(groups["begin"]),
        "peak_pss_kb": max(samples("pssKb"), default=None),
        "thermal_status_sequence": samples("thermal"),
        "battery_percentage_point_drop": battery[0] - battery[-1] if len(battery) >= 2 else None
    }


def pilot(rows):
    splits, groups, visits = {}, defaultdict(list), set()
    for row in rows:
        split, arm = row["split"], row["arm"]
        if split not in {"development", "tuning", "heldout"} or arm not in {"photo", "fixed", "guided"}:
            raise ValueError("Invalid split or arm")
        for field in ("checkpoint", "session", "clip"):
            key = (field, row[field])
            if not row[field] or splits.setdefault(key, split) != split:
                raise ValueError("Missing ID or data leakage across splits: " + str(key))
        key = (arm, row["clip"])
        if key in visits:
            raise ValueError("Duplicate arm and clip")
        visits.add(key)
        for k in ("observable", "usable", "retakes", "tp", "fp", "fn", "duplicates", "inspect_ms", "review_ms"):
            row[k] = int(row[k])
            if row[k] < 0 or (k in ("observable", "usable") and row[k] > 1):
                raise ValueError("Invalid count: " + k)
        if (not row["observable"] or arm == "photo") and any(row[k] for k in ("tp","fp","fn","duplicates")):
            raise ValueError("Do not score detection on unobservable clips or photo-only arm")
        if row["duplicates"] > row["fp"]:
            raise ValueError("Extra copies also count as false positives")
        groups[split + "/" + arm].append(row)
    if not groups:
        raise ValueError("No observations")
    results = {}
    for key, group in groups.items():
        n = len(group)
        counts = {k: sum(r[k] for r in group) for k in
                  ("observable", "usable", "retakes", "tp", "fp", "fn", "duplicates")}
        tp = counts["tp"]
        results[key] = dict(counts, attempts=n, checkpoints=len({r["checkpoint"] for r in group}),
                            usable_fraction=ratio(counts["usable"], n),
                            precision=ratio(tp, tp + counts["fp"]), recall=ratio(tp, tp + counts["fn"]),
                            inspect_ms=stats([r["inspect_ms"] for r in group]),
                            review_ms=stats([r["review_ms"] for r in group]))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["trace", "pilot"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    with args.file.open(encoding="utf-8-sig") as f:
        report = load_trace(f) if args.mode == "trace" else pilot(csv.DictReader(f))
    print(json.dumps({"input": args.file.name, "summary": report}, indent=2))
