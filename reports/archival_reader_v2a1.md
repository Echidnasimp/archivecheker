# Phase 2A.1 — archival page search and reading interface

The interface now searches passages internally but presents **one result per physical
page**, then opens the complete canonical page in an internal reader. The original
BM25 engine, all 552 chunks, evaluation set, baseline metrics, corpus exports, manifest
and Phase 1 evidence remain unchanged. No dense retrieval, generated answers, hybrid
retrieval or RAG was added. No commit or push was made.

## Search and reading behavior

Page results group all matching chunks by ARK/physical page. Page score is the maximum
chunk score; matching chunk IDs remain available in optional technical details and the
new page-search API. Ties are deterministic. Search defaults to **10 pages**, with 10,
20 and 30 selectors, stable previous/next pagination and document filters. Excerpts are
approximately 260 characters around a lexical match. Highlighting uses the existing
French lexical tokens but HTML-escapes every source/query fragment before adding fixed
`mark` tags. Original source text is unchanged.

Cards prioritize **Read this page**, with **View original on Gallica** secondary.
BM25 scores and chunk IDs are collapsed into technical details. Small explained badges
link the reading experience to retained OCR/normalization uncertainty. Shelf titles open
document views. Query, document filter, result-page number and page size persist through
reader navigation and the explicit link back to results.

New routes:

- `/documents/{ark}` — full title, author/year, description/limitations, physical and
  indexable counts, Start reading, searchable physical-page list (50 entries at a time),
  and current query hits within the document;
- `/documents/{ark}/pages/{physical_page}` — stable page URL, complete available
  transcription, scan, modes, physical/printed citation, previous/next physical page,
  warning details and Gallica link;
- `/documents/{ark}/pages/{physical_page}/scan` — verified cached scan, or documented
  Gallica IIIF redirect when the local image is absent/corrupt;
- `/api/pages/search?q=...&limit=10&page=1&ark=...` — grouped page results.

The existing `/api/search` remains compatible: chunk results, default limit 5, maximum
50, original ranking and result fields. `/health` retains its fields and adds
`archival_page_count`. The UI page-size selector does not alter the legacy API contract.

The reader resolves the canonical archival and retrieval exports by their hashes in the
manifest, not by joining snippets or hard-coding their filenames. All **625 physical
pages** remain navigable: Lanessan 273, Brieux 126, Viollis 226. The **542 indexed prose
pages** use their complete canonical index transcription by default and offer an original
OCR toggle. The **83 excluded pages** use the archival raw OCR and explicitly show their
exclusion reason/subtype. A present page with empty OCR is clearly distinguished from a
missing page (404). Covers, blank leaves, front matter and illustrations stay browsable.
Historical archival `cleaned_text` is not substituted for the corrected index text.

Modes are side-by-side, transcription-only and scan-only. Navigation follows physical
page order, independent of printed labels and retrieval inclusion. Stable URLs need no
session state; optional query parameters preserve the search context and highlighting.

## Scan behavior and limitations

The reader reuses the already cached, hash-verified **256-pixel previews**; no higher
resolution images were downloaded. The interface labels this limitation and provides the
Gallica original link for zoom. Source scan-provenance files are discovered through the
manifest's pinned input hashes and checked before use. Missing/corrupt local previews
redirect to the documented IIIF pattern:

`https://gallica.bnf.fr/iiif/ark:/12148/{ark}/f{physical_page}/full/256,/0/native.jpg`

The server does not proxy/download remote images. A browser may request that IIIF image
only when its local scan is unavailable. An image error hides the broken image and shows
an unavailable notice; transcription, navigation and Gallica links continue to work.
The real browser test deliberately aborted image delivery to confirm this state.

## Packaging repair and historical verification

`pyproject.toml` now owns the optional **app** dependencies: FastAPI 0.165.1, Jinja2 3.1.6
and Uvicorn 0.55.0. `uv.lock` was updated normally. Installation no longer requires a
separate requirements install or a `uv run --no-sync` workaround. The old Phase 2
requirements files remain only as historical compatibility artifacts and are not the
current setup instructions. Existing shared package versions did not change.

The immutable manifest pins the original root dependency-lock hash. Before updating the
root lock, its exact bytes were preserved as `data/provenance/phase1_uv.lock`, SHA-256:

```text
d42d502c1e996b8c0ced08cb1c05141a683da89cc460ecc795577a7cb45ee333
```

