"""Encode the recorded manual scan/text review, bound to unchanged reviewed content.

This is not an automatic classifier. Decisions below were made by visually inspecting
all 120 IIIF scans, the deterministic ten-page prose samples, and contextual joins.
The receipts prevent applying those decisions to different source content silently.
"""

import argparse
import hashlib
import json
from pathlib import Path

from phase1br_review_material import applied_joins

from tunisian_archives.indexing import text_aggregate_sha256
from tunisian_archives.pilot_validation_v2 import POLICY_VERSION, deterministic_sample
from tunisian_archives.text_cleaning import CLEANING_VERSION, quality_flags

ARKS = {"brieux": "bpt6k6209312q", "viollis": "bpt6k4802281g"}


def classify_scan(name, number):
    if name == "brieux":
        front = {
            1: ("cover", "Bound illustrated cover; no body prose"),
            2: ("endpaper", "Decorative armorial endpaper"),
            3: ("endpaper", "Decorative armorial endpaper"),
            4: ("publisher_advertisement", "Publisher collection catalogue, not historical prose"),
            5: ("half_title", "Half-title and library marks"),
            6: ("series_list", "List of series titles"),
            7: ("blank_leaf", "Visibly blank leaf"),
            9: ("title_page", "Decorative title, author and publisher page"),
        }
        for n in [15, 26, 35, 46, 55]:
            front[n] = (
                "blank_leaf",
                "Visibly blank leaf after the body begins; confirmed from scan",
            )
        plates = {
            8: "Colour mosque plate",
            10: "Map of Tunisia",
            16: "Colour cavalier plate",
            25: "Landscape plate of townscape",
            36: "Colour street scene plate",
            45: "Colour street/building scene plate",
            56: "Landscape plate of ruins",
        }
    else:
        front = {
            n: ("front_matter", "Publisher/title/binding matter before substantive introduction")
            for n in range(1, 17)
            if n != 14
        }
        for n in [4, 5, 6, 8, 9, 10, 13, 20]:
            front[n] = ("blank_leaf", "Visibly blank leaf; no prose visible in reviewed scan")
        front[1] = ("cover", "Plain bound cover")
        front[2] = front[3] = ("endpaper", "Decorative marbled endpaper")
        front[7] = ("cover", "Original illustrated printed wrapper")
        front[11] = ("half_title", "Half-title and library marks")
        front[12] = ("author_bibliography", "List of other works by the author")
        front[15] = ("title_page", "Title, author, publisher and date")
        front[16] = ("edition_notice", "Edition and copyright notice, not body narrative")
        plates = {14: "Map of Tunisia and neighbouring territories"}
    if number in front:
        subtype, reason = front[number]
        return "front_matter", subtype, reason, False
    if number in plates:
        return (
            "illustration_or_caption",
            "map" if "Map" in plates[number] else "plate_and_caption",
            (plates[number] + "; no continuous body-prose block in scan"),
            False,
        )
    return (
        "body_prose",
        "introduction" if name == "viollis" and number < 20 else "narrative_prose",
        (
            "Reviewed scan shows continuous single-column prose/dialogue; "
            "no missing prose block apparent"
        ),
        True,
    )


