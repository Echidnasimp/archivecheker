"""Deterministic review extraction only: this script does not approve any page or join."""

import argparse
import json
import re
from pathlib import Path

from tunisian_archives.pilot_validation_v2 import deterministic_sample
from tunisian_archives.text_cleaning import clean_text

PATTERN = re.compile(r"(?<![\w'’\-])[^\W\d_]+-(?: -)?\r?\n[^\W\d_]+(?:-[^\W\d_]+)?")


def applied_joins(rows):
    examples = []
    for row in rows:
        raw = row["raw_text"]
        for match in PATTERN.finditer(raw):
            nearby = raw[max(0, match.start() - 1) : match.end() + 1]
            corrected, operations = clean_text(match[0])
            if not clean_text(nearby)[1] or corrected == match[0]:
                continue
            examples.append(
                {
                    "physical_page": row["physical_page"],
                    "raw": match[0],
                    "cleaned": corrected,
                    "operations": operations,
                    "context": raw[max(0, match.start() - 70) : match.end() + 70],
                }
            )
    return examples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.corpus.read_text().splitlines()]
    candidates = applied_joins(rows)
    selected = deterministic_sample(list(range(len(candidates))), min(20, len(candidates)))
    evidence = {"candidate_count": len(candidates), "examples": [candidates[i] for i in selected]}
    args.output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))
