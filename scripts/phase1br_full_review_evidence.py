"Encode the manual 2026-12-04 full review, including failures; never infer a pass."

import hashlib
import json
import re
from pathlib import Path

from tunisian_archives.indexing import create_index_view, text_aggregate_sha256
from tunisian_archives.pilot_validation_v2 import (
    POLICY_VERSION,
    deterministic_sample,
    evaluate_pilot_v2,
)
from tunisian_archives.text_cleaning import CLEANING_VERSION, clean_text

NOTES = {
    "lanessan": {
        5: (
            "Opening geography chapter: the scan has a title block followed by"
            " single-column prose; OCR follows the geographic introduction. Is"
            "olated letter/punctuation errors remain."
        ),
        35: (
            "Oasis sand accumulation and raised water sources: paragraph seque"
            "nce matches the scan; continuous readable prose beneath the runni"
            "ng head."
        ),
        63: (
            "Alfa exploitation followed by the Les Forêts subsection: order ag"
            "rees with the scan. The fragment ne peutieJUe is an OCR error, no"
            "t corrected."
        ),
        93: (
            "Chapter IV opens with European agriculture and purchases of land:"
            " title and paragraphs are in order. Colonial claims are source as"
            "sertions."
        ),
        121: (
            "Land speculation and small ownership: the OCR follows the single-"
            "column paragraphs and change to the small proprietor discussion."
        ),
        151: (
            "Debt, usury and jurisdiction: the opening continuation and subseq"
            "uent paragraphs match the scan; no column interleaving."
        ),
        180: (
            "Salt monopoly and special prices for fish/olive salting: readable"
            " paragraph progression; a few corrupted glyphs and residual broke"
            "n words remain."
        ),
        211: (
            "Bizerte versus Malta and a proposed mixed military/commercial por"
            "t: order is coherent; this page has conspicuous character errors "
            "near the lower half, but the argument remains readable."
        ),
        240: (
            "Tax farming and officials: the scan and OCR preserve paragraph or"
            "der. Running title is badly recognized; body prose has occasional"
            " character errors."
        ),
        271: (
            "Financial reforms, emission bank, currency and usury: both closin"
            "g prose blocks appear in order; OCR retains errors such as pot-v."
            " No spelling correction applied."
        ),
    },
    "brieux": {
        11: (
            "Opening uncle/nephew dialogue under the Les Berbères section: dia"
            "logue turns are in the same order as the scan; folio is serialize"
            "d before the body."
        ),
        23: (
            "Cultivable land, property and the uncle requesting attention: par"
            "agraphs and final dialogue turn agree with the scan."
        ),
        34: (
            "Roman empire, Arab arrival and Berber displacement: single-column"
            " text is readable and ordered. Historical/racial generalizations "
            "belong to the author."
        ),
        48: (
            "Kahena narrative and battle: paragraphs match the scan; misen is "
            "a retained OCR word-spacing defect, not a reading-order failure."
        ),
        59: (
            "Artillery history and cited manuscript: quoted passages follow th"
            "e printed sequence; source historical claims have not been indepe"
            "ndently validated."
        ),
        71: (
            "Carthage letter and postscript on Virgil: the letter, P.S. and in"
            "set quotation remain in sequence."
        ),
        82: (
            "Roman water supply, aqueducts and five methods: prose, numbered l"
            "ist and Barrages subsection appear in order."
        ),
        94: (
            "Kairouan, Kasbah and the French troops in October 1881: narrative"
            " and dialogue order agree with the scan."
        ),
        107: (
            "Tozeur irrigation and the cadous measure: continuous prose is rea"
            "dable. Bottom folio/signature is serialized near the top; body or"
            "der is unaffected."
        ),
        117: (
            "Conclusion urging French settlement: paragraphs and FIN agree wit"
            "h the scan. Final line contains residual OCR noise and colonial e"
            "xhortation is not endorsed."
        ),
    },
    "viollis": {
        17: (
            "Introduction on the late-1938 Italian claims: title and single-co"
            "lumn paragraphs match the scan; bottom folio appears first in ALT"
            "O serialization."
        ),
        40: (
            "Historical account of concessions, the 1881 intervention and Bard"
            "o treaty: readable chronological paragraphs in the printed order."
        ),
        62: (
            "Kastally interview on officials, caïds and cheikhs: narrative and"
            " quoted responses follow the scan; occasional letter errors remai"
            "n."
        ),
        83: (
            "Military tribunal chapter opening and Chedly Rhaïm arrest: prose "
            "follows the scan with chapter block and paragraphs in order."
        ),
        105: (
            "Italian population figures and conventions: quoted statistics and"
            " diplomatic history are ordered; OCR drops a letter in furent-ell"
            "e."
        ),
        127: (
            "Radio-Bari propaganda and a café listener scene: paragraph order "
            "and footnote placement are recognizable; footnote marker is imper"
            "fect."
        ),
        149: (
            "Colons, profit and obligations to Tunisians: short opening quotat"
            "ion then critical questions follow the printed sequence."
        ),
        170: (
            "Tâcheron subcontractors and wages: quoted account, separator and "
            "next-day incident remain in order."
        ),
        192: (
            "Metlaoui hospital and workers’ settlements: narrative paragraphs "
            "agree with the scan; the contrast between hospital and housing re"
            "mains readable."
        ),
        214: (
            "Final discussion of Matéri, Guiga, Sfar and Bourguiba: closing pa"
            "ragraphs, date and FIN are readable in order."
        ),
    },
}
REASONS = {
    "édition": "Publisher advertisement refers to an edition; the break splits a single noun.",
    "civilisation": "The discussion concerns the spread of civilisation, a single noun.",
    "lesquels": "Relative pronoun referring to date-palm groves; a single word.",
    "largement": "The fisc recovers its costs largement; the break splits the adverb.",
    "produire": "Forest area capable of producing; a split infinitive.",
    "préoccuper": "Se préoccuper des montagnes: a single infinitive.",
    "destinées": "Cotonnades destinées à confectionner les vêtements: a split participle.",
    "agricoles": "Ouvriers agricoles: a split adjective.",
    "débordements": "Medjerdah flooding: a split noun.",
    "termine": "The chamber of commerce termine its observation; a split verb.",
    "cinquante": "The break cin/quante is within one number word, unlike a compound-number hyphen.",
    "altérations": "Alterations of coins: a single noun.",
    "exclusivement": "Reserved exclusively to the monopoly: a split adverb.",
    "dépensées": "Sommes dépensées: a split participle.",
    "améliorations": "Requested improvements to maritime operations: a split noun.",
    "industrielle": "Situation agricole, industrielle et commerciale: a split adjective.",
    "cultures": "Cultures maraîchères: a split noun.",
    "remplir": "State undertaking to remplir les charges: a split infinitive.",
    "multiplier": "Réformes qu’il serait aisé de multiplier: a split infinitive.",
    "celui-là": "Demonstrative compound retains its lexical hyphen.",
    "eux-mêmes": "Reflexive compound retains its lexical hyphen.",
    "au-dessous": "Spatial compound retains its lexical hyphen.",
    "articlc": (
        "The break is within article, but the OCR has a final c instead of"
        " e; the join preserves that error and makes no spelling correctio"
        "n."
    ),
}
NUMBER = re.compile(
    r"(?:vingt|trente|quarante|cinquante|soixante|quatre|dix|cent|deux|trois|cinq|six|sept|huit|neuf)-"
)


