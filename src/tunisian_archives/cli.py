"""Bounded discovery, page audits, and resumable ALTO corpus ingestion."""

import argparse
import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .corpus import ingest, recommended_documents, seed_checkpoints
from .corpus_lock import lock_corpus, verify_corpus
from .corpus_lock_v2_1 import lock_corpus_v2_1
from .evidence import rebind_evidence
from .gallica import DEFAULT_QUERY, GallicaClient, GallicaError
from .ocr_audit import indicators, sample_pages
from .pilot_validation import evaluate_pilot
from .pilot_validation_v2 import evaluate_pilot_v2
from .scan_review import contact_sheets, fetch_scans
from .storage import atomic_write


def save_yaml(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(value, allow_unicode=True, sort_keys=False), encoding="utf-8")


def audit(
    client: GallicaClient, entry: dict[str, Any], samples: Path, *, alto_only: bool = False
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "ark": entry["ark"],
        "decision": entry.get("decision", "pending"),
        "reason": entry.get("reason", "Needs manual relevance review"),
    }
    try:
        document = client.metadata(entry["ark"])
        orders = client.pagination(document.ark)
        document.page_count = len(orders)
        result["metadata"] = asdict(document)
    except GallicaError as exc:
        result.update(status="blocked", error=str(exc))
        return result
    results = []
    texts = []
    for page in sample_pages(orders):
        row: dict[str, Any] = {"page": page, "errors": {}}
        # Retrieve both representations. ALTO remains the primary raw audit text.
        formats = [("alto", client.alto)]
        if not alto_only:
            formats.append(("plain_text", client.plain_text))
        for kind, fetch in formats:
            try:
                text = fetch(document.ark, page)
                folder = samples / document.ark
                folder.mkdir(parents=True, exist_ok=True)
                path = folder / f"f{page}.{kind}.txt"
                # Preserve only short excerpts in the review artifacts; full response is cached.
                path.write_text(text[:1200], encoding="utf-8")
                row[kind] = {"sample_file": str(path), "excerpt": text[:600]}
                row[f"_{kind}_text"] = text
            except GallicaError as exc:
                row["errors"][kind] = str(exc)
        text = row.pop("_alto_text", row.get("_plain_text_text"))
        row.pop("_plain_text_text", None)
        if text is not None:
            texts.append(text)
            row["indicators"] = indicators([text])
            row["audit_representation"] = "alto" if "alto" in row else "plain_text"
        results.append(row)
    result["pages"] = results
    result["indicators"] = indicators(texts, attempted=len(results))
    result["status"] = (
        "ocr_retrieved"
        if bool(texts) and len(texts) == len(results) and all(t.strip() for t in texts)
        else "partial_or_unavailable"
    )
    # Manual recommendations need a prose/relevance rationale and complete nonempty OCR evidence.
    result["recommendation_valid"] = bool(
        entry.get("decision") == "recommend"
        and entry.get("reason")
        and result["status"] == "ocr_retrieved"
        and document.publication_year is not None
        and 1881 <= document.publication_year <= 1939
    )
    return result


