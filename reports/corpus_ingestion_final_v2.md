# Phase 1B-R full-document review — blocked before locking

Reviewed offline on 2026-12-04. **Phase 1 is not complete and this corpus is not locked.**
All 625 physical ALTO pages and cached IIIF scans verify, and both historical final v2
pilots still pass. Full-document review exposes a recurring cleaning defect that those
bounded pilots did not establish: required compound hyphens are deleted. The full
Lanessan and Viollis hyphenation gates fail. Brieux passes all full gates.

No full ingestion, scan download, official lock command or official manifest verification
was run in this continuation. No manifest, official retrieval/exclusions files or combined
exports were created. Existing raw OCR, cleaned text, checkpoints and historical reports
remain unchanged. The v1 failed experiment and the earlier v2 pilot results remain evidence
of their respective policies and sampled scopes.

## Checkpoint and physical review

The three user-supplied corpus hashes match exactly; sequences are 1–273, 1–126 and
1–226. All 625 record checksums and cached ALTO provenance verify. Both run receipts
for each document have `interrupted=false` and empty failure lists. All three full scan
manifests have empty failure mappings; all 625 cached images match recorded SHA-256.
These are zero **unrecovered** failures, not a claim that the historical collection
encountered no transient retries.

All 28 labelled cached contact sheets were actually viewed: 12 Lanessan, 6 Brieux and
10 Viollis. The exact sheets and their hashes are recorded in each
`<name>_full_scan_decisions_v2.json`. All 30 deterministic prose scans were also opened
individually and compared with OCR. Review uses the existing 256-pixel scans: it supports
layout classification and sampled readability, not character-level OCR accuracy or
historical fact checking. No higher-resolution network requests were made.

Scan decisions bind the exact ARK, corpus hash, scan-manifest hash and every physical
page. `phase1br_full_annotations.py` produced the content-bound classifications.
Blank OCR was never itself used as evidence for a blank leaf. In particular, Lanessan
f262 is a geographic map. Lanessan f195 is a full-page ruled tariff: it is explicitly
classified as a **tabular plate** under `illustration_or_caption`, not as unreadable prose.
Mixed prose/list/table pages remain prose. Contents, advertisements, colophons, bindings
and confirmed blank leaves use the `front_matter` umbrella with explicit subtypes,
even when physically located at the back of a volume.

## Counts and full gates

“Included” below means eligible by page classification for an **unlocked preview**.
It does not mean approved for retrieval evaluation.

| Document | Physical | Body prose / provisional included | Front/publisher/blank matter | Illustrations / tabular plate | Unreadable body | Excluded | Full gate |
|---|---:|---:|---:|---:|---:|---:|---|
| Lanessan | 273 | 258 | 13 | 2 | 0 | 15 | FAIL: hyphenation |
| Brieux | 126 | 87 | 27 | 12 | 0 | 39 | PASS |
| Viollis | 226 | 197 | 28 | 1 | 0 | 29 | FAIL: hyphenation |
| **Total** | **625** | **542** | **68** | **15** | **0** | **83** | **Not lock eligible** |

Both pilot-v2 gates pass when recomputed: Brieux 40/40 confirmed prose pages usable;
Viollis 43/43. Full scan-confirmed prose ratios are 258/258, 87/87 and 197/197 (100%).
All ten deterministic prose pages per document were assessed readable with coherent body
reading order. The page-specific notes also record residual OCR errors, including the
noticeably noisier Lanessan f211. Full gate JSONs record every individual gate; only
`no_systematic_false_hyphen_joining` fails for Lanessan and Viollis.

## Cleaning blocker

Cleaning version is `1br.3`; indexing version is `1br.index3`. No processing words were
changed to improve review outcomes. Twenty deterministic applied joins per document were
reviewed, followed by targeted review of French number compounds. Exact raw fragments,
actual `clean_text` results, contexts, classifications and reasons are in the full review
JSONs. The deterministic samples contain 19 correct / 1 incorrect joins for Lanessan,
20 correct for Brieux, and 19 correct / 1 incorrect for Viollis. The targeted follow-up
makes the pattern conclusive; these sampled fractions are not global accuracy estimates.

