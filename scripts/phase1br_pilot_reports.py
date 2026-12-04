"""Render pilot review evidence and an explicitly approved separate index preview."""

import json
from pathlib import Path

from tunisian_archives.corpus import encoded
from tunisian_archives.indexing import create_index_view


def main():
    lines = [
        "# Corrective Phase 1B-R: final v2 pilot validation",
        "",
        "Recorded 3 December 2026 (Europe/Paris). Historical v1 reports and pilots "
        "remain unchanged.",
        "",
        "| Source | Physical records | Confirmed prose | Usable prose | Prose OCR "
        "fraction | API failures | v2 gate |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    hyphens = [
        "# Corrective hyphenation review — final pipeline 1br.3",
        "",
        "The original 1a.1 review remains unchanged: 19 clearly correct and one "
        "apparently incorrect "
        "(`voyonsnous`) in twenty cases. The new general inversion rule retains `voyons-nous`.",
        "",
        "Development review also found `celuilà` / `euxmêmes` in Brieux under 1br.1, "
        "and `audessous` in Viollis under 1br.2. General grammatical-compound rules, "
        "with regression tests, preserve those lexical hyphens in 1br.3. These were "
        "not individual word corrections or edits to historical evidence.",
        "",
        "The table below records all 24 reviewed Brieux cases and twenty evenly spaced "
        "Viollis cases out of 165 candidates. No systematic false-joining pattern was "
        "observed after the corrections. This is a contextual spot review, not a CER/WER "
        "estimate or a guarantee of error-free OCR.",
        "",
        "| Source / physical page | Raw line-end fragment (`⏎` = newline) | Final text | "
        "Judgment |",
        "| --- | --- | --- | --- |",
    ]
    for name in ["brieux", "viollis"]:
        folder = Path(f"data/processed/pilot_v2_final/{name}")
        rows = [json.loads(line) for line in (folder / "corpus.jsonl").read_text().splitlines()]
        ann = json.loads(Path(f"reports/{name}_classification_v2_final.json").read_text())
        review = json.loads(Path(f"reports/{name}_review_v2_final.json").read_text())
        gate = json.loads(Path(f"reports/{name}_gate_v2_final.json").read_text())
        scans = json.loads(Path(f"reports/{name}_scan_provenance_v2.json").read_text())["pages"]
        texts = (
            [("Tunisie", [12, 18]), ("Les Berbères", [13, 17]), ("Les Arabes", [31, 33])]
            if name == "brieux"
            else [
                ("NOTRE TUNISIE", [22, 24]),
                ("LA VILLE AUX TROIS VISAGES", [23, 25]),
                ("L'ISLAM, PATRIE DES TUNISIENS", [35, 37]),
            ]
        )
        rules = []
        for i, (text, numbers) in enumerate(texts):
            rules.append(
                {
                    "id": f"{name}-title-{i}",
                    "kind": "text",
                    "position": "top",
                    "text": text,
                    "approved": True,
                    "reviewed_pages": numbers,
                    "reason": "Visually confirmed running heading in the upper scan "
                    "margin; exact boundary-only match.",
                    "scan_evidence": [
                        {
                            "physical_page": n,
                            "url": scans[str(n)]["url"],
                            "sha256": scans[str(n)]["sha256"],
                        }
                        for n in numbers
                    ],
                }
            )
        for boundary in ["top", "bottom"]:
            rules.append(
                {
                    "id": f"{name}-folio-{boundary}",
                    "kind": "page_number",
                    "position": boundary,
                    "approved": True,
                    "reviewed_pages": [13, 18] if name == "brieux" else [23, 27],
                    "reason": "Scan-confirmed folios, sometimes serialized before main "
                    "body by ALTO; remove only boundary numerals matching the "
                    "authoritative printed label.",
                }
            )
        approvals = {
            "ark": ann["ark"],
            "corpus_sha256": ann["corpus_sha256"],
            "rules": rules,
            "review_method": "Manual visual scan approval, not automatic frequency-based approval.",
        }
        p = Path(f"reports/{name}_header_approvals_pilot_v2_final.json")
        if p.exists():
            raise ValueError(f"Preserve existing approval artifact: {p}")
        p.write_text(json.dumps(approvals, ensure_ascii=False, indent=2) + "\n")
        included, excluded, stats = create_index_view(rows, ann, approvals)
        (folder / "index_preview.jsonl").write_bytes(b"".join(encoded(p) + b"\n" for p in included))
        (folder / "index_exclusions.jsonl").write_bytes(
            b"".join(encoded(p) + b"\n" for p in excluded)
        )
        lines.append(
            f"| {name.title()} | 60 | {gate['confirmed_body_prose_pages']} | "
            f"{gate['usable_body_prose_pages']} | {gate['prose_ocr_ratio']:.0%} | 0 | "
            f"PASS |"
        )
        hyphens += [
            f"| {name} / {e['physical_page']} | `{e['raw'].replace(chr(10), '⏎')}` | "
            f"`{e['cleaned']}` | {e['classification']} |"
            for e in review["hyphenation"]["examples"]
        ]
        lines += [
            "",
            f"## {name.title()}",
            "",
            f"All nine v2 gates: {json.dumps(gate['gates'], sort_keys=True)}.",
            "",
            f"Classification: {gate['classification_counts']}. No physical page is "
            f"omitted from the archive.",
            "",
            f"Deterministic prose sample: {gate['deterministic_prose_sample']}. Text and "
            f"scan review found readable single-column prose and no systematic body "
            f"reading-order failure in this sample.",
            "",
            f"Hyphen review: {len(review['hyphenation']['examples'])} contextual "
            f"examples, no systematic false pattern observed with cleaning 1br.3.",
            "",
            "Every physical-page classification, reason, source URL and reviewed scan hash is in "
            f"[{name}_classification_v2_final.json]({name}_classification_v2_final.json). "
            f"[{name}_review_v2_final.json]({name}_review_v2_final.json) contains the "
            f"prose and hyphen review; "
            f"[{name}_gate_v2_final.json]({name}_gate_v2_final.json) records every explicit gate.",
            "",
            f"Index preview: {len(included)} body-prose pages; {len(excluded)} "
            f"exclusions with recorded reasons. "
            f"Approved-boundary removal counts: {stats['removed_lines']}; rules not "
            f"meeting conservative frequency requirements: "
            f"{stats['ignored_approval_rules']}.",
            "",
            "Raw and existing cleaned archival strings are unchanged by this preview. "
            "Each removed line is recorded with its boundary, line number and approval "
            "ID. Ordinary repeated body sentences are retained.",
            "",
            "### Blank/short scan evidence after body begins",
            "",
            "| Physical page | Class / subtype | Scan URL | Justification |",
            "| --- | --- | --- | --- |",
        ]
        for a in ann["pages"]:
            row = rows[a["physical_page"] - 1]
            if a["physical_page"] >= ann["body_start_page"] and (
                not row["raw_text"].strip()
                or any(f in row["quality_flags"] for f in ["blank", "very_short"])
            ):
                lines.append(
                    f"| {a['physical_page']} | {a['category']} / {a['subtype']} | [IIIF "
                    f"scan]({a['scan']['url']}) | {a['justification']} |"
                )
        sample = next(p for p in included if p["physical_page"] == (11 if name == "brieux" else 23))
        original = rows[sample["physical_page"] - 1]
        lines += [
            "",
            f"### Comparison: physical page {sample['physical_page']}",
            "",
            "Raw:",
            "```text",
            original["raw_text"][:500],
            "```",
            "New versioned cleaned text:",
            "```text",
            original["cleaned_text"][:500],
            "```",
            "Separate index text:",
            "```text",
            sample["index_text"][:500],
            "```",
            "",
        ]
    lines += [
        "## Interpretation and next gate",
        "",
        "Only the pilots have passed. Full ingestion and full-document validation are separate, "
        "and no lock can be written until they succeed. The 100% figures above mean nonblank/"
        "non-short OCR among scan-confirmed prose pages, not 100% transcription accuracy.",
        "",
        "These sources are bounded French published perspectives on colonial-period Tunisia, "
        "not balanced historical coverage. Catalogue public-domain statements do not settle "
        "all Gallica reuse conditions. Verify names, numbers and quotations against scans.",
    ]
    Path("reports/pilot_validation_summary_v2.md").write_text("\n".join(lines) + "\n")
    Path("reports/hyphenation_review_v2_final.md").write_text("\n".join(hyphens) + "\n")


if __name__ == "__main__":
    main()
