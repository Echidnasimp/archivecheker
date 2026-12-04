# Phase 2A — local BM25 retrieval baseline

The local search application works at **http://127.0.0.1:8000** after running the serve
command below. The real server, search UI, JSON API, stylesheet and health endpoint were
smoke-tested locally; **the server is stopped at task completion**. This is ranked source
retrieval, not generated historical answers. There is no LLM, dense embedding service,
pgvector, Docker, paid API, translation layer or Phase 2B work.

## Immutable inputs and deterministic artifacts

The existing offline Phase 1 verifier passed before implementation and again after the
application checks. The manifest SHA-256 is still:

```text
9f9826d8b9ff47f98a5b75aab6127b903db763dec04c93faef8a3c09f8fa557a
```

The chunker selects the unique manifest output whose hash equals
`retrieval_view_sha256`, then resolves it under the manifest's `bundle`. It does not
hard-code the locked export's filename. Its SHA-256 is:

```text
be7c1654e23dfcf0ffb0677d4363306b22d41d901ec706ed889702785cefadeb
```

All new text artifacts derive from that export. Original ingestion, normalization,
classifications, scans, reviews, locked exports and Phase 1 reports remain unchanged.
The preservation receipt checks **3,961 original files**, including the frozen root
pyproject/uv.lock and every pre-existing source module except the CLI, which only gained
new Phase 2A command branches. No source documents were downloaded.

| Document | Indexable physical pages represented | Chunks |
|---|---:|---:|
| Lanessan, 1887 — bpt6k112791m | 258 | 268 |
| Brieux, 1912 — bpt6k6209312q | 87 | 87 |
| Viollis, 1939 — bpt6k4802281g | 197 | 197 |
| **Total** | **542** | **552** |

Chunking version is **2a.chunks1**. It targets 300 whitespace-delimited words, prefers
paragraph boundaries then sentence boundaries in a 250–350-word window, and otherwise
uses a word boundary. Overlap is 30 words within the same physical page only. Complete
short pages and final short remainders remain intact; no chunk crosses a page or document.
There are 349 chunks of 250–350 words and 203 shorter chunks. Actual sizes: minimum 39,
median 265, maximum 349; mean 260.51 words. These shorter chunks are expected because
page containment takes priority over reaching the target. Total words with overlap: 143,799.

Every chunk retains ARK, title, authors, year, physical/printed page, Gallica URL, exact
text, half-open Unicode character offsets and word offsets, text hash, manifest hash,
archival cleaning version **1br.3**, index normalization version **1br.index4**, page
flags and affected normalization warnings. IDs derive from ARK, physical page, offsets,
chunking version and text SHA-256. Loading replays the deterministic derivation to
reject mismatched IDs, text, provenance or warnings.

Warning spans in Phase 1 refer to pre-index source text. The chunker therefore matches
all literal retained-result occurrences against the exact index text; if a result cannot
be located, it explicitly uses a conservative page-level fallback. This can overattribute
repeated fragments rather than silently losing a warning. The mapping scope is recorded.
**232 chunks carry reviewed unresolved-normalization information.** Original text and
accents are preserved for display; no OCR spelling correction occurs during chunking.

Artifacts are local/ignored under `data/processed/phase2a/`:

- `chunks.jsonl` SHA-256: `a3100ef882ba73cf06847984a378b666131b193c20bc2dd6dfa21b205f4f329e`
- `chunks.metadata.json` SHA-256: `02cd1df9e03e24da02df273723921fad30935ab270edc459264da2adb1ed45b3`

The second actual build produced byte-identical JSONL **and metadata**, with no timestamp
fields. Corpus-level tests also rebuild twice in an isolated output directory and prove
all 542 pages and citations are represented. Full chunk text remains ignored by git.

## BM25 baseline