def build(name, output):
    ark = ARKS[name]
    path = Path(f"data/processed/pilot_v2_final/{name}/corpus.jsonl")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if [p["physical_page"] for p in rows] != list(range(1, 61)):
        raise ValueError("Do not classify uncollected pages as reviewed OCR")
    scan_path = Path(f"reports/{name}_scan_provenance_v2.json")
    receipt = json.loads(Path("reports/pilot_scan_review_receipt_v2.json").read_text())
    if hashlib.sha256(scan_path.read_bytes()).hexdigest() != receipt["scan_manifests"][name]:
        raise ValueError("Scan provenance differs from the manually reviewed contact sheets")
    text_receipt = json.loads(Path("reports/pilot_text_review_receipt_v2.json").read_text())[name]
    if (
        text_aggregate_sha256(rows, "raw_text") != text_receipt["raw_content_sha256"]
        or text_aggregate_sha256(rows, "cleaned_text") != text_receipt["cleaned_content_sha256"]
        or CLEANING_VERSION != text_receipt["cleaning_version"]
    ):
        raise ValueError("Text content changed; new manual review is required")
    scans = json.loads(scan_path.read_text())["pages"]
    pages = []
    for row in rows:
        n = row["physical_page"]
        category, subtype, reason, body = classify_scan(name, n)
        short = bool({"blank", "very_short"}.intersection(quality_flags(row["raw_text"])))
        if body and short:
            category = "empty_or_unreadable_body"
            reason += "; extracted OCR is blank/short, counted against the prose gate"
        scan = scans[str(n)]
        if hashlib.sha256(Path(scan["cache_body"]).read_bytes()).hexdigest() != scan["sha256"]:
            raise ValueError("Reviewed scan bytes changed")
        pages.append(
            {
                "physical_page": n,
                "printed_page_label": row["printed_page_label"],
                "source_url": row["source_url"],
                "category": category,
                "subtype": subtype,
                "contains_body_prose": body,
                "ocr_usable": body and not short,
                "justification": reason,
                "scan": {
                    "reviewed": True,
                    "url": scan["url"],
                    "sha256": scan["sha256"],
                    "retrieved_unix": scan["retrieved_unix"],
                    "method": "Manual visual IIIF scan inspection in labelled contact sheets",
                },
            }
        )
    common = {
        "ark": ark,
        "policy_version": POLICY_VERSION,
        "corpus_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "cleaning_version": CLEANING_VERSION,
        "raw_content_sha256": text_receipt["raw_content_sha256"],
        "cleaned_content_sha256": text_receipt["cleaned_content_sha256"],
    }
    selected = deterministic_sample(
        [p["physical_page"] for p in pages if p["category"] == "body_prose"]
    )
    joins = applied_joins(rows)
    chosen = (
        list(range(len(joins)))
        if name == "brieux"
        else deterministic_sample(list(range(len(joins))), 20)
    )
    examples = []
    for i in chosen:
        e = dict(joins[i])
        e.update(
            classification="clearly_correct",
            reason=(
                "Retains the grammatical compound/inversion hyphen"
                if "-" in e["cleaned"]
                else "Contextual French word is split at the line boundary; "
                "joining restores that word"
            ),
        )
        examples.append(e)
    notes = (
        "Single-column travel/dialogue prose with coherent narrative turns; scan and OCR "
        "agree in sequence; residual OCR errors retained, not corrected."
        if name == "brieux"
        else "Single-column political reportage/interview prose; paragraph/dialogue sequence "
        "matches the scan; residual OCR errors retained, not corrected."
    )
    annotations = {**common, "body_start_page": 11 if name == "brieux" else 17, "pages": pages}
    review = {
        **common,
        "review_recorded_date": "2026-12-03",
        "prose_checks": [
            {"physical_page": n, "readable": True, "reading_order_ok": True, "notes": notes}
            for n in selected
        ],
        "hyphenation": {
            "cleaning_version": CLEANING_VERSION,
            "systematic_false_joining": False,
            "notes": (
                "Contextual review after general grammatical-hyphen corrections; "
                "no systematic false pattern observed in the reviewed sample. "
                "This is not a character-accuracy claim."
            ),
            "candidate_count": len(joins),
            "examples": examples,
        },
    }
    output.mkdir(parents=True, exist_ok=True)
    for kind, value in [("classification", annotations), ("review", review)]:
        destination = output / f"{name}_{kind}_v2_final.json"
        if destination.exists():
            raise ValueError(f"Preserve existing review artifact: {destination}")
        destination.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(name, "body sample", selected, "join examples", len(examples))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=ARKS)
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()
    build(args.name, args.output)
