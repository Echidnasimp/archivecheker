# Corpus ingestion and index normalization — v2.1 final result

**Corpus locked and verified twice offline. Ready for subsequent retrieval evaluation,
with the flagged normalization/OCR limitations below.** No retrieval engine was built.

The 625 archival pages and scans were reused without ingestion, redownload or a repeat
of the completed full scan review. The only network operation in this continuation was
installing the explicitly requested `wordfreq==3.1.1` dependency and its locked packages.
All 3,921 protected files match the pre-v2.1 preservation snapshot, including archival
corpora, ALTO cache, scans/contact sheets, v1/v2 reports/reviews, classifications and failed
gate evidence. Archival `CLEANING_VERSION` remains `1br.3`; its historical incorrect
compound joins remain visible in archival `cleaned_text`. Index text starts from `raw_text`.

## Counts, decisions and gates

| Document / ARK | Physical | Included prose | Excluded | Decisions | Joins | Preserved lexical/grammar | Unresolved, all reviewed | Decisions manually reviewed | v2.1 gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| tae-lanessan-1887 / bpt6k112791m | 273 | 258 | 15 | 1063 | 830 | 75 | 158 | 253 | PASS |
| tae-brieux-1912 / bpt6k6209312q | 126 | 87 | 39 | 78 | 38 | 15 | 25 | 51 | PASS |
| tae-viollis-1939 / bpt6k4802281g | 226 | 197 | 29 | 1000 | 789 | 83 | 128 | 226 | PASS |
| **Total** | **625** | **542** | **83** | **2,141** | **1,657** | **173** | **311** | **530** | **PASS** |

All 484 preserved/unresolved occurrences were manually read with their OCR contexts.
The 60 deterministic sample decisions (20 per document) add 46 distinct joined cases,
for 530 unique reviewed decisions overall. There are **zero unreviewed unresolved cases**
and no false concatenation was observed in the required review scope. All three gates
recompute the historical nonhyphen criteria without altering `evaluate_pilot_v2`.
The historical full v2 gates still fail for Lanessan and Viollis; their evidence is not
rewritten to claim a v2 pass. The separate v2.1 gates assess the new index transformation.

All source classifications, scan decisions, prose checks and header approvals were reused
only after their pinned file hashes and exact corpus/scan bindings verified. The v2.1
manifest records those inputs, their hashes, authoritative cached metadata and pagination,
original retrieval timestamps and every page's ALTO/scan hashes.

Exclusions remain **68 front/publisher/blank-matter pages and 15 illustration/map/tabular
plate pages**, with zero scan-confirmed unreadable-body pages. Reasons, subtypes, source
URLs and physical/printed page identities remain in each document's `exclusions.jsonl`.
Every physical page stays in the combined archival export, including excluded pages.
Unrecovered API failures: **0**. Scan failures: **0**. No new API requests were made.

## Lexical policy and actual limitations

See [the v2.1 policy](index_policy_v2_1.md),
[the pinned plan](../data/corpus_plan_v2_1.yaml) and
[the official manifest](../data/corpus_manifest.yaml).

Index normalization version is **1br.index4**. With wordfreq 3.1.1, French `large` data,
the joined or hyphenated form must score at least **2.0 Zipf** and exceed the alternative
by at least **0.6**. Existing clear French inversion and grammatical compounds retain
their required hyphens. Weak/tied evidence preserves one hyphen and is flagged unresolved.
Duplicate OCR `- -` separators collapse to one boundary decision. Multi-break words are
scored together; an independent boundary-coverage check prevents silently skipped
alphabetic candidates. Decisions preserve letters/case/accents and never correct spelling.

wordfreq estimates the frequency of hyphenated multi-token expressions; it is not an
exhaustive dictionary of French compounds. Consequently, some ordinary words remain
fragmented (`sur-tout`, `par-fois`, `sup-portés`, etc.). Manual acceptance means **retain
with a visible flag**, not certify a compound or guess its spelling. There are still
311 unresolved decisions across the archival source pages. All were reviewed; their
uncertainty was not erased to obtain a pass. Automatic joins outside the reviewed sample
can still contain errors; zero-error OCR is not claimed.

Every decision records page/ARK, exact source fragment and normalized-raw offsets,
context, result, category, scores, thresholds and version. The versioned bundle contains
a per-document normalization-decision ledger for all archival candidate pages. Included
pages also embed their decisions and flags. No source-specific exception list is used by
the transformation; the expected-case lists in review/tests are evidence only.

## Known errors corrected in the derived index

### tae-lanessan-1887