The in-memory index uses Robertson's positive IDF `log(1 + (N-df+0.5)/(df+0.5))`,
`k1=1.5`, and `b=0.75`; repeated query tokens are treated as a set. Tokenization version
**2a.frlex1** casefolds Unicode, folds accents and `œ` for matching, splits apostrophes
and hyphens, removes a small explicit French stopword list and applies light final
plural-s/x folding. This is not a full French morphological analyzer. Original accents
and OCR text stay untouched in excerpts. Ranking is by decreasing score with chunk ID
as the deterministic tie-breaker. Only positive lexical matches are returned.

CLI and HTTP results expose rank, score, chunk ID, author/title/year, precise page
citation, exact chunk, query-oriented excerpt, source URL and OCR/normalization flags.
The UI visibly distinguishes ranked source passages from generated answers and offers
Gallica links and expandable warning/provenance information.

## Draft evaluation and actual results

`data/evaluation/questions_v1.json` contains **30 AI-assisted draft questions pending
owner review**: ten per document, spanning widely separated pages and varied geography,
agriculture, taxation, travel, ancient history, labour, media and political topics.
Distribution: **18 French, 6 English, 6 Arabic**. All supporting excerpts are exact French
index-text slices, with offsets, source-page text hashes, original document metadata,
relevant page IDs, rationale and explicit `pending_owner_review` status. English/Arabic
queries retain French evidence; no translations are used at query time.

Dataset SHA-256:

```text
a17a18e5c657ccb4e09ad185dfa90f9e5947f5fe19dae7f0fbea1e793d78935d
```

The evaluation unit is a **unique document/physical page**. Chunk hits are deduplicated
by first occurrence before Recall@1/5/10, MRR and binary nDCG@10 are computed, so overlap
cannot inflate gains. MRR uses the complete positive-match ranking. Each draft question
has one supported positive page; other potentially relevant pages are unjudged and count
as nonrelevant for these preliminary metrics. This is incomplete relevance annotation,
not a final human-validated benchmark. No labels were changed to improve retrieval scores.

| Language | Questions | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 | Zero-result rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Overall | 30 | 0.4000 | 0.5667 | 0.5667 | 0.4790 | 0.4964 | 0.2333 |
| ar | 6 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 |
| en | 6 | 0.1667 | 0.1667 | 0.1667 | 0.1852 | 0.1667 | 0.1667 |
| fr | 18 | 0.6111 | 0.8889 | 0.8889 | 0.7366 | 0.7718 | 0.0000 |

| Language | Mean query ms | Median ms | P95 ms |
|---|---:|---:|---:|
| Overall | 60.933 | 49.787 | 148.121 |
| ar | 0.071 | 0.043 | 0.166 |
| en | 27.610 | 22.509 | 70.400 |
| fr | 92.328 | 87.813 | 199.105 |

Latency is measured for full in-memory ranking, excerpt creation and page deduplication,
excluding index startup and HTTP; it is not a browser end-to-end measurement. P95 uses
nearest rank. Timings are observational and may change between runs, unlike chunk hashes
and rankings. The small per-language samples are not robust performance estimates.

The English/Arabic weakness is expected for a French lexical index. Shared names or
surface forms can occasionally match English queries; this is **not cross-language
retrieval capability**. Arabic's zero-result rate of 100% is retained as useful baseline
evidence. Human review, broader relevance judgments and an independent held-out query
set remain necessary before making benchmark claims.

## Local web application and smoke evidence

The FastAPI application uses Jinja2 server-rendered templates and ordinary local CSS;
there is no Node/React build. Required routes:

- `GET /` — search form, corpus summary, ranked excerpts, citations and warning badges;
- `GET /api/search?q=...&limit=...` — structured BM25 results;
- `GET /health` — engine parameters, documents, counts and manifest/chunk hashes.

Queries are limited to 500 characters; API queries must contain non-whitespace content,
and limits must be 1–50. Invalid inputs return 422. Templates escape untrusted query/text
content. The serve command accepts loopback hosts only, defaulting to 127.0.0.1:8000.

