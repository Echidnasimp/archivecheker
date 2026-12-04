# Brieux pilot — STOPPED: quality gate cannot pass

Observed **1 December 2026 (Europe/Paris)**. Author: Eugène Brieux; *Tunisie* (1912),
les Arts graphiques (Vincennes), [bpt6k6209312q](https://gallica.bnf.fr/ark:/12148/bpt6k6209312q).
The requested physical range was 1–60. The job was safely interrupted after the
numerical gate became unattainable, with **19 pages saved**, one in-flight request
interrupted, and **0 recorded API failures**. Pages 20–60 are uncollected, not asserted
to be blank or failed API responses.

Five pages have blank extracted OCR: **1, 2, 3, 7, 15**.
Four are very short: **5, 8, 10, 16**. These include front matter,
a map caption and illustration captions. A successful empty ALTO response does not
establish that the scanned image is blank, but it does not supply an eligible prose page.

Only 10 of the 19 saved pages pass the nonempty/nonshort condition. Even generously
assuming **all 41 uncollected pages pass**, the upper bound is:

**(10 + 41) / 60 = 51/60 = 85%, below the required 90%.**

The failure was first recognized when seven excluded pages made 90% impossible.
By the time the running sequential process was signalled and finalized, nine such pages
were checkpointed. No thresholds, sample offsets, raw text or cleaned words were changed
to manufacture a pass. Existing front matter that exceeds the length threshold is
counted generously as eligible, so a stricter prose-only assessment cannot rescue this gate.

Representative raw and cleaned pages 4, 6, 9, 11–14 and 17–19 were inspected manually.
Main-text dialogue is readable and no systematic reading-order break was apparent in
those examples. The two applied joins (`main- -⏎tenant` → `maintenant` on page 11 and
`con- -⏎quérants` → `conquérants` on page 18) look correct. This limited sample cannot
certify the uncollected pages or the full hyphenation/reading-order criteria; those
manual criteria remain unassessed rather than being marked as passes. Readability
alone cannot override the numerical gate.

ALTO, raw extracted text, cleaned text, source page identity and response provenance
were preserved. **No `index_text` or line-removal metadata was created.** The potential
headers flagged below remain in the text. No full ingestion was started.

Pilot JSONL SHA-256: `8fa58218424dfb89d9c72d7403b44f8142af56d393a94439b686fa6c8c1a4aa5`.
The reviewed JSONL is local and ignored by git. The content-bound review and gate
are [ingestion_brieux_review.json](ingestion_brieux_review.json) and
[ingestion_brieux_gate.json](ingestion_brieux_gate.json).

The original generated interrupted-run inspection follows.

# ALTO ingestion inspection

Generated 2026-12-01T16:32:16.625507+00:00.

Documents: bpt6k6209312q. Physical bounds: 1–60; global page cap: 60.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 20 |
| Newly retrieved/converted this run | 19 |
| Valid checkpoints resumed | 0 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 0 |
| Interrupted | True |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 19 |
| flagged_pages | 16 |
| raw_characters | 10022 |
| cleaned_characters | 10014 |
| raw_tokens | 1721 |
| cleaned_tokens | 1719 |
| changed_pages | 2 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 5 |
| very_short | 4 |
| table_like | 0 |
| unusually_fragmented | 0 |
| replacement_character | 0 |
| potential_repeated_header | 7 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k6209312q: tunisie': 4 page(s)
- 'bpt6k6209312q: les berbères': 3 page(s)
- 'bpt6k6209312q: "les beaux voyages"': 1 page(s)
- 'bpt6k6209312q: algérie': 1 page(s)
- 'bpt6k6209312q: carte de la tunisie': 1 page(s)
- 'bpt6k6209312q: cavalier arabe.': 1 page(s)
- 'bpt6k6209312q: collections des livres en': 1 page(s)
- 'bpt6k6209312q: le livre en couleurs': 1 page(s)
- 'bpt6k6209312q: les beaux': 1 page(s)
- 'bpt6k6209312q: les beaux votages': 1 page(s)

### Footers

- 'bpt6k6209312q: - mon petit oncle, fit-il, écoute, je te demande': 1 page(s)
- 'bpt6k6209312q: 3 rue diderot, vincennes': 1 page(s)
- 'bpt6k6209312q: amusante.': 1 page(s)
- 'bpt6k6209312q: carte de la tunisie': 1 page(s)
- 'bpt6k6209312q: carthage. ,/': 1 page(s)
- "bpt6k6209312q: casabianca et de rabat jusqu'à tunis et sfax, il n'y a": 1 page(s)
- 'bpt6k6209312q: cavalier arabe.': 1 page(s)
- 'bpt6k6209312q: cherche la page 167.': 1 page(s)
- 'bpt6k6209312q: collection': 1 page(s)
- "bpt6k6209312q: d'étudier, mais je te demande de me rendre l'étude": 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 2

### bpt6k6209312q / physical page 11

Flags: potential_repeated_header. Operations: join_clear_line_end_hyphenation:1.

Raw:
```text
 rire :
— J'ai si peu oublié ma promesse que depuis
quinze jours je prépare notre voyage. C'est main- -
tenant à ton tour de le préparer.
— Comment cela ?
```
Cleaned:
```text
 rire :
— J'ai si peu oublié ma promesse que depuis
quinze jours je prépare notre voyage. C'est maintenant à ton tour de le préparer.
— Comment cela ?
```

### bpt6k6209312q / physical page 18

Flags: potential_repeated_header. Operations: join_clear_line_end_hyphenation:1.

Raw:
```text
d.
Pour terminer notre programme nous irons chez un
grand chef Arabe, un descendant des premiers con- -
quérants, et je te montrerai ce que nous, les Français,
nous avons déjà fait en Tunisie pendant nos trente
années d'occupation. Ce programme te convient-il ?
Oui ? Alors, en route, pour le pays des Berbères !
— Où est-il ?
— Il est en Kabylie. Et il y a aussi des Berbères
dans la montagne de l'Aurès et dans les montagnes des
Kroumirie.
- Tiens,
```
Cleaned:
```text
d.
Pour terminer notre programme nous irons chez un
grand chef Arabe, un descendant des premiers conquérants, et je te montrerai ce que nous, les Français,
nous avons déjà fait en Tunisie pendant nos trente
années d'occupation. Ce programme te convient-il ?
Oui ? Alors, en route, pour le pays des Berbères !
— Où est-il ?
— Il est en Kabylie. Et il y a aussi des Berbères
dans la montagne de l'Aurès et dans les montagnes des
Kroumirie.
- Tiens, fit
```

### bpt6k6209312q / physical page 1

Flags: blank. Operations: none.

Raw:
```text
[empty]
```
Cleaned:
```text
[empty]
```

### bpt6k6209312q / physical page 2

Flags: blank. Operations: none.

Raw:
```text
[empty]
```
Cleaned:
```text
[empty]
```

## Page-level failures

None in this run.

## Flagged page index

- bpt6k6209312q / 1 (printed 'plat supérieur'): blank
- bpt6k6209312q / 2 (printed 'contreplat sup'): blank
- bpt6k6209312q / 3 (printed None): blank
- bpt6k6209312q / 5 (printed None): very_short
- bpt6k6209312q / 7 (printed None): blank
- bpt6k6209312q / 8 (printed None): very_short
- bpt6k6209312q / 10 (printed '6'): very_short
- bpt6k6209312q / 11 (printed '7'): potential_repeated_header
- bpt6k6209312q / 12 (printed '8'): potential_repeated_header
- bpt6k6209312q / 13 (printed '9'): potential_repeated_header
- bpt6k6209312q / 14 (printed '10'): potential_repeated_header
- bpt6k6209312q / 15 (printed '11'): blank
- bpt6k6209312q / 16 (printed '12'): very_short
- bpt6k6209312q / 17 (printed '13'): potential_repeated_header
- bpt6k6209312q / 18 (printed '14'): potential_repeated_header
- bpt6k6209312q / 19 (printed '15'): potential_repeated_header

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.
