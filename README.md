# Tunisian Archives Explorer

A Python 3.12 project for a source-bound Tunisian history corpus and a local BM25 search
application. No paid API, LLM answer generation, dense embeddings, database or deployment.

## Phase 2A.1: search pages and read the archive

Search now shows **one card per physical page**, with document filters, short highlighted
excerpts and 10/20/30-page pagination. “Read this page” opens the full canonical page,
not joined snippets. All **625 physical pages** are browsable, including the 83 pages
excluded from retrieval. The original 552 BM25 chunks and 542 searchable pages are unchanged.

From the repository root, with the existing local corpus files present:

```bash
# If uv is not already on PATH in this workspace:
export PATH="$PWD/.cache/tools/bin:$PATH"
export UV_CACHE_DIR=.cache/uv
uv sync --extra app
uv run tunisian-archives serve --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. If an older server is already running on that port, stop
it with Ctrl+C in its terminal and run the launch command again to load the new routes.
The implementation tests left an existing old port-8000 server untouched and tested
on port 8001; their own test server is stopped. No chunk rebuild is required.

- Click a shelf title to see its complete metadata, description and searchable page list.
- Open a result to read side-by-side with its cached scan, or choose transcription-only
  or scan-only mode. Original OCR is available separately from the index transcription.
- Physical previous/next navigation includes covers, blank leaves and illustrations.
- Search terms, filters and result pagination survive the explicit reader/back links.
- Cached scans are 256px previews; use Gallica for full-resolution zoom. Missing scans
  use documented IIIF fallback, with a graceful error state if the image cannot load.

Example reader: `/documents/bpt6k6209312q/pages/116?q=Tunisie`.
The original chunk API `/api/search?q=imp%C3%B4ts&limit=5` remains compatible;
`/api/pages/search?q=imp%C3%B4ts&limit=10&page=1` provides grouped pages. `/health`
reports the corpus/index hashes and counts. This remains source retrieval, not generated
historical answers, translation, hybrid retrieval or RAG.

`pyproject.toml`'s **app** extra is the source of truth for FastAPI, Jinja2 and Uvicorn.
There is no separate requirements-install or `--no-sync` setup step. Old requirements
files are retained for historical compatibility only. The original Phase 1 `uv.lock`
is preserved byte-for-byte in `data/provenance/phase1_uv.lock`; the verification CLI
replays the unchanged original verifier against that historical dependency snapshot
without rewriting the locked corpus or manifest.

```bash
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
# Optional Chromium browser smoke on an unused port:
uv run --extra app --with playwright python scripts/reader_browser_smoke.py --port 8001
```

The [reader report](reports/archival_reader_v2a1.md) documents preservation, tests and
browser checks. The [Phase 2A baseline](reports/retrieval_baseline.md), 30-question
AI-assisted draft evaluation set and original metrics remain unchanged and pending
owner review. CLI chunk search/evaluation are still available with their existing flags.

## Phase 1: v2.1 corpus locked

**625 archival pages; 542 indexable prose pages across three documents.** The independent
`1br.index4` lexical layer fixes the known compound-hyphen errors without changing the
archival cleaner (`1br.3`), any OCR evidence, or historical failed v2 gates. All v2.1 gates
pass and the official manifest verifies twice offline. The corpus is ready for subsequent
retrieval evaluation; **311 reviewed unresolved decisions remain flagged**.

See [the v2.1 final report](reports/corpus_ingestion_final_v2_1.md),
[the policy](reports/index_policy_v2_1.md), and
[the locked manifest](data/corpus_manifest.yaml). Historical phase results below remain
as records of their respective policies and review scopes.

```bash
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
```

Verification always uses the existing local archive/cache offline. Full exports are under
ignored `data/processed/full/locked_v2_1/`; a Git clone alone does not include that data.
No ingestion, redownload, embeddings, retrieval engine, API or UI is part of this step.

**Historical discovery result:** see [the inspected feasibility report](reports/corpus_feasibility.md)
for verified sources, sampled OCR, decisions, and remaining API limitations.
Initial curl access probes were blocked, but the Python API client retrieved real
search records and page-level ALTO; access differs by route/client.

## Phase 1B-R status (2026-12-04)

Full collection is verified offline: **625/625 physical pages** and cached scans.
All 28 scan contact sheets and 30 deterministic prose samples have been reviewed.
**Phase 1 is not complete:** full review found recurring incorrect compound-hyphen
joins in Lanessan and Viollis. Their quality gates fail, so no corpus manifest or
approved retrieval exports have been locked. Both earlier v2 pilots remain preserved.
See [the full review and blocker report](reports/corpus_ingestion_final_v2.md).

Read-only offline reproduction (no ingestion or downloads):

```bash
uv run python scripts/phase1br_verify_checkpoint.py
# Expected exit 1 until the documented full quality gates pass.
```

## Setup

From the parent workspace:

```bash
cd tunisian-archives-explorer
# Only if uv is not installed:
python3 -m pip install --user uv
uv python install 3.12
uv sync --extra app
uv run pytest
uv run ruff check .
uv run mypy
```

`uv.lock` pins the resolved dependencies. The runtime is restricted to Python 3.12.
Network access is required for initial installation and live discovery, never for unit tests.
After setup, `uv run pytest` uses local fixtures and never downloads source documents.
If the default uv cache is read-only, prefix uv commands with `UV_CACHE_DIR=.cache/uv`.
In the implementation environment uv is available at `.cache/tools/bin/uv`;
substitute that absolute executable if it is not on PATH.

## Reproduce discovery and audit

```bash
# Writes a NEW manifest, preserving the checked-in access record:
uv run tunisian-archives discover --limit 15 --output data/reproduced.yaml
# Inspect the manifest and screen the sources as described below, then:
uv run tunisian-archives audit --manifest data/reproduced.yaml --alto-only \
  --samples data/reproduced-samples --report reports/reproduced-audit.md