The original Phase 1 verifier and its implementation files are unchanged. The CLI's
verification adapter checks that snapshot against the manifest and invokes the original
verifier in a disposable directory with aliases to the same evidence/cache and historical
lock. It never replaces/chdirs the real repository or rewrites evidence. Every original
provenance, lexical-data, implementation, page, review and output check still executes.
A missing/changed historical snapshot fails closed. This explicitly verifies the historical
corpus environment; it does not pretend the new app dependency lock has the old hash.

Before and after implementation, offline corpus verification passes with the same manifest:

```text
9f9826d8b9ff47f98a5b75aab6127b903db763dec04c93faef8a3c09f8fa557a
```

`reports/reader_preservation_v2a1.json` records **3,986 protected files**, all unchanged,
including the locked full exports, scans/cache, Phase 1 reports, 552-chunk export/metadata,
evaluation questions and baseline scores. The authorized packaging changes are tracked
separately. No original chunk export was rebuilt or modified; existing chunking tests
continue to use isolated temporary output directories.

## Verification

- Full suite: **191 passed**, one existing Starlette TestClient/httpx deprecation warning.
- Ruff: **All checks passed**.
- Strict mypy: **Success: no issues found in 23 source files**.
- `git diff --check`: exit 0.
- Unit/integration tests cover page grouping, best score/IDs, stable pagination/filtering,
  canonical full text versus partial search snippets, physical order, excluded pages,
  404s, HTML escaping, local scan/fallback, legacy API compatibility, and snapshot refusal.
- Corpus-level tests prove all 625 canonical pages remain accessible and the manifest,
  chunks, evaluation set and baseline metrics retain their original SHA-256 values.

Real Chromium browser tests passed for page-unique results and stable pagination,
document filtering, shelf/document view, canonical complete transcription equality,
query highlighting, successful local scan decoding, three reader modes, physical next-page
navigation, query preservation, excluded-page browsing, image-unavailable handling and
mobile layout. Search and reader screenshots were also visually inspected.
Screenshots/logs remain ignored under `.cache/reader-smoke/`; the receipt is
`reports/reader_browser_smoke_v2a1.json`.

An **existing older application instance was already listening on port 8000**. It was
left untouched. Browser tests used port **8001** and stopped their own server afterward.
Restart the older instance yourself to load the updated Python routes on port 8000,
or use an unused port while it remains running.

## Exact setup, launch and reproduction

From the repository root with the preserved local corpus/exports/cache present:

```bash
# Only if workspace-local uv is not already on PATH:
export PATH="$PWD/.cache/tools/bin:$PATH"
export UV_CACHE_DIR=.cache/uv
uv sync --extra app
uv run tunisian-archives serve --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** after restarting any existing server on that port. No
chunk rebuild is needed. Alternatively use `--port 8001` for an unused test port.
Examples:

- `/?q=imp%C3%B4ts&limit=10&page=1`;
- `/documents/bpt6k6209312q?q=Tunisie`;
- `/documents/bpt6k6209312q/pages/116?q=Tunisie`;
- `/documents/bpt6k112791m/pages/1` (present, excluded cover/digitization matter).

```bash
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
# Optional real browser smoke, using an installed/cached Chromium:
uv run --extra app --with playwright python scripts/reader_browser_smoke.py --port 8001
```

The smoke helper refuses occupied ports and stops only the server it starts. In this
execution environment, browser and TestClient checks required local IPC outside the
restricted sandbox. No internet source service was required; the browser smoke aborted
all external Gallica requests. A Git clone still omits the intentionally ignored full
text, chunk export and image cache.

## Files and stopping point

Added the canonical archival/page-presentation module, historical-verification adapter,
reader/document/base/card templates, small image-error script, reader tests, historical
lock snapshot and new browser/preservation report artifacts. Updated web routes, existing
search template/CSS, CLI verification dispatch, optional app packaging/lock and README.
The original BM25/chunker/evaluator and all protected data/evidence were preserved.

Remaining limitations are the bounded French colonial-source corpus, OCR defects,
reviewed unresolved normalization, approximate conservative warning attribution and
low-resolution cached previews. Retrieval does not establish historical truth and does
not translate queries or generate answers. Attribution and Gallica reuse reminders remain.
This task stops with the archival reader; no hybrid retrieval or RAG was started.