| Document / physical page | Raw fragment (literal line break represented by `\n`) | Actual cleaned result | Finding |
|---|---|---|---|
| Lanessan 49 | `soixante-\ndix` | `soixantedix` | Required number-compound hyphen deleted |
| Lanessan 74 | `quatre- -\nvingts` | `quatrevingts` | Same recurring pattern |
| Lanessan 128 | `cinquante-\ncinq` | `cinquantecinq` | Incorrect deterministic example |
| Viollis 168 | `dix- -\nsept` | `dixsept` | Same numeric defect in another document |
| Viollis 169 | `salaire- -\nrecord` | `salairerecord` | Required noun-compound hyphen deleted |
| Brieux 24 | `celui- -\nlà` | `celui-là` | Correct grammatical compound preservation |
| Brieux 101 | `au- -\ndessous` | `au-dessous` | Correct spatial compound preservation |

There are **11 confirmed number-compound failures in Lanessan**, on physical pages
49, 74, 109, 118, 128, 145, 164, 169, 183, 236 and 263. Viollis supplies a further
number failure and the noun-compound failure. These are cleaning errors, independent
of whether the surrounding OCR remains readable. They prevent an honest “no systematic
false joining” assertion. Brieux's passing sample does not certify the pipeline globally.

Required next work is a versioned correction to compound handling with regression tests,
followed by cache-only derivation and fresh content-bound review. Keep these original
625-page archival records byte-identical; distinguish their recorded cleaning version
from any newly derived index version. Do not repair individual examples in place or
redownload the sources. The current lock plan must not be bypassed to force a pass.

## Header and footer preflights

Only visually confirmed document-specific running heads were approved. Frequency is
measured in the top/bottom three nonempty OCR lines; rules still require exact matching
and at least two recorded reviewed pages. Once-only headings, ordinary repeated prose,
low-frequency chapter heads, damaged title variants and nonmatching folios remain.
Brieux and Viollis print folios at the bottom, but ALTO often serializes them before the
body: their approval position is therefore `top` in the OCR line sequence, with the
scan/serialization distinction explicitly recorded. Lanessan has no isolated matching
folio evidence, so no page-number rule was approved there.

| Document | Minimum boundary-page frequency | Approved removals in preview | Removed lines |
|---|---:|---|---:|
| Lanessan | 26 | LA TUNISIE: 101 | 101 |
| Brieux | 9 | Tunisie: 39; Les Arabes: 14; matching folios: 68 | 121 |
| Viollis | 20 | NOTRE TUNISIE: 84; matching folios: 195 | 279 |
| **Total** | | | **501** |

Every preview removal records the original line, cleaned-line number, boundary and
approval ID. Three structural preflights pass `included + excluded = physical`, and
representative removals were inspected. Raw/cleaned archival files remain unchanged.
The preview files are confined to ignored `.cache/phase1br/`; they are not published or
locked retrieval exports. The structural success does not override the failed quality gates.

## Quality flags

These are heuristic page flags on original ALTO text, not definitive OCR accuracy scores.
Flag counts overlap and do not determine scan classification.

| Document | Blank OCR | Very short OCR | Table-like | Fragmented |
|---|---:|---:|---:|---:|
| Lanessan | 7 | 3 | 3 | 2 |
| Brieux | 20 | 14 | 1 | 2 |
| Viollis | 22 | 3 | 2 | 0 |

## Representative raw / cleaned / proposed index comparisons

Short samples below are attributed to their Gallica document and physical page. These
show real operations and retained OCR defects; no spelling correction has been applied.
The proposed index still contains the compound errors identified above and is not approved.

### Lanessan, physical page 5

Source: https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f5

Raw:

```text
DE Lanessm – Tunisie.
LA TUNISIE
CHAPITRE PREMIERi
Le sol, le climat et la population
Pour donner à mon travail,toute la clarté désirable, il me
paraît nécessaire de commencer par un exposé succinct des carac- -
tères que présentent lç sol, le. climat et la population de la a
Tunisie.
Avec une superficie généralement évaluée à o
```

Cleaned:

```text
DE Lanessm – Tunisie.
LA TUNISIE
CHAPITRE PREMIERi
Le sol, le climat et la population
Pour donner à mon travail,toute la clarté désirable, il me
paraît nécessaire de commencer par un exposé succinct des caractères que présentent lç sol, le. climat et la population de la a
Tunisie.
Avec une superficie généralement évaluée à onze 
```

Unlocked index preview:

