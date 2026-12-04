"""Prepare full-document evidence without inferring any unreviewed approval."""

import argparse
import hashlib
import json
from pathlib import Path

from phase1br_review_material import applied_joins

from tunisian_archives.pilot_validation_v2 import deterministic_sample
from tunisian_archives.text_cleaning import quality_flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["lanessan", "brieux", "viollis"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    corpus = Path(f"data/processed/full/{args.name}/corpus.jsonl")
    rows = [json.loads(line) for line in corpus.read_text().splitlines()]
    material = {
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "total_pages": len(rows),
        "pages": [],
        "hyphen_candidates": applied_joins(rows),
    }
    for p in rows:
        material["pages"].append(
            {
                "physical_page": p["physical_page"],
                "printed_page_label": p["printed_page_label"],
                "characters": len(p["raw_text"]),
                "flags": quality_flags(p["raw_text"]),
                "first_lines": p["raw_text"].splitlines()[:4],
                "first_excerpt": p["raw_text"][:500],
                "last_excerpt": p["raw_text"][-200:],
            }
        )
    chosen = deterministic_sample(list(range(len(material["hyphen_candidates"]))), 20)
    material["deterministic_hyphen_sample"] = [material["hyphen_candidates"][i] for i in chosen]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(material, ensure_ascii=False, indent=2) + "\n")
    print("Prepared review material only; no page was classified or approved automatically.")


if __name__ == "__main__":
    main()