```

The checked-in reviewed manifest can be reaudited directly:

```bash
uv run tunisian-archives audit --manifest data/candidates.yaml --alto-only \
  --samples data/samples --report reports/live_audit.md
# With the original local cache present, this makes no network requests:
uv run tunisian-archives --offline audit --manifest data/candidates.yaml --alto-only \
  --samples data/samples --report reports/live_audit.md
```

`--alto-only` skips the blocked plain-text service. Omit it to retry both representations;
all twelve initial live plain-text requests returned HTTP 403. The selected sources
have independently verified ALTO OCR. The final JSON/Markdown report was regenerated
from cached ALTO after correcting a live encoding mismatch; access_checks.json retains
the original plain-text failures. No complete integration success is claimed.

The discovery output contains source URLs and actual DC fields only. Missing fields
remain null or empty lists. Discovery does not confirm OCR. A failed discovery exits
2 without writing a misleading empty results manifest. Existing output files are
preserved: choose a fresh `--output` on subsequent discovery runs. Audits update their
specified sample and report paths; select new paths to retain an earlier run.

The default CQL query is:

```text
(dc.title all "Tunisie" or dc.subject all "Tunisie") and dc.date >= "1881" and dc.date <= "1939" and dc.type all "monographie"
```

Broaden an overly narrow search explicitly (results remain unvalidated):

```bash
uv run tunisian-archives discover --limit 20 \
  --query 'dc.title all "Tunisie" and dc.date >= "1881" and dc.date <= "1939"' \
  --output data/broader-discovery.yaml