```text
DE Lanessm – Tunisie.
CHAPITRE PREMIERi
Le sol, le climat et la population
Pour donner à mon travail,toute la clarté désirable, il me
paraît nécessaire de commencer par un exposé succinct des caractères que présentent lç sol, le. climat et la population de la a
Tunisie.
Avec une superficie généralement évaluée à onze ou douze
mi
```

### Brieux, physical page 11

Source: https://gallica.bnf.fr/ark:/12148/bpt6k6209312q/f11

Raw:

```text
-7- -
TUNISIE
PREMIÈRE PARTIE
LES HABITANTS
1
LES BERBÈRES
— MON oncle, dit le jeune René, voici que j'ai quinze
ans ; depuis un an j'ai bien travaillé, on est content
de moi à l'école ; toi aussi tu es content de moi, et j'ai
mon diplôme. Est-ce vrai ?
— Oui, mon enfant, répondit l'oncle, tu as quinze
ans, tu as bien travaillé 
```

Cleaned:

```text
-7- -
TUNISIE
PREMIÈRE PARTIE
LES HABITANTS
1
LES BERBÈRES
— MON oncle, dit le jeune René, voici que j'ai quinze
ans ; depuis un an j'ai bien travaillé, on est content
de moi à l'école ; toi aussi tu es content de moi, et j'ai
mon diplôme. Est-ce vrai ?
— Oui, mon enfant, répondit l'oncle, tu as quinze
ans, tu as bien travaillé 
```

Unlocked index preview:

```text
PREMIÈRE PARTIE
LES HABITANTS
1
LES BERBÈRES
— MON oncle, dit le jeune René, voici que j'ai quinze
ans ; depuis un an j'ai bien travaillé, on est content
de moi à l'école ; toi aussi tu es content de moi, et j'ai
mon diplôme. Est-ce vrai ?
— Oui, mon enfant, répondit l'oncle, tu as quinze
ans, tu as bien travaillé à l'école, on 
```

### Viollis, physical page 18

Source: https://gallica.bnf.fr/ark:/12148/bpt6k4802281g/f18

Raw:

```text
NOTRE TUNISIE
— 8 —
italiens. Ils se souvinrent tout à coup que leur
cœur, et plus encore leurs intérêts, étaient fran- -
çais.
Unité ensuite entre Français et Tunisiens. Ces
derniers, malgré doléances et rancœurs, comprirent
ce qu'ils perdraient avec la France. Car ils n'igno- -
rent pas les méthodes coloniales de l'Italie et l
```

Cleaned:

```text
NOTRE TUNISIE
— 8 —
italiens. Ils se souvinrent tout à coup que leur
cœur, et plus encore leurs intérêts, étaient français.
Unité ensuite entre Français et Tunisiens. Ces
derniers, malgré doléances et rancœurs, comprirent
ce qu'ils perdraient avec la France. Car ils n'igno- -
rent pas les méthodes coloniales de l'Italie et le
rô
```

Unlocked index preview:

```text
italiens. Ils se souvinrent tout à coup que leur
cœur, et plus encore leurs intérêts, étaient français.
Unité ensuite entre Français et Tunisiens. Ces
derniers, malgré doléances et rancœurs, comprirent
ce qu'ils perdraient avec la France. Car ils n'igno- -
rent pas les méthodes coloniales de l'Italie et le
rôle qu'y jouent la te
```

## Hashes and reproducibility

These archival file hashes are the verified user checkpoint, **not** a newly locked
manifest. No manifest SHA-256 or official combined archival/retrieval-view hash exists,
because the quality gates prohibit producing those locked artifacts.

- Lanessan corpus JSONL: `2cc4b8d1531684d989e01c21e6c33fa22142ad06f40df5324b0de0a118d2c223`
- Lanessan raw page-framed aggregate: `c4ac12be5d17689ffb61eb781acb80b5dda2d4c25a8309543bd5d68aa83ca3ec`
- Lanessan cleaned page-framed aggregate: `9438319f8c64b6ba92cd493dd28817857b3407bdb0c6d7eff611ba1a9d66ba94`
- Brieux corpus JSONL: `0fcae0e8665668e5857d4d0d64ef0c20172b6b7e7cb8fc10537790f83160f8d1`
- Brieux raw page-framed aggregate: `9f7774980238a282535fe41d26ca9800ed470af8b1e8b70c4a644236f111f2e9`
- Brieux cleaned page-framed aggregate: `572bbdd262c9e37c313395ebc66fd3fb4ba91c082c186f710fd8e7d8655d9de6`
- Viollis corpus JSONL: `5a4c2e673ba033f6024993b0c380a58a9118b931ffb374d71ba82c529adfd4eb`
- Viollis raw page-framed aggregate: `a59289068067326c0e2299d5a63c36a709333940bdc91f74aabd26797ff7ccbe`
- Viollis cleaned page-framed aggregate: `7067c159511a9bcad38337e31d090a64b84a2f46c1cc02d17fc7d946e48221e5`