def write_new(path, value):
    if path.exists():
        raise ValueError(f"Preserve existing evidence: {path}")
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def main():
    for name in NOTES:
        folder = Path(f"data/processed/full/{name}")
        corpus = folder / "corpus.jsonl"
        rows = [json.loads(line) for line in corpus.read_text().splitlines()]
        ark = rows[0]["document_ark"]
        digest = hashlib.sha256(corpus.read_bytes()).hexdigest()
        annotations = json.loads(Path(f"reports/{name}_full_classification_v2.json").read_text())
        scans = json.loads(Path(f"reports/{name}_full_scan_provenance_v2.json").read_text())
        material = json.loads(Path(f".cache/phase1br/{name}_full_material_dec4.json").read_text())
        numbers = deterministic_sample(
            [p["physical_page"] for p in annotations["pages"] if p["ocr_usable"]]
        )
        assert numbers == list(NOTES[name])
        examples = []
        selected = material["deterministic_hyphen_sample"]
        supplements = [
            h for h in material["hyphen_candidates"] if NUMBER.match(h["raw"]) and h not in selected
        ]
        for h in selected + supplements:
            number_error = bool(NUMBER.match(h["raw"])) and "-" not in h["cleaned"]
            lexical_error = h["cleaned"] == "salairerecord"
            incorrect = number_error or lexical_error
            result = clean_text(h["raw"])[0]
            assert result == h["cleaned"]
            reason = (
                (
                    "This is a French compound number in the stated amount/quantity. R"
                    "emoving the lexical hyphen concatenates its components incorrectl"
                    "y; the original OCR remains preserved."
                )
                if number_error
                else (
                    "Salaire-record is a hyphenated noun compound in the wage comparis"
                    "on; salairerecord is an incorrect concatenation."
                )
                if lexical_error
                else REASONS.get(
                    result,
                    (
                        f"In the recorded context, {result} is one ordinary inflected word "
                        "split at the line boundary; joining preserves the sentence meaning."
                    ),
                )
            )
            examples.append(
                {
                    **h,
                    "cleaned": result,
                    "classification": "apparently_incorrect" if incorrect else "clearly_correct",
                    "reason": reason,
                    "error_pattern": "compound_number_hyphen_deleted"
                    if number_error
                    else "lexical_compound_hyphen_deleted"
                    if lexical_error
                    else None,
                    "sample_kind": "deterministic_20"
                    if h in selected
                    else "targeted_compound_number_followup",
                }
            )
        # Repeated compound-number failures in Lanessan establish a reproducible
        # pipeline defect. Viollis exhibits it too, plus a noun-compound failure.
        systematic = name in {"lanessan", "viollis"}
        review = {
            "ark": ark,
            "policy_version": POLICY_VERSION,
            "corpus_sha256": digest,
            "cleaning_version": CLEANING_VERSION,
            "raw_content_sha256": text_aggregate_sha256(rows, "raw_text"),
            "cleaned_content_sha256": text_aggregate_sha256(rows, "cleaned_text"),
            "reviewed_on": "2026-12-04",
            "prose_checks": [
                {
                    "physical_page": n,
                    "readable": True,
                    "reading_order_ok": True,
                    "notes": NOTES[name][n],
                    "scan": scans["pages"][str(n)],
                    "comparison_scope": (
                        "Individual cached 256-pixel scan, layout and readable passages co"
                        "mpared with ALTO; not a character-level accuracy measurement."
                    ),
                }
                for n in numbers
            ],
            "hyphenation": {
                "cleaning_version": CLEANING_VERSION,
                "systematic_false_joining": systematic,
                "notes": (
                    "Twenty deterministic applied joins reviewed. Targeted review of n"
                    "umber compounds added where present. Failures are retained and bl"
                    "ock corpus locking; no individual words or archival bytes were ch"
                    "anged."
                )
                if systematic
                else (
                    "Twenty deterministic applied joins reviewed, including preserved "
                    "demonstrative, reflexive and spatial compounds. No systematic fal"
                    "se joining observed in this document’s reviewed evidence; this is"
                    " not a guarantee of zero errors."
                ),
                "examples": examples,
            },
            "systematic_unreadable_prose": False,
            "reading_order_pass": True,
            "hyphenation_pass": not systematic,
        }
        write_new(Path(f"reports/{name}_full_review_v2.json"), review)
        definitions = (
            [("running-title", "LA TUNISIE", [6, 8])]
            if name == "lanessan"
            else [
                ("running-title", "Tunisie", [34, 48]),
                ("running-arabes", "Les Arabes", [49, 59]),
            ]
            if name == "brieux"
            else [("running-title", "NOTRE TUNISIE", [40, 62])]
        )
        rules = []
        for identifier, text, pages in definitions:
            rules.append(
                {
                    "id": f"{name}-{identifier}",
                    "kind": "exact_text",
                    "text": text,
                    "position": "top",
                    "reviewed_pages": pages,
                    "reason": (
                        "Visually confirmed repeated running head above the prose; exact n"
                        "ormalized boundary match only. The full-document frequency thresh"
                        "old must also be satisfied."
                    ),
                    "scan_evidence": [scans["pages"][str(n)] for n in pages],
                    "approved": True,
                }
            )
        if name != "lanessan":
            pages = [34, 48] if name == "brieux" else [40, 62]
            rules.append(
                {
                    "id": f"{name}-matching-folio",
                    "kind": "page_number",
                    "position": "top",
                    "reviewed_pages": pages,
                    "reason": (
                        "Printed bottom folios are serialized before the body in ALTO on t"
                        "hese reviewed pages. Remove only an isolated number matching the "
                        "authoritative printed label in the first three nonempty OCR lines"
                        "; never a body number."
                    ),
                    "scan_evidence": [scans["pages"][str(n)] for n in pages],
                    "approved": True,
                }
            )
        approvals = {
            "ark": ark,
            "corpus_sha256": digest,
            "reviewed_on": "2026-12-04",
            "rules": rules,
            "limitations": (
                "Only frequent visually approved exact running heads and matching "
                "folios are eligible. Chapter headings below the threshold and OCR"
                "-damaged variants remain. These approvals do not certify the clea"
                "ning pipeline."
            ),
        }
        write_new(Path(f"reports/{name}_full_header_approvals_v2.json"), approvals)
        included, excluded, stats = create_index_view(rows, annotations, approvals)
        assert len(included) + len(excluded) == len(rows)
        assert hashlib.sha256(corpus.read_bytes()).hexdigest() == digest
        preview = Path(f".cache/phase1br/{name}_index_preflight.json")
        preview.write_text(
            json.dumps({"included": included, "excluded": excluded}, ensure_ascii=False, indent=2)
            + "\n"
        )
        write_new(
            Path(f"reports/{name}_full_index_preflight_v2.json"),
            {
                "ark": ark,
                "corpus_sha256": digest,
                "physical_pages": len(rows),
                "included_count": len(included),
                "excluded_count": len(excluded),
                "partition_pass": True,
                "archival_bytes_unchanged": True,
                "removal_statistics": stats,
                "status": "structural_preflight_only_not_locked",
                "quality_gate_pass": not systematic,
                "preview_path": str(preview),
                "preview_sha256": hashlib.sha256(preview.read_bytes()).hexdigest(),
            },
        )
        run = json.loads((folder / "run.json").read_text())
        gate = evaluate_pilot_v2(
            corpus, ark, annotations, review, expected_pages=len(rows), failures=run["failures"]
        )
        write_new(Path(f"reports/{name}_full_gate_v2.json"), gate)
        print(name, gate["passed"], gate["gates"], len(included), len(excluded), stats)


if __name__ == "__main__":
    main()
