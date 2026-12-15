import unittest
import csv
from pathlib import Path
from evaluate import load_trace, pilot, summarize, stats


class Evaluation(unittest.TestCase):
    def test_logcat_buffer_markers(self):
        rows = ["--------- beginning of main", '{"session":"a","event":"start","tNs":10}']
        self.assertEqual(load_trace(rows)["a"]["counts"]["feedback"], 0)

    def test_retake_resets_window_but_counts_the_failed_attempt(self):
        trace = [
            dict(event="begin", tNs=10),
            dict(event="begin", tNs=500000000),
            dict(event="window", tNs=1750000000, spanNs=800000000),
        ]
        report = summarize(trace)
        self.assertEqual(report["scan_starts"], 2)
        self.assertEqual(report["accepted_frame_span_ms"]["median"], 800)
        self.assertEqual(report["confirmation_to_scan_result_ms"]["median"], 1250)

    def test_do_not_mix_clocks_or_uncommitted_draws(self):
        trace = [
            dict(event="start", tNs=0, realtime=False),
            dict(event="frame", tNs=200, frameNs=50),
            dict(event="feedback", kind="inference", frameNs=50, tNs=200000050, submitted=True),
            dict(event="feedback", kind="quality", frameNs=50, tNs=210000050, submitted=False),
        ]
        self.assertEqual(summarize(trace)["excluded_feedback"], 2)
        trace[0]["realtime"] = True
        result = summarize(trace)
        self.assertEqual(result["frame_to_commit_ms"]["inference"]["p95"], 200)
        self.assertEqual(result["excluded_feedback"], 1)
        self.assertIsNone(result["session_seconds"])
        self.assertEqual(stats(range(1, 21))["p95"], 19)

    def test_no_leakage_or_negative_labels_for_unobservable(self):
        with (Path(__file__).parents[1] / "fixtures/synthetic-pilot.csv").open() as f:
            data = list(csv.DictReader(f))
        result = pilot(data)
        self.assertIsNone(result["development/photo"]["precision"])
        self.assertEqual(result["development/guided"]["observable"], 1)
        data[-1]["fn"] = 1
        with self.assertRaises(ValueError):
            pilot(data)
        data[-1].update(fn=0, split="heldout")
        with self.assertRaisesRegex(ValueError, "leakage"):
            pilot(data)