`reports/full_checkpoint_verification_v2.json` records two read-only offline preflight
runs, identical output, expected exit codes `[1, 1]` for the failed quality gates, and
unchanged hashes for all 27 watched archive/run/full-evidence files. This is checkpoint
verification, **not** `verify-corpus` against a locked manifest. The 104 files in the
legacy preservation baseline also retain their original SHA-256 values.

From the repository root, after the existing environment is installed:

```bash
# Local uv installed for this workspace (otherwise use your regular uv).
export PATH="$PWD/.cache/tools/bin:$PATH"
export UV_CACHE_DIR=.cache/uv
uv run python scripts/phase1br_verify_checkpoint.py
# Expected exit 1: provenance is valid, but full hyphenation gates fail.
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

The read-only checkpoint command verifies the exact corpus and scan hashes, sequences,
cached ALTO, run receipts, both pilots, all full gates and all index partitions. It can
be rerun without ingestion and without changing evidence. Per-document review material
can be reproduced to new ignored paths, for example:

```bash
uv run python scripts/phase1br_full_review_material.py lanessan \
  --output .cache/phase1br/lanessan_review_material_reproduced.json
```

The manual decisions JSONs preserve the actual visual classifications. Rebuild a
classification only to a **new** file using `phase1br_full_annotations.py`; existing
review artifacts deliberately refuse replacement. `phase1br_full_review_evidence.py`
encodes the recorded 2026-12-04 manual review and refuses to overwrite its reports.
No collection or ingestion command is needed to reproduce the present findings.

The following planned commands were **not executed**, and must remain conditional on
passing fresh full quality gates and index preflights:

```bash
uv run tunisian-archives lock-corpus \
  --plan data/corpus_plan_v2.yaml \
  --manifest data/corpus_manifest.yaml
uv run tunisian-archives verify-corpus \
  --plan data/corpus_plan_v2.yaml \
  --manifest data/corpus_manifest.yaml
```

## Rights, perspective and readiness

Every source's cached catalogue rights metadata is exactly
`["domaine public", "public domain"]`. This metadata is provenance, not independent
clearance of every use. Preserve BnF/Gallica attribution, ARK and physical-page citations;
check the applicable Gallica reuse terms for any subsequent redistribution. Full OCR,
processed full text and scan bytes remain ignored by git. No full text was committed,
pushed or redistributed.

This is a **bounded corpus of French published perspectives on Tunisia during the
colonial period**, not a balanced representation of Tunisian history. Lanessan supplies
colonial economic/political commentary; Brieux mixes educational travel dialogue,
ancient history and colonial stereotypes, including excursions beyond Tunisia;
Viollis supplies French political reportage mediating Tunisian voices. French-language
publication and author selection leave major Tunisian/Arabic-language perspectives
absent. Source assertions, dates, quotations, names and statistics require scan checks;
readability does not establish historical truth. Running heads and OCR defects remain
where conservative removal rules cannot establish a match.

**Readiness:** collection and provenance are complete; the locked corpus and retrieval
quality approval are blocked by demonstrated compound-joining defects. No retrieval
engine, embeddings, BM25, database, API service, Docker, LLM or frontend was added.

## Final checks

- `uv run pytest`: **126 passed in 0.70s** (Python 3.12.16; no live-network unit tests).
- `uv run ruff check .`: **All checks passed**.
- `uv run mypy`: **Success: no issues found in 14 source files**.
- `git diff --check`: exit **0**, no output. Repository contents are still untracked,
  so this command alone does not inspect every newly created file.

New files in this continuation: three scan-decision files, three classifications,
three full reviews, three header-approval files, three full gates, three structural
index-preflight receipts, the offline checkpoint verification receipt, this report,
and the two review/verification helper scripts. README has a current blocked-status note.
Existing phase reports, archival corpora and the v1 evaluator were preserved.
