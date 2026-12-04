"""Encode a content-bound manual full-scan classification; never guess unseen pages."""

import argparse
import hashlib
import json
from pathlib import Path

from tunisian_archives.indexing import text_aggregate_sha256
from tunisian_archives.pilot_validation_v2 import CATEGORIES, POLICY_VERSION
from tunisian_archives.text_cleaning import CLEANING_VERSION, quality_flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["lanessan", "brieux", "viollis"])
    parser.add_argument(
        "--map", type=Path, required=True, help="Manually recorded full-scan decisions"
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    corpus = Path(f"data/processed/full/{args.name}/corpus.jsonl")
    rows = [json.loads(line) for line in corpus.read_text().splitlines()]
    decisions = json.loads(args.map.read_text())
    scans_path = Path(f"reports/{args.name}_full_scan_provenance_v2.json")
    scans = json.loads(scans_path.read_text())
    if (
        decisions["corpus_sha256"] != hashlib.sha256(corpus.read_bytes()).hexdigest()
        or decisions["scan_manifest_sha256"] != hashlib.sha256(scans_path.read_bytes()).hexdigest()
        or decisions["reviewed_physical_pages"] != [p["physical_page"] for p in rows]
        or decisions["ark"] != rows[0]["document_ark"]
    ):
        raise ValueError("Every actual physical scan must be manually reviewed and content-bound")
    classified = []
    for row in rows:
        number = row["physical_page"]
        decision = decisions["non_body_pages"].get(str(number))
        if decision:
            category = decision["category"]
            subtype = decision["subtype"]
            reason = decision["reason"]
            body = False
            usable = False
            if category not in {"front_matter", "illustration_or_caption"}:
                raise ValueError("Non-body classes must be explicit, not disguised bad body OCR")
        else:
            body = True
            subtype = "body_prose"
            bad = decisions.get("unreadable_body_pages", {}).get(str(number))
            usable = not bad and not {"blank", "very_short"}.intersection(
                quality_flags(row["raw_text"])
            )
            category = "body_prose" if usable else "empty_or_unreadable_body"
            reason = bad or (
                "Reviewed scan contains continuous prose; OCR is nonblank/nonshort"
                if usable
                else "Scan has prose; blank/short OCR counts against prose quality"
            )
        if category not in CATEGORIES:
            raise ValueError("Unknown classification")
        scan = scans["pages"][str(number)]
        if hashlib.sha256(Path(scan["cache_body"]).read_bytes()).hexdigest() != scan["sha256"]:
            raise ValueError("Reviewed image bytes changed")
        classified.append(
            {
                "physical_page": number,
                "printed_page_label": row["printed_page_label"],
                "source_url": row["source_url"],
                "category": category,
                "subtype": subtype,
                "contains_body_prose": body,
                "ocr_usable": bool(usable),
                "justification": reason,
                "scan": {
                    "reviewed": True,
                    "url": scan["url"],
                    "sha256": scan["sha256"],
                    "retrieved_unix": scan["retrieved_unix"],
                    "method": "Manual scan review; ambiguous/short pages inspected individually",
                },
            }
        )
    result = {
        "ark": rows[0]["document_ark"],
        "policy_version": POLICY_VERSION,
        "corpus_sha256": decisions["corpus_sha256"],
        "cleaning_version": CLEANING_VERSION,
        "raw_content_sha256": text_aggregate_sha256(rows, "raw_text"),
        "cleaned_content_sha256": text_aggregate_sha256(rows, "cleaned_text"),
        "body_start_page": decisions["body_start_page"],
        "pages": classified,
    }
    if args.output.exists():
        raise ValueError("Preserve existing annotations; choose a new output")
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print("Recorded explicit manual classifications for", len(classified), "physical pages")


if __name__ == "__main__":
    main()
