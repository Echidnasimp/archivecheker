# Phase 1B corpus ingestion — stopped at the pilot gate

Inspected **1 December 2026 (Europe/Paris)**. **Phase 1B is not complete.** The explicit quality gate failed, so complete ingestion, the indexing view and the locked corpus manifest were not attempted. This report records a stop decision, not a completed corpus or a request to silently lower the requirements.

## Hyphenation review before additional ingestion

[hyphenation_review.md](hyphenation_review.md) reviews 20 actual joins from 20 different Lanessan physical pages: **19 clearly correct, 0 uncertain, 1 apparently incorrect (5%)**. The error is `voyons- -⏎nous` → `voyonsnous` on physical page 46, where French inversion requires a hyphen. Counting it as incorrect remains below “exceeds 10%,” so the bounded-pilot stage was allowed to start. No word was changed and the old Lanessan raw/cleaned data remains byte-for-byte unchanged. The review does not establish a corpus-wide accuracy rate or erase the known cleaner limitation.

## Additional pilots and gates

| Document | Planned range | Saved pages | Recorded API failures | Blank | Short | Best possible eligible pages out of 60 | Result |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Brieux, 1912, bpt6k6209312q | Physical 1–60 | 19 | 0 | 5 | 4 | 51/60 (85%) | Failed quota; interrupted safely |
| Viollis, 1939, bpt6k4802281g | Physical 1–60 | Not run | Not assessed | Not assessed | Not assessed | Not assessed | Stopped after Brieux failed |

Brieux was interrupted after the gate became mathematically impossible. It had 20 pages considered (including the in-flight page interrupted by SIGINT), 19 successful checkpoints and zero recorded API errors. Pages 20–60 remain uncollected; they are not labelled as network failures or blank pages. The strongest possible outcome is 10 already eligible pages + 41 hypothetically good remaining pages = **51/60 = 85%**. Finishing the pilot cannot satisfy 90%. At least 54 eligible pages were required.

Blank OCR is at physical pages **1, 2, 3, 7, 15**; very-short text is at **5, 8, 10, 16**. Cover/front-matter/illustration pages were not silently removed from the physical-page denominator. Their presence does not make the main prose useless; it makes this source fail the specified pilot policy.

No systematically broken reading order was apparent in the manually inspected Brieux prose/dialogue on pages 11–14 and 17–19. The limited sample is readable. The only two applied joins observed (`maintenant`, `conquérants`) appear correct, but the full 60-page semantic criteria were not completed after the numerical stop. They remain unassessed rather than being rubber-stamped. Numeric gates cannot be overridden by a favorable readability judgment.

Pilot details: [Brieux inspection](ingestion_brieux_pilot.md), [content-bound manual review](ingestion_brieux_review.json), [machine-readable failed gate](ingestion_brieux_gate.json), [Viollis not-run record](ingestion_viollis_pilot.md).

## Final document/page counts and quality flags

**Complete documents ingested in Phase 1B: 0. Full-corpus physical pages ingested: 0.** The existing Lanessan 60-page pilot is preserved; Brieux adds 19 local pilot pages. These separate pilot artifacts are not a locked corpus. No `data/processed/full/` directory was created.

| Pilot artifact | Successful pages | Blank | Short | Table-like | Fragmented | Repeated-header flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Existing Lanessan pilot | 60 | 1 | 2 | 0 | 1 | 37 |
| Brieux partial pilot | 19 | 5 | 4 | 0 | 0 | 7 |
| Viollis Phase 1B pilot | Not run | Not assessed | Not assessed | Not assessed | Not assessed | Not assessed |

Flags describe extracted OCR, not ground-truth scan contents or a definitive quality score. Repeated headers do not indicate unreadable prose. A zero table-like flag does not establish that title/catalogue material is prose.

## Header/footer removal and index view

**No lines removed. No `index_text` representation created.** Raw and cleaned text remain unchanged. The document-specific header/footer-removal implementation and its requested tests were deferred because the prerequisite gate failed. Existing potential-header flags retain the lines (Brieux: `Tunisie` on four pages and `Les Berbères` on three). No frequently occurring body line was removed.

## Representative raw / cleaned / index comparisons

All excerpts below come from successfully retrieved Brieux ALTO. `index_text` is **not created**, not an empty or inferred representation.

### Brieux physical page 8

Raw:
```text
MOSQUÉE DE 8IDI BEN ZIAD-TUNIS.
```
Cleaned:
```text
MOSQUÉE DE 8IDI BEN ZIAD-TUNIS.
```
Index text: **not created because ingestion stopped at the gate**.

### Brieux physical page 11

Raw:
```text
quinze jours je prépare notre voyage. C'est main- -
tenant à ton tour de le préparer.
— Comment cela ?
```
Cleaned:
```text
quinze jours je prépare notre voyage. C'est maintenant à ton tour de le préparer.
— Comment cela ?
```
Index text: **not created because ingestion stopped at the gate**.

### Brieux physical page 18

