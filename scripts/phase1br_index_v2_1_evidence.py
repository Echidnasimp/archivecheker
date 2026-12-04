"""Encode the completed v2.1 manual decision review; preserve all historical evidence."""

import hashlib
import json
from pathlib import Path

import yaml

from tunisian_archives.index_normalization import INDEX_NORMALIZATION_VERSION, policy_metadata
from tunisian_archives.index_quality import (
    INDEX_POLICY_VERSION,
    decisions_for_pages,
    decisions_hash,
    evaluate_index_quality,
    required_review_ids,
)
from tunisian_archives.pilot_validation_v2 import deterministic_sample

# These content hashes/counts were recorded after actually reading every retained
# occurrence with its context, and all 20 deterministic decisions per document.
REVIEWED = {
    "lanessan": ("9fb04c188b67a13b2067f3549ee0bbb59e8e5480cc7c25ffd129e3dd9157a373", 233),
    "brieux": ("fe87571eadb179d4cb92d1d0000d4136f3f39d5caefc6ed806349d37e5d74dd1", 40),
    "viollis": ("75532b2d29579527dab5771f87a1dd72d5a605985dd0b5601adbe3f13591bed3", 211),
}
SAMPLE_RESULTS = {
    "lanessan": [
        "Bibliothèque",
        "changement",
        "avantageuse",
        "fourragères",
        "population",
        "pâturage",
        "distinction",
        "tellement",
        "chemin",
        "compagnies",
        "l'indigène",
        "crédit",
        "perception",
        "fabrication",
        "chevaux",
        "réaliserait",
        "nécessaires",
        "tunisiennes",
        "pendant",
        "multiplier",
    ],
    "brieux": [
        "maintenant",
        "sup-portés",
        "quotidienne",
        "Moyen-Âge",
        "recommanda",
        "précédemment",
        "Doumia-bent-Nifak",
        "dis-persèrent",
        "conséquences",
        "l'antiquité",
        "invraisemblable",
        "Saint-Louis",
        "Khanguet-el-Oguef",
        "rencontre",
        "peut-être",
        "quiconque",
        "quelques-uns",
        "propriétaires",
        "con-struirent",
        "PAYSAGES-I",
    ],
    "viollis": [
        "d'adaptation",
        "co-hue",
        "développèrent",
        "revenus",
        "impitoyablement",
        "douloureux",
        "in-fraction",
        "gouverne-mental",
        "J'inter-romps",
        "gouvernements",
        "puissants",
        "Candide",
        "quelques-unes",
        "administration",
        "défricher",
        "travaux",
        "met-tait",
        "stabilité",
        "tunisienne",
        "racisme",
    ],
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_new(path, value):
    if path.exists():
        raise ValueError(f"Preserve evidence: {path} already exists")
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def main():
    baseline = json.loads(Path(".cache/phase1br/preservation_before_v2_1.json").read_text())
    assert all(digest(path) == reference for path, reference in baseline.items())
    historical_plan = yaml.safe_load(Path("data/corpus_plan_v2.yaml").read_text())
    plan = {
        "policy_version": INDEX_POLICY_VERSION,
        "normalization": policy_metadata(),
        "dependency_lock_sha256": digest("uv.lock"),
        "bundle": "data/processed/full/locked_v2_1",
        "note": "Index-only derivation; every archival record and historical review is immutable.",
        "documents": [],
    }
    for spec in historical_plan["documents"]:
        name = spec["output"].rsplit("/", 1)[-1]
        corpus = Path(spec["output"]) / "corpus.jsonl"
        rows = [json.loads(line) for line in corpus.read_text().splitlines()]
        old_review = json.loads(Path(spec["review"]).read_text())
        decisions = decisions_for_pages(rows)
        wanted_hash, retained_count = REVIEWED[name]
        assert decisions_hash(decisions) == wanted_hash
        assert sum(d["category"] != "join" for d in decisions) == retained_count
        sample = deterministic_sample(list(range(len(decisions))), 20)
        assert [decisions[i]["result"] for i in sample] == SAMPLE_RESULTS[name]
        paths = {
            "corpus": str(corpus),
            "annotations": spec["annotations"],
            "historical_review": spec["review"],
            "approvals": spec["approvals"],
            "scan_decisions": f"reports/{name}_full_scan_decisions_v2.json",
            "scan_provenance": f"reports/{name}_full_scan_provenance_v2.json",
            "historical_gate": f"reports/{name}_full_gate_v2.json",
            "run": f"{spec['output']}/run.json",
            "first_complete_run": f"{spec['output']}/first_complete_run.json",
        }
        reused = {p: digest(p) for p in paths.values()}
        known = {
            (e["physical_page"], e["raw"])
            for e in old_review["hyphenation"]["examples"]
            if e["classification"] == "apparently_incorrect"
        }
        required = required_review_ids(decisions)
        checks = []
        for d in decisions:
            if d["decision_id"] not in required:
                continue
            compound = (
                d["category"] == "preserve_grammar"
                or (d["physical_page"], d["source_text"]) in known
            )
            verdict = (
                "correct_join"
                if d["category"] == "join"
                else ("correct_compound" if compound else "retain_flagged")
            )
            note = f"Reviewed f{d['physical_page']} in the recorded context: {d['result']}. " + (
                "A single word/continuation joins correctly without changing its letters."
                if verdict == "correct_join"
                else "Required grammatical or known lexical compound hyphen is preserved."
                if verdict == "correct_compound"
                else "Retain the source hyphen and flag this occurrence. This can leave a "
                "split ordinary word, a proper name, layout noise or an OCR-corrupted "
                "fragment; it is not a spelling/compound certification. No manual replacement."
            )
            checks.append(
                {
                    **d,
                    "reviewed": True,
                    "verdict": verdict,
                    "false_concatenation": False,
                    "notes": note,
                    "deterministic_sample": d["decision_id"]
                    in {decisions[i]["decision_id"] for i in sample},
                }
            )
        review = {
            "ark": spec["ark"],
            "policy_version": INDEX_POLICY_VERSION,
            "corpus_sha256": digest(corpus),
            "archival_cleaning_version": "1br.3",
            "index_normalization_version": INDEX_NORMALIZATION_VERSION,
            "normalization_policy": policy_metadata(),
            "decisions_sha256": wanted_hash,
            "reused_input_sha256": reused,
            "decision_checks": checks,
            "false_concatenation_observed": False,
            "review_scope": (
                "Manual reading of every preserved/unresolved occurrence and its OCR context, "
                "plus the 20 deterministic decisions. Existing scan/prose/header reviews reused "
                "only with exact input hashes. No ingestion or complete scan review repeated."
            ),
            "review_limitations": (
                "No false concatenation observed in the required review scope; not proof of "
                "zero errors across all joins. Retained fragments remain flagged, including "
                "wordfreq multi-token false preferences such as sur-tout and par-fois."
            ),
        }
        review_path = Path(f"reports/{name}_full_index_review_v2_1.json")
        gate = evaluate_index_quality(
            corpus,
            json.loads(Path(spec["annotations"]).read_text()),
            old_review,
            review,
            failures=json.loads(Path(paths["run"]).read_text())["failures"],
        )
        save_new(review_path, review)
        save_new(Path(f"reports/{name}_full_gate_v2_1.json"), gate)
        plan["documents"].append(
            {
                "name": name,
                "ark": spec["ark"],
                "corpus_id": spec["corpus_id"],
                **paths,
                "index_review": str(review_path),
                "input_sha256": {**reused, str(review_path): digest(review_path)},
                "perspective_source_type": spec["perspective_source_type"],
                "limitations": spec["limitations"],
            }
        )
        print(
            name,
            "PASS" if gate["passed"] else "FAIL",
            gate["decision_counts"],
            "reviewed",
            gate["reviewed_decisions"],
            "unreviewed unresolved",
            gate["unreviewed_unresolved"],
        )
    plan_path = Path("data/corpus_plan_v2_1.yaml")
    if plan_path.exists():
        raise ValueError("Preserve existing v2.1 plan")
    plan_path.write_text(yaml.safe_dump(plan, allow_unicode=True, sort_keys=False))


if __name__ == "__main__":
    main()