| Physical page | Historical wrong result | New index result |
|---|---|---|
| 128 | `cinquantecinq` | `cinquante-cinq` |
| 49 | `soixantedix` | `soixante-dix` |
| 74 | `quatrevingts` | `quatre-vingts` |
| 109 | `trentesix` | `trente-six` |
| 118 | `trentecinq` | `trente-cinq` |
| 145 | `cinquantedeux` | `cinquante-deux` |
| 164 | `vingtneuf` | `vingt-neuf` |
| 169 | `quarantecinq` | `quarante-cinq` |
| 183 | `cinquantesix` | `cinquante-six` |
| 236 | `vingtcinq` | `vingt-cinq` |
| 263 | `soixantequinze` | `soixante-quinze` |

### tae-viollis-1939

| Physical page | Historical wrong result | New index result |
|---|---|---|
| 169 | `salairerecord` | `salaire-record` |
| 168 | `dixsept` | `dix-sept` |

All eleven Lanessan number errors and both Viollis errors are corrected. Regression tests
also cover `celle-ci`, `celui-là`, `eux-mêmes`, `maintenant`, `province`, `habitants`,
`conquérants`, inversion, multiple breaks, Unicode, duplicate separators and fail-closed
confidence cases. Archival raw/cleaned text remains unchanged in every case.

## Flags and header removals

| Document | Raw blank / short / table-like / fragmented pages | Included pages with retained hyphens | Included pages with unresolved hyphens | Removed header/folio lines |
|---|---|---:|---:|---:|
| tae-lanessan-1887 | 7 / 3 / 3 / 2 | 146 | 120 | 101 |
| tae-brieux-1912 | 20 / 14 / 1 / 2 | 28 | 19 | 121 |
| tae-viollis-1939 | 22 / 3 / 2 / 0 | 127 | 93 | 279 |

Flags overlap and are heuristic. Raw blank/short figures include covers, maps and blank
leaves; they do not imply body-prose failure. The archive's repeated-header flags remain
as historical indicators even after approved removal from the new index.

The same conservative running-head/folio rules remove **501 lines**: Lanessan title 101;
Brieux title 39, Les Arabes 14 and matching folios 68; Viollis title 84 and matching folios
195. Ordinary repeated body sentences and chapter heads below the document-specific
frequency threshold remain. Each removal records exact text, boundary, index-normalized
line number and approval ID. The structural partition passes for every document.

## Representative evidence-preserving comparisons

Short samples are attributed to Gallica ARK/physical page. “Index normalization” below
shows the actual normalized fragment before any unrelated approved running-head removal.

| Source / physical page | Raw OCR fragment | Archival cleaned fragment (unchanged) | Index normalization |
|---|---|---|---|
| Lanessan bpt6k112791m / 49 | `soixante-\ndix` | `soixantedix` | `soixante-dix` |
| Lanessan bpt6k112791m / 128 | `cinquante-\ncinq` | `cinquantecinq` | `cinquante-cinq` |
| Brieux bpt6k6209312q / 11 | `main- -\ntenant` | `maintenant` | `maintenant` |
| Viollis bpt6k4802281g / 168 | `dix- -\nsept` | `dixsept` | `dix-sept` |
| Viollis bpt6k4802281g / 169 | `salaire- -\nrecord` | `salairerecord` | `salaire-record` |

A literal `\n` denotes the source line break. These examples are linked to actual
physical pages in the decision ledgers and manifest, with source URLs such as
https://gallica.bnf.fr/ark:/12148/bpt6k4802281g/f169.
The Brieux f11 index keeps its chapter labels and dialogue but removes the approved
`TUNISIE` running title and matching `-7- -` OCR folio. No body text is removed merely
because its frequency is high.

## Locked files and hashes

The new bundle is `data/processed/full/locked_v2_1/` (ignored by git). It contains:

- each document's `retrieval.jsonl`, `exclusions.jsonl`, `normalization_decisions.jsonl`;
- `archival_content_v2_1.jsonl` (625 physical-page records);
- `retrieval_content_v2_1.jsonl` (542 prose-page index records);
- the bundle's exact manifest copy.

The official real YAML file is `data/corpus_manifest.yaml`. It is published exclusively
as the final atomic commit point after all document preflights and durable bundle writes.
No existing archival page or earlier export/report was overwritten. Handled failure before
manifest publication rolls back the new bundle; an abrupt host/process death could leave
an uncommitted orphan directory, which the lock command refuses to overwrite.

- Official manifest SHA-256: `9f9826d8b9ff47f98a5b75aab6127b903db763dec04c93faef8a3c09f8fa557a`
- Combined archival content SHA-256: `ec801fa8481041f69d4e737be8ec70503616a4c49877a0e901600531157a3604`
- Combined retrieval content SHA-256: `be7c1654e23dfcf0ffb0677d4363306b22d41d901ec706ed889702785cefadeb`
- French lexicon SHA-256: `6f16cd80b9b66c5698ed002becea83ae30d0584c3205f1cf01714ad562c00c8b`

