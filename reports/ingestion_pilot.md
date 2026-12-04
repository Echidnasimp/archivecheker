# ALTO ingestion inspection

Phase 1A pilot: **Jean-Louis de Lanessan, La Tunisie (F. Alcan, Paris, 1887)**,
[BnF/Gallica bpt6k112791m](https://gallica.bnf.fr/ark:/12148/bpt6k112791m).
Only **physical pages 1–60 of 273** were ingested. Neither Brieux nor Viollis was ingested.
No `.texteBrut` request was made by ingestion.

| Pilot outcome | Count |
| --- | ---: |
| Initial pages attempted | 60 |
| Initial pages successfully retrieved/converted | 60 |
| Initial failed pages | 0 |
| Final successful page records | 60 |
| Final flagged pages (including repeated headers) | 41 |
| Final offline verification: valid pages skipped | 60 |
| Final offline verification: pages fetched/converted | 0 |

The initial run evidence is preserved in [ingestion_pilot_initial.md](ingestion_pilot_initial.md)
and `data/processed/pilot/initial_run.json`. After sample review, conservative guards were
added to preserve known compound/standalone prefixes (including `cette-` + `région`).
Four transitional checkpoints (physical pages 13, 27, 59, 60) were rebuilt from cached
ALTO, with the old processed records quarantined as stale evidence; these were not
API failures or lost raw text. `cleaning_run.json` records that rebuild. The run table
below describes that final cleaning pass, while the initial pilot counts above describe
the actual 60-page collection. All original retrieval timestamps and raw response hashes
were retained.

A subsequent fully offline run resumed **60/60**, converted **0**, and produced a
byte-identical `corpus.jsonl`. See [ingestion_pilot_resume.md](ingestion_pilot_resume.md)
and `data/processed/pilot/run.json`.

Final JSONL SHA-256: `3f685c4693bc7b603d420ab887dc97eb6d34fd0f02c30e6e06d7037f11c252b3`.

Generated 2026-12-01T16:18:45.711427+00:00.

Documents: bpt6k112791m. Physical bounds: 1–60; global page cap: 60.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 60 |
| Newly retrieved/converted this run | 4 |
| Valid checkpoints resumed | 56 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 4 |
| Interrupted | False |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 60 |
| flagged_pages | 41 |
| raw_characters | 107277 |
| cleaned_characters | 106595 |
| raw_tokens | 17691 |
| cleaned_tokens | 17516 |
| changed_pages | 53 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 1 |
| very_short | 2 |
| table_like | 0 |
| unusually_fragmented | 1 |
| replacement_character | 0 |
| potential_repeated_header | 37 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k112791m: la tunisie': 18 page(s)
- "bpt6k112791m: la situation de l'agriculture indigène": 14 page(s)
- 'bpt6k112791m: le sol, le climat et la population': 5 page(s)
- 'bpt6k112791m: 1a tcmsie': 1 page(s)
- 'bpt6k112791m: a la même librairie': 1 page(s)
- "bpt6k112791m: arrêtoiis-nous d'abord dans les oasis des nefzaoua qui sont les": 1 page(s)
- 'bpt6k112791m: autres ouvragés de m. j. -l. be lanessan': 1 page(s)
- "bpt6k112791m: aux environs de kessera, dedjidjil, d'el mekhita, entre le djebel- -": 1 page(s)
- 'bpt6k112791m: avec les caractères que nous venons de tracer et la nature': 1 page(s)
- 'bpt6k112791m: avec une carte en couleurs dans le teftk': 1 page(s)

### Footers

- "bpt6k112791m: (1) on verra plus 4oin que l'impôt dépasse souvent de beaucoup le dixième": 1 page(s)
- "bpt6k112791m: .s'accumule et reste-enfermée jusqu'à ce qu'elle ait été absorbée": 1 page(s)
- "bpt6k112791m: afin que les personnes autorisées s'en préoccupent. avec ses": 1 page(s)
- "bpt6k112791m: agglomération de maisons, chaque village contenant d'habitude": 1 page(s)
- "bpt6k112791m: arbres ». or, ce sont précisément les localités auxquelles elle s'ap- -": 1 page(s)
- "bpt6k112791m: au khammès qu'au..prûpriétaire, il est loin de lui être défavorable": 1 page(s)
- "bpt6k112791m: au sud du golfe de tunis jusqu'au sommet de la presqu'île du": 1 page(s)
- "bpt6k112791m: au voisinage de l'embouchure du fleuve dans le golfe. de porto- -": 1 page(s)
- "bpt6k112791m: c'est-à-dire ascendante, et provenant de couches aqueuses pro- -": 1 page(s)
- 'bpt6k112791m: cap ou ras el abiad, tandis que la plus méridionale se prolonge': 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 11
- join_clear_line_end_hyphenation:2: 9
- join_clear_line_end_hyphenation:3: 9
- join_clear_line_end_hyphenation:4: 9
- join_clear_line_end_hyphenation:5: 10
- join_clear_line_end_hyphenation:6: 2
- join_clear_line_end_hyphenation:7: 3

### bpt6k112791m / physical page 3

Flags: unusually_fragmented. Operations: join_clear_line_end_hyphenation:1.

Raw:
```text
, 1 vol in-8° de la Biblio- -
thèque scientifique internationale, avec figures dans le texte, 26 édi- -
tion, caïtonné à l'anglaise.ù* 6 fr.
Les Colonies françaises, par P. Gaffarel,i professeur à la faculté
des lettres de Dijon, 1 vol. in-8°, 3° édition • S fr.
```
Cleaned:
```text
, 1 vol in-8° de la Biblio- -
thèque scientifique internationale, avec figures dans le texte, 26 édition, caïtonné à l'anglaise.ù* 6 fr.
Les Colonies françaises, par P. Gaffarel,i professeur à la faculté
des lettres de Dijon, 1 vol. in-8°, 3° édition • S fr.
```

### bpt6k112791m / physical page 5

Flags: potential_repeated_header. Operations: join_clear_line_end_hyphenation:4.

Raw:
```text
ail,toute la clarté désirable, il me
paraît nécessaire de commencer par un exposé succinct des carac- -
tères que présentent lç sol, le. climat et la population de la a
Tunisie.
Avec une superficie généralement évaluée à onze ou douze
millions d'hectares, c'est-à-dire ayant un peu moins du quart de
la France, la Tunisie présente à peu près la forme d'un grand rec- -
tangle baigné par la mer au nord et à l'est, où ses bords sont
creusés d'un grand
```
Cleaned:
```text
ail,toute la clarté désirable, il me
paraît nécessaire de commencer par un exposé succinct des caractères que présentent lç sol, le. climat et la population de la a
Tunisie.
Avec une superficie généralement évaluée à onze ou douze
millions d'hectares, c'est-à-dire ayant un peu moins du quart de
la France, la Tunisie présente à peu près la forme d'un grand rectangle baigné par la mer au nord et à l'est, où ses bords sont
creusés d'un grand nombre 
```

### bpt6k112791m / physical page 6

Flags: none. Operations: join_clear_line_end_hyphenation:5.

Raw:
```text
dentale de la Tunisie, ces deux arêtes
principales, sont réunies par des arêtes secondaires très nom- -
breuses, de manière à former un massif en apparence unique,
dont oii ne peut aisément distinguer les deui parties consti- -
tuantes que par /les caractères géologiques, le grès dominant,
dans la partie qui1 sert de prolongement au Tell algérien, tandis
que les roches crétacées caractérisent celle qui appartient à la
chaîne saharienne et' qui fa
```
Cleaned:
```text
dentale de la Tunisie, ces deux arêtes
principales, sont réunies par des arêtes secondaires très nombreuses, de manière à former un massif en apparence unique,
dont oii ne peut aisément distinguer les deui parties constituantes que par /les caractères géologiques, le grès dominant,
dans la partie qui1 sert de prolongement au Tell algérien, tandis
que les roches crétacées caractérisent celle qui appartient à la
chaîne saharienne et' qui fait suite
```

### bpt6k112791m / physical page 1

Flags: very_short. Operations: none.

Raw:
```text
Couvertures supérieure et inférieure
manquantes.
```
Cleaned:
```text
Couvertures supérieure et inférieure
manquantes.
```

### bpt6k112791m / physical page 2

Flags: very_short. Operations: none.

Raw:
```text
w
^1 o:
0:
~~Ê~S~
̃̃'Y VJ
LA TUNISIE
LA TUNISIE
```
Cleaned:
```text
w
^1 o:
0:
~~Ê~S~
̃̃'Y VJ
LA TUNISIE
LA TUNISIE
```

## Page-level failures

None in this run.

## Flagged page index

- bpt6k112791m / 1 (printed None): very_short
- bpt6k112791m / 2 (printed None): very_short
- bpt6k112791m / 3 (printed None): unusually_fragmented
- bpt6k112791m / 4 (printed None): potential_repeated_header
- bpt6k112791m / 5 (printed '1'): potential_repeated_header
- bpt6k112791m / 7 (printed '3'): potential_repeated_header
- bpt6k112791m / 8 (printed '4'): potential_repeated_header
- bpt6k112791m / 9 (printed '5'): potential_repeated_header
- bpt6k112791m / 10 (printed '6'): potential_repeated_header
- bpt6k112791m / 11 (printed '7'): potential_repeated_header
- bpt6k112791m / 13 (printed '9'): potential_repeated_header
- bpt6k112791m / 14 (printed '10'): potential_repeated_header
- bpt6k112791m / 15 (printed '11'): potential_repeated_header
- bpt6k112791m / 16 (printed '12'): blank
- bpt6k112791m / 17 (printed '13'): potential_repeated_header
- bpt6k112791m / 18 (printed '14'): potential_repeated_header
- bpt6k112791m / 21 (printed '17'): potential_repeated_header
- bpt6k112791m / 24 (printed '20'): potential_repeated_header
- bpt6k112791m / 25 (printed '21'): potential_repeated_header
- bpt6k112791m / 26 (printed '22'): potential_repeated_header
- bpt6k112791m / 29 (printed '25'): potential_repeated_header
- bpt6k112791m / 30 (printed '26'): potential_repeated_header
- bpt6k112791m / 32 (printed '28'): potential_repeated_header
- bpt6k112791m / 34 (printed '30'): potential_repeated_header
- bpt6k112791m / 35 (printed '31'): potential_repeated_header
- bpt6k112791m / 36 (printed '32'): potential_repeated_header
- bpt6k112791m / 40 (printed '36'): potential_repeated_header
- bpt6k112791m / 41 (printed '37'): potential_repeated_header
- bpt6k112791m / 43 (printed '39'): potential_repeated_header
- bpt6k112791m / 44 (printed '40'): potential_repeated_header
- bpt6k112791m / 46 (printed '42'): potential_repeated_header
- bpt6k112791m / 47 (printed '43'): potential_repeated_header
- bpt6k112791m / 49 (printed '45'): potential_repeated_header
- bpt6k112791m / 51 (printed '47'): potential_repeated_header
- bpt6k112791m / 52 (printed '48'): potential_repeated_header
- bpt6k112791m / 53 (printed '49'): potential_repeated_header
- bpt6k112791m / 55 (printed '51'): potential_repeated_header
- bpt6k112791m / 57 (printed '53'): potential_repeated_header
- bpt6k112791m / 58 (printed '54'): potential_repeated_header
- bpt6k112791m / 59 (printed '55'): potential_repeated_header
- bpt6k112791m / 60 (printed '56'): potential_repeated_header

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.

## Pilot assessment and next step

**Lanessan is suitable for full ALTO ingestion as a traceable research corpus, with
review flags retained.** This is an ingestion-feasibility conclusion, not proof of
transcription accuracy or readiness for an embedding/RAG system. Only the first 60
physical pages were collected in this phase; the remaining 213 were not ingested.

The completed pilot contains **107,277 raw characters / 17,691
Unicode word tokens**, and **106,595 cleaned characters /
17,516 tokens**. There were **175 conservative line-end joins on
53 pages**. No NFC or NBSP operation was needed on these actual pages,
although both transformations have unit tests. No spelling correction or removal of
unusual text, headers, footers, front matter, or blanks was applied. Cleaning never
joins across page records.

The flags require interpretation:

- **Blank OCR: physical page 16** (printed label `12`). A successful ALTO page contained
  no extracted text. This does not independently establish that the scanned image is
  blank; inspect the image before any future exclusion.
- **Very short: physical pages 1 and 2.** These contain digitization/front-matter notes,
  including missing covers; retaining them preserves the physical page sequence.
- **Unusually fragmented: physical page 3.** This is a publisher's catalogue/advertising
  page with book titles and prices. It is not representative of the main prose.
- **Table-like: 0 flagged.** This does not prove that every page is ordinary prose;
  the advertising page illustrates why heuristic counts need inspection.
- **Repeated header: 37 pages.** Frequent exact candidates are `LA TUNISIE` (18),
  `LA SITUATION DE L'AGRICULTURE INDIGÈNE` (14), and `LE SOL, LE CLIMAT ET LA POPULATION`
  (5). These flags do not imply bad OCR. All text is retained. No footer candidate
  repeated on three pages; varying page numerals and OCR/reading-order changes can
  evade exact boundary matching.

Representative manual reading covered front matter and prose around physical pages
5–15, 25, 28, 40, 50, and 51–60. The main text contains extended prose on geography,
agriculture, irrigation, land arrangements, taxation, tobacco monopolies and rural
production. Page 50 has visible corruptions such as `appâtât` and `dçs`; running heads
also vary (`1A TCMSIE`, `LA TDJXÏSIE`). These were deliberately not corrected. The
175 joins improve word continuity, but plausible wrong words, names, figures and
reading order still need citation-level verification against scans. Colonial framing
and representativeness require contextual interpretation.

Rights metadata reports `domaine public` / `public domain`; source institution is
Bibliothèque nationale de France, O3i-243. Verify applicable Gallica reuse terms and
attribution requirements before redistribution. Slow requests required the existing
client's timeout/retry behavior, but the pilot ultimately had no failed pages.
Raw API responses remain only in the ignored cache. The older feasibility reports,
source manifest and Phase 0 evidence were preserved.

Exact proposed full Lanessan command — **not executed**:

```bash
uv run tunisian-archives ingest --ark bpt6k112791m \
  --output data/processed/full/lanessan --report reports/ingestion_lanessan_full.md
```

No embeddings, RAG, database, API server, Docker, LLM or frontend was added. No commit
or push was made.
