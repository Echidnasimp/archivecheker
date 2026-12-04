"""Collect only the selected complete works, after recomputing both reviewed v2 gates."""

import json
import logging
from pathlib import Path

from tunisian_archives.corpus import ingest, seed_checkpoints
from tunisian_archives.gallica import GallicaClient
from tunisian_archives.pilot_validation_v2 import evaluate_pilot_v2
from tunisian_archives.scan_review import contact_sheets, fetch_scans
from tunisian_archives.storage import atomic_write

SELECTED = [("lanessan", "bpt6k112791m"), ("brieux", "bpt6k6209312q"), ("viollis", "bpt6k4802281g")]


def main():
    Path(".cache/phase1br").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.WARNING,
        handlers=[logging.StreamHandler(), logging.FileHandler(".cache/phase1br/network.log")],
        format="%(asctime)s %(levelname)s %(message)s",
    )
    for name, ark in SELECTED[1:]:
        root = Path("data/processed/pilot_v2_final") / name
        result = evaluate_pilot_v2(
            root / "corpus.jsonl",
            ark,
            json.loads(Path(f"reports/{name}_classification_v2_final.json").read_text()),
            json.loads(Path(f"reports/{name}_review_v2_final.json").read_text()),
            failures=json.loads((root / "run.json").read_text())["failures"],
        )
        if not result["passed"]:
            raise SystemExit(f"Full ingestion refused: {name} has not passed policy v2")
    with GallicaClient() as client:
        for name, ark in SELECTED:
            root = Path("data/processed/full") / name
            source = (
                Path("data/processed/pilot")
                if name == "lanessan"
                else Path("data/processed/pilot_v2_final") / name
            )
            print("SEED", name, seed_checkpoints(source, root, [ark]), flush=True)
            for attempt in range(3):
                run = ingest(client, [ark], root, Path(f"reports/collection_{name}_full_v2.md"))
                print(
                    "FULL RUN",
                    name,
                    attempt + 1,
                    run["retrieved"],
                    run["resumed"],
                    run["failures"],
                    flush=True,
                )
                if run["interrupted"]:
                    return
                if not run["failures"]:
                    break
            if run["failures"]:
                raise SystemExit(
                    f"Unrecovered API failures remain for {name}; no manifest may be locked"
                )
            receipt = root / "first_complete_run.json"
            if not receipt.exists():
                atomic_write(
                    receipt, (json.dumps(run, ensure_ascii=False, indent=2) + "\n").encode()
                )
            count = len(client.pagination(ark))
            metadata = Path(f"reports/{name}_full_scan_provenance_v2.json")
            scans = fetch_scans(client, ark, list(range(1, count + 1)), metadata)
            if scans["failures"]:
                raise SystemExit(
                    f"Scan failures remain for {name}; manual classifications incomplete"
                )
            for sheet in contact_sheets(
                metadata, Path(f".cache/full_review_v2/{name}"), batch_size=24
            ):
                print("CONTACT", sheet, flush=True)
            print("FULL COLLECTED", name, count, flush=True)


if __name__ == "__main__":
    main()