```

Publication years are a first-pass filter, not evidence of the period discussed.
This deliberately small search is not an exhaustive bibliography. SRU results paginate
in batches of at most 10, with a hard discovery bound of 100.

Before auditing, review title, subjects, date, and document type. Prefer prose-heavy
administrative reports, political writing, travel narratives, and historical works.
Reject statistical yearbooks, predominantly tabular sources, unrelated works, and
material outside the historical period. Set each entry's `decision` to `reject`,
`pending`, `reserve`, or `recommend`, and put the editorial rationale in `reason`.
Rejected entries are reported without OCR downloads. Audit at most 20 entries per run.

The audit fetches refreshed metadata, physical pagination, and at most **three pages**
per document, near 10%, 50%, and 90% of the physical page sequence. Short documents
may yield fewer distinct pages. By default both ALTO and page-scoped text are requested;
ALTO is preferred for metrics, with plain text as a fallback. No whole-volume OCR
request exists. Only 1,200 characters per representation/page are saved under
`data/samples`; up to 600 appear in the report. Raw responses remain in the ignored
local cache, including raw page ALTO XML. Bibliographic metadata covers authors,
title, date/year, publisher, holding institution, ARK, URL, language, and rights;
physical page count comes from pagination, not the printed final page label.

Inspect all saved samples for actual prose, names, accents, word breaks and reading
order. Compare the three best relevant works manually and set `recommend` with a
specific rationale. Re-run the audit using the cached responses. A recommendation
is validated only with successful sampled OCR and a publication year in 1881–1939.
The report displays all editorial recommendations; it does not invent an automatic
ranking or enforce three choices. Select exactly three only after comparison.

## Interpretation and client behavior

Indicators are total characters/Unicode word tokens, alphabetic characters divided
by all original characters, replacement/invalid characters divided by all original
characters, suspicious fragments divided by word tokens, and empty successfully
retrieved pages divided by successfully retrieved pages. Artificial separators are
excluded from character counts. Invalid characters include U+FFFD and Unicode
control/surrogate/private-use/unassigned characters, excluding tabs and newlines.
Fragment flags count single-letter tokens except French a/à/y, plus line-end hyphen
splits; the ratio is capped at one. These French-oriented heuristics can flag valid
initials, abbreviations, and historical spelling. They cannot detect plausible wrong
words, prove transcription accuracy, or serve as a definitive OCR-quality score.
Some live ALTO responses declare Latin-1 while containing UTF-8 bytes. The parser
prefers valid UTF-8 and falls back to the XML declaration for real legacy bytes;
a regression test covers both. Raw cached bytes are preserved.
An inaccessible page is an error, never a blank page. No successful retrieval means
an unknown (`null`) empty-page ratio.

The client has 10-second connect and 30-second request timeouts, an explicit user
agent, exponential retries for transport errors/429/5xx, and at least one second
between network requests, plus 13 seconds between plain-text requests. This
accommodates the documented 5 text requests/minute limit; current limits may change. Numeric
`Retry-After` up to 60 seconds is honored; longer waits stop with an error. Other
403/404 failures are not repeatedly retried. XML uses defusedxml.

Successful responses are cached by complete request URL with timestamp, content type,
and SHA-256 provenance sidecars. HTTP errors and HTML challenges are not cached.
The cache has no automatic expiry: to deliberately revalidate, pass a fresh cache
path before the subcommand:

```bash
uv run tunisian-archives --cache .cache/revalidation discover \
  --limit 15 --output data/revalidation.yaml
```

Unit fixtures are **synthetic**, clearly labeled, and never corpus evidence.
The tests use `httpx.MockTransport` with no live network calls. They cover parsing,
missing fields, malformed/unsafe XML, blank ALTO, unavailable OCR, failures, retries,
caching, sample selection, indicators, and generated audit reports.

## Authoritative references

- Subject authority: https://data.bnf.fr/fr/ark:/12148/cb119381449
- Document API: https://api.bnf.fr/fr/api-document-de-gallica
- Search API: https://api.bnf.fr/fr/api-gallica-de-recherche
- API limits: https://api.bnf.fr/fr/node/232

Only SRU and Document APIs retrieve source data. The subject authority is a discovery
anchor, not proof of digitization or usable OCR. Reuse must be verified per record
and against the applicable Gallica terms; no license is inferred from age alone.

## Phase 1A: resumable ALTO ingestion

The [pilot inspection report](reports/ingestion_pilot.md) records 60 successful pages,
quality findings and the full-ingestion recommendation. The [resume evidence](reports/ingestion_pilot_resume.md)
records a fully offline 60-page skip with byte-identical exported data.

`ingest` reads only entries marked `decision: recommend` in `data/candidates.yaml`.
It retrieves authoritative OAI metadata and physical pagination through the existing
cache, then requests ALTO pages **sequentially**, with existing timeouts, retries and
pacing. It never calls `.texteBrut`. There is no embedding, model, database, server,
container, or frontend component.

Reproduce the authorized pilot, physical pages **1–60 of Lanessan only**:

```bash
uv run tunisian-archives ingest \
  --ark bpt6k112791m --start-page 1 --end-page 60 --max-pages 60 \
  --output data/processed/pilot --report reports/ingestion_pilot.md
