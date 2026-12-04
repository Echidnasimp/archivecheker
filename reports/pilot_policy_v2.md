# Pilot policy v2 — physical completeness and prose OCR

Effective for corrective Phase 1B-R, 1 December 2026 (Europe/Paris).
Policy ID: `pilot-v2.0`. This explicitly replaces the acceptance policy, not the
historical v1 result. Existing reports, pilots and v1 gate evidence are immutable.
The original `pilot_validation.evaluate_pilot` implementation remains unchanged.

## Classification and evidence

Every requested physical page has a classification and a recorded reason:

- `body_prose`: substantive prose confirmed by scan review and readable OCR.
- `front_matter`: cover, title, contents/publisher matter, or a confirmed blank leaf.
  A blank leaf after the body starts uses this category with explicit subtype
  `blank_leaf`; it is never labelled an illustration merely because OCR is empty.
- `illustration_or_caption`: scan-confirmed map, plate, illustration or caption-only page.
- `empty_or_unreadable_body`: a scan contains body prose but its OCR is blank, short,
  or unreadable. Such pages count against the prose-OCR gate.

For pilots, all 60 scans are reviewed to establish the physical/prose denominators.
Each annotation records the physical page, page URL, scan API URL/provenance hash,
review method and justification. In particular every blank/short page after the
body begins requires scan evidence. Missing scans cannot establish a classification
or a pass. Raw OCR and archival page records are retained for all classes.

## Independent gates

1. All 60 physical pages are accounted for: a successful page record or an explicit
   page-level API failure. Missing/unattempted pages are not API failures.
2. Zero unrecovered API failures; all requested pages therefore have successful records
   before a pilot passes.
3. At least 30 pages are usable `body_prose` pages.
4. At least 90% of scan-confirmed prose pages have nonblank, non-short OCR. Denominator:
   `body_prose + empty_or_unreadable_body`; covers, front matter, illustrations/captions
   and confirmed blank leaves are excluded from this fraction, never from the archive.
   Short retains the existing threshold: fewer than 100 stripped characters OR 20 words.
5. A deterministic sample of at least ten body-prose pages is reviewed for readability
   and reading order. Select ten evenly spaced rounded indices across ordered body
   pages (including first/last), with additional suspicious pages allowed. Record the
   exact sample, content hash and explicit manual judgments. No inference from counts
   substitutes for this review.
6. Reviewed hyphen joins show no systematic false-joining pattern. Review contextual
   applied joins on deterministic pages across the pilot and grammatical-hyphen cases;
   record incorrect and uncertain cases honestly. A semantic criterion without review
   is incomplete, never an automatic pass.

Annotations and manual reviews bind to the exact archival JSONL SHA-256. Scan evidence
is explicit, not inferred from the absence of OCR. A failed gate stops full ingestion;
no lock manifest is written for an incomplete or systematically unreadable corpus.

## Corrected processing, preserved evidence

Cleaning version `1br.2` preserves French inversion (`voyons-nous`, `a-t-il`), while
still joining clear word fragments such as `habi-` + `tants`. It does not repair OCR
spelling. Existing `1a.1` raw/cleaned pilot data is never rewritten. New v2 directories
are seeded with copies of existing checkpoints and reuse verified cached ALTO.
Versioned regeneration happens only in those new directories.

Offline clients ignore HTTP proxy environment settings. Raw scans/ALTO remain in the
ignored cache. Full archival outputs and the separate retrieval view remain ignored.
The future indexing version removes only document-specific manually approved boundary
lines; an ordinary repeated body line is retained. Every exclusion and removed line
is recorded separately, preserving page identity and archival text.

The selected sources are a bounded corpus of French published perspectives on Tunisia
during the colonial period, not balanced historical coverage. Catalogue public-domain
statements do not independently establish all Gallica reuse conditions.

The development review also exposed grammatical compounds `celui-là` and `eux-mêmes`.
Version `1br.2` preserves their lexical hyphens with a general demonstrative/reflexive
rule. Intermediate `1br.1` review findings are recorded in the new hyphenation report;
no old experiment or individual historical word was rewritten to hide an error.