| Document | Original archival JSONL SHA-256 | New retrieval export SHA-256 |
|---|---|---|
| tae-lanessan-1887 | `2cc4b8d1531684d989e01c21e6c33fa22142ad06f40df5324b0de0a118d2c223` | `f296d129cb8aa4f97c681ec6d74ac89efbedb00a06aa8ee42fd0712afdef399b` |
| tae-brieux-1912 | `0fcae0e8665668e5857d4d0d64ef0c20172b6b7e7cb8fc10537790f83160f8d1` | `7863b63e076d8ed938fa5adcffb3ad451ef864f4810679654e5bc18e5414b955` |
| tae-viollis-1939 | `5a4c2e673ba033f6024993b0c380a58a9118b931ffb374d71ba82c529adfd4eb` | `bb1319d72ec378428b8cc5e263caba0c1a239cf6dcf761d59f360789354b3019` |

The manifest additionally records per-document raw, archival-cleaned, index-text and
canonical archive hashes, source/API URLs, page provenance, rights metadata, inclusion
lists/reasons, dependency/pipeline metadata, implementation hashes, and byte hashes/sizes
for all eleven exported JSONL files. It contains no complete OCR text.

## Offline verification and reproduction

Both official offline verification runs exited **0** and returned identical results.
All thirteen watched manifest/bundle files retained byte hashes, modification times and
inodes. The [verification receipt](corpus_verification_v2_1.json) records both commands,
results, file fingerprints and the protected-file preservation snapshot fingerprint.
Verification replays the locked lexical dependency/data, original evidence hashes, cached
ALTO/scans, v2.1 gates, header removals and every export byte; it never rewrites them.

With the original local archival files/cache already present, install from the pinned
lock if needed (`uv sync --locked`), then reproduce verification without data downloads:

```bash
# Workspace-local uv, if uv is not already on PATH:
export PATH="$PWD/.cache/tools/bin:$PATH"
export UV_CACHE_DIR=.cache/uv
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
uv run tunisian-archives verify-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
```

The executed creation command was:

```bash
uv run tunisian-archives lock-corpus-v2-1 \
  --plan data/corpus_plan_v2_1.yaml --manifest data/corpus_manifest.yaml
```

It refuses to overwrite an existing manifest or bundle. Repeating the lock is not
resumption or verification; use the two read-only verification commands instead.
A fresh derivation requires the preserved source files/cache and an unused versioned
bundle/manifest destination. No ingestion command is part of this phase's reproduction.
The manual-evidence helper also refuses to overwrite its review artifacts.

## Rights, coverage and stopping point

Cached catalogue rights statements are preserved exactly as `['domaine public', 'public domain']`.
They are provenance, not independent legal clearance for every use. Preserve BnF/Gallica
attribution and ARK/page citations and verify applicable reuse terms before redistribution.
Full OCR, scans and processed exports remain local/ignored; no commit or push was made.

This is a **bounded corpus of French published perspectives on Tunisia during the colonial
period**, not balanced historical coverage. It retains colonial assertions and stereotypes,
French journalistic mediation of Tunisian voices, ancient-history digressions and geographic
excursions. Tunisian/Arabic-language and other perspectives are substantially absent.
Historical accuracy, quotations, names and numeric claims still need source/scan checking.
Word-frequency plausibility is not a scholarly correction or OCR accuracy score.

The corpus is ready for **retrieval evaluation with those explicit limitations**, not a
claim of perfect normalization or an evaluated retrieval system. This task stops at the
verified lock; no embeddings, BM25, database, API, Docker, LLM or UI was added.

## Checks and files changed

- `uv run pytest`: **158 passed in 2.38s** (32 additional tests; offline unit fixtures/mocks).
- `uv run ruff check .`: **All checks passed**.
- `uv run mypy`: **Success: no issues found in 17 source files**.
- `git diff --check`: checked after documentation; result recorded in the completion response.

New code: `index_normalization.py`, `index_quality.py`, `corpus_lock_v2_1.py` and the
v2.1 manual-evidence helper. Modified code: the index generator's explicit new-version
path and the CLI's separate v2.1 commands; the legacy index default remains reproducible.
Added three test files. Pinned dependencies in pyproject/uv.lock. Added the new v2.1 plan,
manifest, three manual reviews, three gates, preflight/verification receipts, policy and
this report; updated README's current status. All older evidence remains byte-identical.