```

Run the identical command to resume. After responses are cached, reproduce without
any network requests, preserving the original pilot report by choosing a new path:

```bash
uv run tunisian-archives --offline ingest \
  --ark bpt6k112791m --start-page 1 --end-page 60 --max-pages 60 \
  --output data/processed/pilot --report reports/ingestion_pilot_resume.md
```

`--output` is a directory. The outputs are:

- `corpus.jsonl`: one successful page object per line, sorted by ARK/physical page.
- `pages/<ark>/fNNNNNN.jsonl`: one-page atomic checkpoints; these enable resumption
  even if a process dies before the export is rebuilt. Do not concatenate the export
  and checkpoint files together, since they represent the same pages.
- `run.json`: counters, bounds, failures and inspection statistics for the latest run.
- The requested Markdown report, or `<output>/inspection.md` by default.

The export is rebuilt by streaming individual JSON objects into an atomic replacement,
not by writing a JSON array. It includes all valid checkpoints already present in that
output directory, including earlier runs with different bounds. Use separate output
directories for separate corpora. `--max-pages` bounds pages considered in a run,
including already completed/resumed pages and failed page fetches, across selected
documents. `--start-page` defaults to 1; `--end-page` is inclusive. Requests outside
physical pagination are refused rather than silently clamped.

Without an ARK, bounded ingestion selects the manifest's recommended documents in
manifest order. Unbounded ingestion is refused unless `--ark` or `--all-recommended`
is explicit. An ARK outside the recommended set is refused. `--ark` and
`--all-recommended` are mutually exclusive. No complete work has been ingested by
this phase's pilot.

Resume checks the record checksum, schema/cleaning version, document/page identity,
metadata/pagination hashes, ALTO body hash, original response timestamp, and consistency
of raw/cleaned text. Cached response bodies must match their provenance sidecars.
Corrupt or stale checkpoints are quarantined as `.corrupt-<timestamp>` and rebuilt
from verified cache or the API. Abandoned `.tmp` files are ignored. Missing or corrupt
cache provenance prevents a page from being silently trusted; retain the ignored
cache for offline resumption. A fresh clone can fetch the bounded pages again.

On POSIX systems, both cache entries and page outputs use same-directory temporary files, `fsync`, and
atomic replacement. A cache body/sidecar pair interrupted between its two replacements
is rejected and refetched on the next online call. A directory lock prevents two
writers from ingesting into the same output concurrently. No HTTP requests are made
in parallel. Ctrl-C preserves completed checkpoints and finalizes an interrupted-run
report (exit 130); abrupt termination is recovered by the next run. Page failures
remain in the report/run manifest, never as error text in the corpus (exit 2).
A successful run exits 0. Reports describe the latest run; save a separate report path
when checking resumption to retain the original pilot evidence.

Each record retains source and ALTO API URLs, title/authors/year, physical page and
printed label (`null` for unnumbered/NP), rights/institution metadata, raw extracted
text, cleaned text, cleaning operations, quality flags, response retrieval time,
ALTO/metadata/pagination SHA-256 hashes, cleaning version, and a record integrity hash.
Raw XML remains only in `.cache/gallica/`, which is ignored. Processed pilot data is
reviewable; `data/processed/full/` is explicitly ignored in preparation for a later
full run.

Cleaning is versioned and conservative: NFC, non-breaking-space normalization, and
lowercase line-end word-fragment joining, including the duplicated `- -` emitted by
some ALTO. Capitalized/numeric/one-letter fragments, common lexical compound prefixes,
and adjacent apostrophes/compound hyphens are preserved. Hyphenation remains heuristic;
raw text is always available for verification. No OCR spelling is corrected and no
unusual text is dropped. Potential repeated headers/footers are detected **within each
document**, flagged after three distinct-page matches, and retained. Blank, very short,
table-like and unusually fragmented pages remain in the corpus with review flags;
missing OCR is a failure, not a blank-page record. Exact thresholds and candidate
boundary frequencies appear in the inspection report.

The small [processed test fixture](tests/fixtures/README.md) is attributed to its
BnF/Gallica source; all unit tests run without live HTTP. Phase 1A also fixes the audit
recommendation condition: **every** sampled page must have non-whitespace OCR.

Proposed later full Lanessan command — **not executed in Phase 1A**:

```bash
uv run tunisian-archives ingest --ark bpt6k112791m \
  --output data/processed/full/lanessan --report reports/ingestion_lanessan_full.md
