"""Source-bound draft judgments and page-deduplicated lexical retrieval metrics."""

from __future__ import annotations

import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from time import perf_counter
from typing import Any

from .bm25 import BM25
from .chunking import DEFAULT_MANIFEST, load_retrieval, sha256
from .corpus import Page


def metrics(ranked: list[str], relevant: set[str]) -> dict[str, float]:
    if not relevant:
        raise ValueError("Relevance judgments must not be empty")
    unique = list(dict.fromkeys(ranked))
    result = {f"recall@{k}": len(set(unique[:k]) & relevant) / len(relevant) for k in [1, 5, 10]}
    result["mrr"] = next((1 / i for i, key in enumerate(unique, 1) if key in relevant), 0.0)
    dcg = sum(1 / math.log2(i + 2) for i, key in enumerate(unique[:10]) if key in relevant)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(10, len(relevant))))
    return {**result, "ndcg@10": dcg / ideal, "zero_result_rate": float(not unique)}


def validate_questions(dataset: dict[str, Any], manifest_path: Path = DEFAULT_MANIFEST) -> None:
    _, pages, _ = load_retrieval(manifest_path)
    if dataset["manifest_sha256"] != sha256(manifest_path.read_bytes()):
        raise ValueError("Draft evaluation manifest mismatch")
    by_page = {(p["document_ark"], p["physical_page"]): p for p in pages}
    ids = set()
    if not dataset["questions"]:
        raise ValueError("Empty evaluation set")
    for q in dataset["questions"]:
        if (
            q["question_id"] in ids
            or not q["query"].strip()
            or not q["rationale"]
            or q["language"] not in {"fr", "en", "ar"}
        ):
            raise ValueError("Invalid draft question identity/language")
        ids.add(q["question_id"])
        p = by_page[(q["document_ark"], q["physical_page"])]
        if not (0 <= q["support_char_start"] < q["support_char_end"] <= len(p["index_text"])) or q[
            "source_page_text_sha256"
        ] != sha256(p["index_text"].encode()):
            raise ValueError("Draft support offsets/hash mismatch")
        if (
            not q["supporting_excerpt"]
            or q["supporting_excerpt"]
            != p["index_text"][q["support_char_start"] : q["support_char_end"]]
            or any(q[k] != p[k] for k in ["title", "authors", "publication_year", "source_url"])
            or q["review_status"] != "pending_owner_review"
        ):
            raise ValueError("Draft evidence/citation is not bound to exact source text")
        if q["relevant_pages"] != [f"{p['document_ark']}/f{p['physical_page']}"]:
            raise ValueError("Draft relevance page differs from supporting source")


def evaluate(
    index: BM25, dataset_path: Path, manifest_path: Path = DEFAULT_MANIFEST
) -> dict[str, Any]:
    dataset = json.loads(dataset_path.read_text())
    validate_questions(dataset, manifest_path)
    if index.metadata.get("manifest_sha256") != dataset["manifest_sha256"]:
        raise ValueError("Search index/evaluation manifest mismatch")
    results = []
    for q in dataset["questions"]:
        start = perf_counter()
        hits = index.search(q["query"], len(index.chunks))
        ranked = list(dict.fromkeys(f"{h['document_ark']}/f{h['physical_page']}" for h in hits))
        latency_ms = (perf_counter() - start) * 1000
        results.append(
            {
                "question_id": q["question_id"],
                "language": q["language"],
                **metrics(ranked, set(q["relevant_pages"])),
                "latency_ms": latency_ms,
                "top_ten_pages": ranked[:10],
            }
        )

    def aggregate(rows: list[Page]) -> dict[str, Any]:
        values = {
            key: statistics.mean(r[key] for r in rows)
            for key in ["recall@1", "recall@5", "recall@10", "mrr", "ndcg@10", "zero_result_rate"]
        }
        times = sorted(r["latency_ms"] for r in rows)
        return {
            "questions": len(rows),
            **values,
            "latency_ms_mean": statistics.mean(times),
            "latency_ms_p50": statistics.median(times),
            "latency_ms_p95": times[math.ceil(0.95 * len(times)) - 1],
        }

    grouped: dict[str, list[Page]] = defaultdict(list)
    for r in results:
        grouped[r["language"]].append(r)
    return {
        "status": "AI-assisted draft; pending owner review; not a human-validated benchmark",
        "judgment_unit": (
            "Unique document/physical page; deduplicated chunk hits before ranking metrics"
        ),
        "relevance_scope": (
            "One supported positive page per question; other potentially relevant pages unjudged"
        ),
        "latency_scope": (
            "Full in-memory ranking plus excerpts and page deduplication, excludes startup/HTTP"
        ),
        "manifest_sha256": dataset["manifest_sha256"],
        "dataset_sha256": sha256(dataset_path.read_bytes()),
        "chunks_sha256": index.metadata["chunks_sha256"],
        "overall": aggregate(results),
        "by_language": {k: aggregate(v) for k, v in sorted(grouped.items())},
        "per_question": results,
    }