def write_report(results: list[dict[str, Any]], path: Path) -> None:
    lines = [
        "# Corpus feasibility — live audit",
        "",
        f"Generated {datetime.now(UTC).isoformat()}.",
        "",
        "Catalogued by BnF does not mean digitized with usable OCR. "
        "Only successful page retrieval supplies OCR evidence.",
        "",
        "Indicators describe raw text, not transcription accuracy. "
        "Manual inspection must assess prose, historical relevance, reading order, "
        "names, accents, tables, and colonial framing. No definitive OCR score is computed.",
        "",
    ]
    for result in results:
        lines.extend(
            [
                f"## {result['ark']}",
                "",
                "```json",
                json.dumps(result, ensure_ascii=False, indent=2),
                "```",
                "",
            ]
        )
    recommended = [r["ark"] for r in results if r.get("recommendation_valid")]
    lines += [
        "## Decision and uncertainty",
        "",
        f"Validated editorial recommendations: {', '.join(recommended) or 'none'}.",
        "",
        "Proceed to corpus preparation only after three sources have complete beginning/"
        "middle/end evidence and documented relevance and prose suitability. "
        "Check per-record rights and current Gallica reuse terms before redistribution. "
        "A public-domain catalogue label alone does not establish all reuse conditions. "
        "Missing rights, authors, or dates remain unknown; API errors are not blank pages.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".cache/gallica"))
    parser.add_argument("--offline", action="store_true", help="Use only cached responses")
    sub = parser.add_subparsers(dest="command", required=True)
    discover = sub.add_parser("discover", help="Bounded SRU search; no OCR downloads")
    discover.add_argument("--query", default=DEFAULT_QUERY)
    discover.add_argument("--limit", type=int, default=15)
    discover.add_argument("--output", type=Path, default=Path("data/candidates.yaml"))
    audit_parser = sub.add_parser("audit", help="Audit screened candidates on three physical pages")
    audit_parser.add_argument("--manifest", type=Path, default=Path("data/candidates.yaml"))
    audit_parser.add_argument("--samples", type=Path, default=Path("data/samples"))
    audit_parser.add_argument("--report", type=Path, default=Path("reports/live_audit.md"))
    audit_parser.add_argument("--alto-only", action="store_true", help="Skip plain-text endpoint")
    ingest_parser = sub.add_parser("ingest", help="Sequential resumable ALTO ingestion")
    ingest_parser.add_argument("--manifest", type=Path, default=Path("data/candidates.yaml"))
    ingest_parser.add_argument("--ark")
    ingest_parser.add_argument("--all-recommended", action="store_true")
    ingest_parser.add_argument("--start-page", type=int, default=1)
    ingest_parser.add_argument("--end-page", type=int)
    ingest_parser.add_argument("--max-pages", type=int)
    ingest_parser.add_argument("--output", type=Path, required=True, help="Output directory")
    ingest_parser.add_argument("--report", type=Path)
    ingest_parser.add_argument(
        "--seed-from", type=Path, help="Copy checkpoints without changing source"
    )
    gate_parser = sub.add_parser(
        "validate-pilot", help="Evaluate a content-bound manual pilot gate"
    )
    gate_parser.add_argument("--ark", required=True)
    gate_parser.add_argument("--corpus", type=Path, required=True)
    gate_parser.add_argument("--review", type=Path, required=True)
    gate_parser.add_argument("--output", type=Path, required=True)
    v2 = sub.add_parser("validate-pilot-v2", help="Scan-confirmed prose policy, preserving v1")
    v2.add_argument("--ark", required=True)
    v2.add_argument("--corpus", type=Path, required=True)
    v2.add_argument("--annotations", type=Path, required=True)
    v2.add_argument("--review", type=Path, required=True)
    v2.add_argument("--run", type=Path, required=True)
    v2.add_argument("--output", type=Path, required=True)
    scans = sub.add_parser(
        "review-scans", help="Cache bounded IIIF scans, optionally make contact sheets"
    )
    scans.add_argument("--ark", required=True)
    scans.add_argument("--start-page", type=int, default=1)
    scans.add_argument("--end-page", type=int, required=True)
    scans.add_argument("--output", type=Path, required=True)
    scans.add_argument("--contacts", type=Path)
    for verb in ["lock-corpus", "verify-corpus", "lock-corpus-v2-1", "verify-corpus-v2-1"]:
        command = sub.add_parser(verb)
        command.add_argument("--plan", type=Path, required=True)
        command.add_argument("--manifest", type=Path, default=Path("data/corpus_manifest.yaml"))
    rebind = sub.add_parser(
        "rebind-evidence", help="Reuse review only for identical raw/cleaned text"
    )
    rebind.add_argument("--source", type=Path, required=True)
    rebind.add_argument("--reference", type=Path, required=True)
    rebind.add_argument("--corpus", type=Path, required=True)
    rebind.add_argument("--output", type=Path, required=True)
    build = sub.add_parser("build-chunks", help="Derive deterministic page-contained chunks")
    build.add_argument("--manifest", type=Path, default=Path("data/corpus_manifest.yaml"))
    build.add_argument("--output", type=Path, default=Path("data/processed/phase2a"))
    for verb in ["search", "evaluate", "serve"]:
        command = sub.add_parser(verb)
        command.add_argument("--manifest", type=Path, default=Path("data/corpus_manifest.yaml"))
        command.add_argument("--chunks", type=Path, default=Path("data/processed/phase2a"))
        if verb == "search":
            command.add_argument("--query", required=True)
            command.add_argument("--limit", type=int, default=5)
            command.add_argument("--json", action="store_true")
        elif verb == "evaluate":
            command.add_argument(
                "--questions", type=Path, default=Path("data/evaluation/questions_v1.json")
            )
            command.add_argument(
                "--output", type=Path, default=Path("reports/retrieval_evaluation_v1.json")
            )
        else:
            command.add_argument("--host", default="127.0.0.1")
            command.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    try:
        if args.command == "build-chunks":
            from .chunking import build_chunks

            print(
                json.dumps(build_chunks(args.manifest, args.output), ensure_ascii=False, indent=2)
            )
            return 0
        if args.command in {"search", "evaluate", "serve"}:
            from .bm25 import BM25
            from .chunking import load_chunks

            rows, metadata = load_chunks(args.chunks, args.manifest)
            engine = BM25(rows, metadata)
            if args.command == "serve":
                if (
                    args.host not in {"127.0.0.1", "localhost", "::1"}
                    or not 1 <= args.port <= 65535
                ):
                    raise ValueError("Serve requires a loopback host and a valid port")
                try:
                    import uvicorn

                    from .webapp import create_app
                except ImportError as exc:
                    raise ValueError("Install requirements-phase2.txt before serving") from exc
                uvicorn.run(create_app(engine), host=args.host, port=args.port)
            elif args.command == "evaluate":
                from .evaluation import evaluate

                result = evaluate(engine, args.questions, args.manifest)
                atomic_write(
                    args.output, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
                )
                print(
                    json.dumps(
                        {"overall": result["overall"], "by_language": result["by_language"]},
                        indent=2,
                    )
                )
            else:
                if not args.query.strip() or len(args.query) > 500 or not 1 <= args.limit <= 50:
                    raise ValueError("Query must have 1–500 characters; limit must be 1–50")
                hits = engine.search(args.query, args.limit)
                if args.json:
                    print(json.dumps(hits, ensure_ascii=False, indent=2))
                else:
                    print(f"BM25 · {len(hits)} result(s) · no generated answers")
                    for hit in hits:
                        print(
                            f"\n{hit['rank']}. {hit['title']} ({hit['publication_year']}) "
                            f"· score {hit['score']:.3f}"
                        )
                        print(
                            f"Physical page {hit['physical_page']} "
                            f"· printed {hit['printed_page_label']} · {hit['chunk_id']}"
                        )
                        print(hit["excerpt"])
                        print(hit["source_url"])
                        if hit["warning_flags"]:
                            print("OCR/source flags: " + ", ".join(hit["warning_flags"]))
            return 0
        if args.command == "rebind-evidence":
            rebind_evidence(args.source, args.reference, args.corpus, args.output)
            print(f"Wrote new bound evidence: {args.output}; original preserved")
            return 0
        if args.command in {"lock-corpus-v2-1", "verify-corpus-v2-1"}:
            if args.command == "lock-corpus-v2-1":
                locked = lock_corpus_v2_1(args.plan, args.manifest, cache=args.cache)
                summary = {
                    k: locked[k]
                    for k in [
                        "status",
                        "total_physical_pages",
                        "total_indexable_prose_pages",
                        "archival_corpus_sha256",
                        "retrieval_view_sha256",
                    ]
                }
            else:
                from .phase1_compat import verify_historical_corpus

                summary = verify_historical_corpus(args.plan, args.manifest, cache=args.cache)
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        if args.command in {"lock-corpus", "verify-corpus"}:
            if args.command == "lock-corpus":
                manifest = lock_corpus(args.plan, args.manifest, cache=args.cache)
                result = {
                    key: manifest[key]
                    for key in [
                        "status",
                        "total_physical_pages",
                        "total_indexable_prose_pages",
                        "archival_corpus_sha256",
                        "retrieval_view_sha256",
                    ]
                }
            else:
                result = verify_corpus(args.plan, args.manifest)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "review-scans":
            if args.start_page < 1 or args.end_page < args.start_page:
                raise GallicaError("Invalid scan bounds")
            with GallicaClient(args.cache, offline=args.offline) as client:
                scans_result = fetch_scans(
                    client, args.ark, list(range(args.start_page, args.end_page + 1)), args.output
                )
            if args.contacts:
                for sheet in contact_sheets(args.output, args.contacts):
                    print(sheet)
            return 2 if scans_result["failures"] else 0
        if args.command == "validate-pilot-v2":
            result = evaluate_pilot_v2(
                args.corpus,
                args.ark,
                json.loads(args.annotations.read_text()),
                json.loads(args.review.read_text()),
                failures=json.loads(args.run.read_text())["failures"],
            )
            atomic_write(
                args.output, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["passed"] else 2
        if args.command == "validate-pilot":
            review = json.loads(args.review.read_text(encoding="utf-8"))
            result = evaluate_pilot(args.corpus, args.ark, review)
            atomic_write(
                args.output,
                (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
            )
            print(
                f"Pilot gate: {result['status']}; {result['successful_pages']}/"
                f"{result['expected_pages']} pages saved; at most "
                f"{result['maximum_possible_nonempty_nonshort_pages']}/"
                f"{result['expected_pages']} nonempty/nonshort pages possible"
            )
            return 0 if result["passed"] else 2
        if args.command == "ingest":
            selected = recommended_documents(
                args.manifest, args.ark, args.all_recommended, args.end_page, args.max_pages
            )
            if args.seed_from:
                copied = seed_checkpoints(args.seed_from, args.output, selected)
                print(f"Seeded {copied} checkpoint copies; source remains unchanged")
            with GallicaClient(args.cache, offline=args.offline) as client:
                run = ingest(
                    client,
                    selected,
                    args.output,
                    args.report or args.output / "inspection.md",
                    start_page=args.start_page,
                    end_page=args.end_page,
                    max_pages=args.max_pages,
                )
            print(
                f"Ingestion: {run['retrieved']} retrieved, {run['resumed']} resumed, "
                f"{len(run['failures'])} failed"
            )
            return 130 if run["interrupted"] else 2 if run["failures"] else 0
        with GallicaClient(args.cache, offline=args.offline) as client:
            if args.command == "discover":
                if args.output.exists():
                    raise GallicaError(
                        "Output exists; choose a fresh --output to preserve review work"
                    )
                documents = client.discover(args.query, args.limit)
                save_yaml(
                    args.output,
                    {
                        "query": args.query,
                        "retrieved_at": datetime.now(UTC).isoformat(),
                        "candidates": [
                            dict(
                                asdict(doc),
                                decision="pending",
                                reason="Needs manual relevance and prose review",
                            )
                            for doc in documents
                        ],
                    },
                )
                print(f"Saved {len(documents)} unvalidated search records to {args.output}")
                return 0
            manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
            entries = manifest.get("candidates", [])
            if not entries:
                raise GallicaError("No verified candidate ARKs; run discover first")
            if len(entries) > 20:
                raise GallicaError("Limit the audit manifest to at most 20 candidates")
            results = []
            for entry in entries:
                if entry.get("decision") == "reject":
                    results.append(dict(entry, status="rejected_without_download"))
                else:
                    results.append(audit(client, entry, args.samples, alto_only=args.alto_only))
            write_report(results, args.report)
            args.report.with_suffix(".json").write_text(
                json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"Wrote {args.report}")
            return (
                0
                if all(
                    r.get("status") in {"ocr_retrieved", "rejected_without_download"}
                    for r in results
                )
                else 2
            )
    except (GallicaError, OSError, yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        print(f"Unable to complete {args.command}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