```

## Phase 1B: stopped at the pilot quality gate

**Full ingestion is blocked by the specified quality gate, not by an API failure.**
The [hyphenation review](reports/hyphenation_review.md) classified 20 Lanessan joins
from different pages: 19 clearly correct, one apparently incorrect (5%). No existing
raw or cleaned text was modified to improve that review.

Brieux's pilot was safely stopped with 19 successful pages and zero recorded API
failures. Five blank and four very-short pages already make the required 90% quota
impossible: even if all 41 remaining physical pages pass, only 51/60 (85%) can qualify.
Viollis was not started because the task explicitly required stopping if either
pilot fails. No complete work, indexing view, or locked corpus manifest was created.
The earlier full-ingestion command remains an unexecuted proposal; do not run it
under this failed prerequisite.

See the [final stop report](reports/corpus_ingestion_final.md),
[Brieux inspection](reports/ingestion_brieux_pilot.md), and
[Viollis not-run record](reports/ingestion_viollis_pilot.md).
New Phase 1B pilot OCR directories are ignored, as are all full-ingestion outputs.

The new gate evaluator requires a manual review bound to the exact JSONL SHA-256.
It counts every physical page, never silently excluding covers or illustration
pages. Missing pages alone are incomplete evidence; if even a best-case completion
cannot reach 90%, the gate fails immediately. Semantic criteria need explicit
manual passes; unassessed criteria cannot become passes.

```bash
# No network: this evaluates saved data. Exit 2 is expected for Brieux.
uv run tunisian-archives validate-pilot --ark bpt6k6209312q \
  --corpus data/processed/pilot/brieux/corpus.jsonl \
  --review reports/ingestion_brieux_review.json \
  --output reports/brieux_gate_reproduction.json