Raw:
```text
Pour terminer notre programme nous irons chez un
grand chef Arabe, un descendant des premiers con- -
quérants, et je te montrerai ce que nous, les Français,
nous avons déjà fait en Tunisie pendant nos trente
années d'occupation. Ce programme te convient-il ?
Oui ? Alors, en route, pour le pays des B
```
Cleaned:
```text
Pour terminer notre programme nous irons chez un
grand chef Arabe, un descendant des premiers conquérants, et je te montrerai ce que nous, les Français,
nous avons déjà fait en Tunisie pendant nos trente
années d'occupation. Ce programme te convient-il ?
Oui ? Alors, en route, pour le pays des Berbè
```
Index text: **not created because ingestion stopped at the gate**.

## Manifest, hashes and provenance

**`data/corpus_manifest.yaml` was not created. There are no locked corpus-manifest hashes.** Generating a three-document lock from incomplete or rejected pilot data would misrepresent the result. Raw/processed aggregate hashes for complete documents are therefore unavailable. The partial pilot has this independent file-integrity hash:

- Brieux partial JSONL SHA-256: `8fa58218424dfb89d9c72d7403b44f8142af56d393a94439b686fa6c8c1a4aa5`.

Per-page records retain original ALTO, metadata and pagination response hashes, retrieval timestamps, source URLs and cleaning version `1a.1`. Raw API bodies remain only in the ignored cache. New Phase 1B pilot output directories and all complete corpus output paths are ignored by git; reports and the code remain reviewable. No complete Gallica work was downloaded, committed or redistributed.

## Rights, bias and coverage limitations

Brieux API rights statements are exactly `domaine public` and `public domain`; recorded publisher is `les Arts graphiques (Vincennes)`. These catalogue assertions are not independent redistribution clearance: verify applicable Gallica reuse terms and attribution requirements. OCR errors such as `PB RIE U X`, `WNISIE`, `alôrs` and `Ge te dirai` remain visible; no spelling correction was performed.

The intended selection must be described as a **bounded corpus of French published perspectives on Tunisia during the colonial period**. It is not a balanced representation of Tunisian history: only three French-language published voices were selected, genre and period coverage are narrow, Brieux includes ancient history and excursions beyond Tunisia, and Tunisian/Arabic-language perspectives are not adequately represented. No claim of representative historical coverage or retrieval readiness follows from passing software checks.

## Reproduction commands

From the project directory, `uv` uses the locked Python 3.12 environment. The local execution environment uses `/tmp/tae-tools/bin/uv` with `UV_CACHE_DIR=.cache/uv`.

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy
# Reproduce exactly the 19 collected pages, without expanding this rejected pilot:
uv run tunisian-archives ingest --ark bpt6k6209312q \
  --start-page 1 --end-page 19 --max-pages 19 \
  --output data/processed/pilot/brieux --report reports/brieux_reproduction.md
# With cached responses, add --offline before ingest to make no HTTP requests.
# Re-evaluate the original 60-page gate; exit 2 is the expected failed result:
uv run tunisian-archives validate-pilot --ark bpt6k6209312q \
  --corpus data/processed/pilot/brieux/corpus.jsonl \
  --review reports/ingestion_brieux_review.json \
  --output reports/brieux_gate_reproduction.json
```

The attempted collection command used `--end-page 60 --max-pages 60` and the requested report path; its safe interruption is recorded in the original local `run.json` (`interrupted: true`). A fresh network run can return different responses and timestamps, so verify hashes before reusing a content-bound manual review.

There is no complete corpus to reproduce yet. Do not execute complete-document commands under the current failed gate. A new user decision is needed: retain this physical-page policy and choose a different source, or explicitly revise the sampling policy (for example, prose/body-page sampling with front matter separately counted). The policy must not be changed silently to force acceptance. The known French inversion join should also be addressed in any future indexing representation without rewriting preserved raw/cleaned evidence.

## Verification and deferred work

`uv run pytest`, `uv run ruff check .`, and `uv run mypy` are the acceptance commands. The final results are reported with the task response. Offline tests cover the 90% boundary, below-threshold rejection, content-bound manual review, missing pages, corrupt records, early-stop upper bounds and a validation CLI that never connects over HTTP. Existing Phase 1A ingestion/resumption tests remain in place.

Full-corpus resumption, aggregate hash generation, manifest generation and index-view acceptance tests were not added or claimed complete, because the explicit stop condition prevented those phases. No embeddings, BM25, RAG, PostgreSQL, FastAPI, Docker, LLM or frontend was added. No commits or pushes were made.

Final verification on 1 December 2026: **83 tests passed**; Ruff passed; strict mypy
passed for all nine source files. All 19 new Brieux page provenance records verified
offline. The 75 pre-existing report/pilot artifacts in the baseline remained
byte-for-byte unchanged. Git ignore checks cover both new pilot directories and
complete-corpus outputs. The failed gate command exits 2 as intended; it is not a
software-test failure. No complete-corpus manifest exists and no retrieval-evaluation
readiness claim is made.
