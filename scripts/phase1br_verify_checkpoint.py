"""Read-only offline checkpoint/full-gate verification; no ingestion or locking."""

import hashlib
import json
from pathlib import Path

from tunisian_archives.corpus import valid_checkpoint
from tunisian_archives.gallica import GallicaClient
from tunisian_archives.indexing import create_index_view
from tunisian_archives.pilot_validation_v2 import evaluate_pilot_v2

CHECKPOINTS = {
    "lanessan": (
        "bpt6k112791m",
        273,
        "2cc4b8d1531684d989e01c21e6c33fa22142ad06f40df5324b0de0a118d2c223",
        "3cd93c4ea56473ef16eb1584ca7357e1205673826b45bda36b4bf9d91f3bc9b7",
    ),
    "brieux": (
        "bpt6k6209312q",
        126,
        "0fcae0e8665668e5857d4d0d64ef0c20172b6b7e7cb8fc10537790f83160f8d1",
        "b0020522efad2afb197c6a461abb4323697595199bb09f568778fe1584c1f594",
    ),
    "viollis": (
        "bpt6k4802281g",
        226,
        "5a4c2e673ba033f6024993b0c380a58a9118b931ffb374d71ba82c529adfd4eb",
        "82c8a3d028b097accd95878cdf0049f4a1884e0785b4207e1616086531f6f4b7",
    ),
}


def read_json(path):
    return json.loads(Path(path).read_text())


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    results = {}
    with GallicaClient(offline=True) as client:
        for name, (ark, count, corpus_hash, scan_hash) in CHECKPOINTS.items():
            root = Path(f"data/processed/full/{name}")
            corpus = root / "corpus.jsonl"
            if sha256(corpus) != corpus_hash:
                raise ValueError(f"Checkpoint changed: {name}")
            rows = [json.loads(line) for line in corpus.read_text().splitlines()]
            if [r["physical_page"] for r in rows] != list(range(1, count + 1)):
                raise ValueError(f"Physical sequence changed: {name}")
            if not all(valid_checkpoint(client, row) for row in rows):
                raise ValueError(f"Invalid cached ALTO provenance: {name}")
            for run_name in ["run.json", "first_complete_run.json"]:
                run = read_json(root / run_name)
                if run["interrupted"] or run["failures"]:
                    raise ValueError(f"Unsuccessful run: {name}/{run_name}")
            scan_path = Path(f"reports/{name}_full_scan_provenance_v2.json")
            scans = read_json(scan_path)
            if sha256(scan_path) != scan_hash or scans["failures"]:
                raise ValueError(f"Scan manifest changed: {name}")
            if set(scans["pages"]) != set(map(str, range(1, count + 1))):
                raise ValueError(f"Missing scan: {name}")
            for scan in scans["pages"].values():
                if sha256(scan["cache_body"]) != scan["sha256"]:
                    raise ValueError(f"Scan bytes changed: {name}")
            if name != "lanessan":
                pilot = Path(f"data/processed/pilot_v2_final/{name}")
                pilot_gate = evaluate_pilot_v2(
                    pilot / "corpus.jsonl",
                    ark,
                    read_json(f"reports/{name}_classification_v2_final.json"),
                    read_json(f"reports/{name}_review_v2_final.json"),
                    failures=read_json(pilot / "run.json")["failures"],
                )
                if not pilot_gate["passed"]:
                    raise ValueError(f"Pilot gate changed: {name}")
            annotations = read_json(f"reports/{name}_full_classification_v2.json")
            review = read_json(f"reports/{name}_full_review_v2.json")
            approvals = read_json(f"reports/{name}_full_header_approvals_v2.json")
            gate = evaluate_pilot_v2(
                corpus,
                ark,
                annotations,
                review,
                expected_pages=count,
                failures=read_json(root / "run.json")["failures"],
            )
            if gate != read_json(f"reports/{name}_full_gate_v2.json"):
                raise ValueError(f"Saved gate differs from evaluation: {name}")
            included, excluded, removals = create_index_view(rows, annotations, approvals)
            if len(included) + len(excluded) != count:
                raise ValueError(f"Invalid index partition: {name}")
            results[name] = {
                "checkpoint_valid": True,
                "physical_pages": count,
                "corpus_sha256": corpus_hash,
                "full_gate": gate,
                "provisional_included_count": len(included),
                "excluded_count": len(excluded),
                "removals": removals,
            }
    passed = all(r["full_gate"]["passed"] for r in results.values())
    print(json.dumps({"lock_eligible": passed, "documents": results}, indent=2, sort_keys=True))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