```

A different source selection or an explicitly revised pilot policy is needed before
continuing Phase 1B. The collected main prose is readable, but that finding does not
override the specified physical-page gate or make the three-document corpus ready
for retrieval evaluation.

## Corrective Phase 1B-R: policy v2

The failed Phase 1B experiment remains valid **under policy v1**. Its reports and
pilot files are preserved. [Policy v2](reports/pilot_policy_v2.md) and its
[processing addendum](reports/pilot_policy_v2_addendum_1br3.md) explicitly supersede
that acceptance policy: physical completeness is separate from prose indexability.

The corrected final pilots have passed all v2 gates:

- Brieux: 60 archival pages, 40 scan-confirmed prose pages, 40 usable prose OCR pages.
- Viollis: 60 archival pages, 43 scan-confirmed prose pages, 43 usable prose OCR pages.

All 120 scans were visually inspected through documented IIIF image requests.
The thumbnail/low-resolution routes returned 403; IIIF worked. Image hashes, source
URLs, classifications, exact denominators, manual reading checks, and hyphen-review
examples are in [the pilot validation summary](reports/pilot_validation_summary_v2.md)
and its linked JSON evidence. A 100% prose-OCR fraction means nonblank/nonshort OCR
among confirmed prose pages, not 100% transcription accuracy.

Cleaning `1br.3` preserves French inversion (`voyons-nous`, `a-t-il`), demonstrative
and reflexive compounds (`celui-là`, `eux-mêmes`) and spatial compounds (`au-dessous`).
It still joins clear fragments such as `habi-` + `tants`, preserves ambiguous cases,
and never corrects OCR spelling. Historical `1a.1` text remains unchanged; final pilots
are in new ignored `data/processed/pilot_v2_final/` directories. Indexing version
`1br.index3` creates a separate representation and records every removed boundary
line, while retaining archival raw/cleaned strings.

Offline clients use `trust_env=False`, so unsupported SOCKS proxy environment values
cannot break cached offline access or import an unnecessary SOCKS dependency. New ALTO
requests are spaced by at least 13 seconds, with server Retry-After handling; cached
pages do not sleep or redownload. IIIF scan requests remain sequential.

Reproduce the two final pilots from preserved evidence/cache:

```bash
uv run tunisian-archives --offline ingest --ark bpt6k6209312q \
  --start-page 1 --end-page 60 --max-pages 60 \
  --seed-from data/processed/pilot/brieux \
  --output data/processed/pilot_v2_final/brieux \
  --report reports/brieux_reproduction_v2.md
uv run tunisian-archives --offline ingest --ark bpt6k4802281g \
  --start-page 1 --end-page 60 --max-pages 60 \
  --output data/processed/pilot_v2_final/viollis \
  --report reports/viollis_reproduction_v2.md
```

Omit `--offline` for fresh acquisition. A new response may have different retrieval
metadata; existing manual review artifacts remain bound to their exact reviewed
JSONL hashes. Do not silently reuse approvals for changed content.

```bash
uv run tunisian-archives validate-pilot-v2 --ark bpt6k6209312q \
  --corpus data/processed/pilot_v2_final/brieux/corpus.jsonl \
  --annotations reports/brieux_classification_v2_final.json \
  --review reports/brieux_review_v2_final.json \
  --run data/processed/pilot_v2_final/brieux/run.json \
  --output reports/brieux_gate_reproduction_v2.json
uv run tunisian-archives validate-pilot-v2 --ark bpt6k4802281g \
  --corpus data/processed/pilot_v2_final/viollis/corpus.jsonl \
  --annotations reports/viollis_classification_v2_final.json \
  --review reports/viollis_review_v2_final.json \
  --run data/processed/pilot_v2_final/viollis/run.json \
  --output reports/viollis_gate_reproduction_v2.json
```

`python scripts/phase1br_collect_full.py` recomputes both gates before starting the
selected full collections. It copies checkpoints into separate full output directories,
collects ALTO and IIIF scans sequentially, and supports reruns without redownloading
valid cached pages. Full data remains ignored. Collection alone is not validation;
no manifest may be locked without content-bound full scan/prose review and header
approvals. `data/corpus_plan_v2.yaml` is an execution plan, not a completion claim.

After full validation succeeds, the only lock command is:

```bash
uv run tunisian-archives lock-corpus --plan data/corpus_plan_v2.yaml \
  --manifest data/corpus_manifest.yaml
uv run tunisian-archives verify-corpus --plan data/corpus_plan_v2.yaml \
  --manifest data/corpus_manifest.yaml
```

The lock refuses an existing output manifest and recomputes the pilots/full gates.
Verification does not rewrite it. Content hashes use canonical UTF-8 JSONL page
frames; observation timestamps and transport serialization hashes are retained in
provenance but excluded from stable content locks. The file-level instance hashes
also capture exact archived records for the original cached run.

In this environment, uv is locally installed as `.cache/tools/bin/uv`. Use
`UV_CACHE_DIR=.cache/uv .cache/tools/bin/uv run ...` if uv is not on PATH or its default
cache is read-only. This ignored tool installation survives temporary-directory resets.