The real CLI server was started on port 8000 and tested through actual local HTTP:
landing page, French search results, JSON search, stylesheet and health returned 200;
blank API queries and invalid limits returned 422. The receipt is
`reports/local_web_smoke.json`; it confirms **server_stopped=true**. Unit tests separately
exercise ASGI rendering, validation, citations, uncertainty badges and HTML escaping.

## Setup and exact reproduction commands

Run from the existing repository root, with the original local corpus/cache in place:

```bash
# Workspace-local uv, if uv is not already available:
export PATH="$PWD/.cache/tools/bin:$PATH"
export UV_CACHE_DIR=.cache/uv
uv sync --locked
uv pip install --python .venv/bin/python --require-hashes -r requirements-phase2.txt
uv run tunisian-archives build-chunks
uv run tunisian-archives search --query "impôts agriculture" --limit 5
uv run tunisian-archives search --query "Radio-Bari" --limit 5 --json
uv run tunisian-archives evaluate \
  --questions data/evaluation/questions_v1.json \
  --output reports/retrieval_evaluation_reproduced.json
uv run tunisian-archives serve --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**, then press Ctrl+C in the terminal to stop it. Example API:
`http://127.0.0.1:8000/api/search?q=imp%C3%B4ts&limit=5`.
The existing local chunk files are ready, so serving/searching does not require rebuilding.
Missing/tampered chunk files produce an error; run `build-chunks` explicitly to derive them.

Root `pyproject.toml` and `uv.lock` are preserved because the Phase 1 verifier pins them.
Phase 2 dependencies use the separate hash-pinned `requirements-phase2.txt`, constrained
by `requirements-phase1-constraints.txt` to keep shared packages consistent with Phase 1.
After running an exact `uv sync`, reinstall the Phase 2 requirements; normal `uv run`
keeps these additional installed dependencies. Resolving/installing Python dependencies
may use the package index; corpus build, search, evaluation and serving use local data
only. A Git clone does not include ignored source exports or chunks.

Reproduce the two-build check by hashing both artifact files, running `build-chunks`
again, and comparing their SHA-256 values. The recorded proof is
`reports/chunk_build_verification.json`. Reproduce the live start/check/stop cycle with:

```bash
uv run python scripts/phase2a_smoke.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
```

Unit tests never require live internet. Corpus-level tests run against the existing local
ignored corpus, skipping explicitly when it is absent. In this execution environment,
FastAPI's in-process TestClient required local event-loop IPC outside the restricted
sandbox; it still contacted no external network service.

## Checks, changes and limitations

- **176 tests passed**, including all original 158 and 18 Phase 2A cases.
- Ruff: **All checks passed**.
- Strict mypy: **Success: no issues found in 21 source files**.
- `git diff --check`: exit 0 after implementation; checked again after documentation.
- One actual dependency warning: Starlette's TestClient deprecates its current httpx
  adapter. Tests pass with the pinned versions; the warning is not suppressed.
- Before/after offline corpus verification passes; the manifest hash and every protected
  Phase 1 file are unchanged. No commit or push was performed.

New modules: `chunking.py`, `bm25.py`, `evaluation.py`, `webapp.py`; new template/CSS,
Phase 2 dependency locks, draft question data and helper, smoke helper, tests and report
receipts. The CLI gained build/search/evaluate/serve commands. README and ignore rules
were updated; full chunks remain ignored.

The corpus remains a bounded collection of French published colonial-period perspectives,
not balanced Tunisian history. Colonial assertions/stereotypes, mediated voices, limited
language coverage, OCR errors and retained unresolved breaks remain visible. Inspect the
Gallica scan before relying on quotations, names or numbers. Source relevance is not
historical truth. Preserve BnF/Gallica attribution and ARK/page citations; the cached
rights metadata is not independent clearance for redistribution. Short evidence samples
and questions are tracked; complete corpus/chunk text stays local.

Phase 2A stops at this usable local lexical search baseline. No Phase 2B work was started.
