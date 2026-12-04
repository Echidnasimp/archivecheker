# Index policy v2.1 — independent lexical normalization

This policy applies only to the derived index. The archival cleaner remains **1br.3**;
all original JSONL, cached ALTO, scans, contact sheets and historical evidence remain
immutable. Historical `evaluate_pilot_v2` and its failed full-document results are unchanged.

## Transformation

`INDEX_NORMALIZATION_VERSION = "1br.index4"`. Read `raw_text`, never archival `cleaned_text`.
Normalize Unicode NFC and nonbreaking spaces. Detect alphabetic line-end hyphen candidates,
including duplicated OCR hyphens, apostrophized words, internal compounds and multi-break
words. Independently check every alphabetic-to-alphabetic boundary for detector coverage;
uncovered candidates raise an error instead of being silently ignored. Digit/layout-only
breaks remain unchanged. Preserve all letters, accents and case; do no spelling correction.
Source offsets refer explicitly to the NFC/space-normalized raw representation.

Pin **wordfreq==3.1.1**, language **fr**, wordlist **large**. Record the French lexicon
file SHA-256, dependency-lock SHA-256 and implementation hashes. Compare the package's
casefolded Zipf frequency of the joined form with that of the hyphenated form:

- minimum winner score: **2.0**;
- minimum winning margin: **0.6** Zipf units;
- joined winner: join only the line-break boundaries, retaining pre-existing token hyphens;
- hyphenated winner: retain a single hyphen, collapsing the duplicated OCR separator;
- neither confident: retain a single hyphen and record **unresolved**;
- the existing clear French inversion/grammatical preservation rules take precedence.

This is a general lexical rule. The normalizer contains no corpus-specific correction
list. Manual review fixtures and known-error checks are evidence, not transformation
exceptions. Every decision records ARK/page, exact normalized source fragment and offsets,
context, result, category, both scores, thresholds and normalization version.

**wordfreq is not a compound dictionary.** Its hyphenated-form score estimates multi-token
frequency and can prefer fragments such as `sur-tout`, `par-fois` or `main-tient`. Those
preferences do not certify a lexical compound. Retention is intentionally fail-closed:
all retained occurrences are flagged `retained_hyphenation`; uncertain ones additionally
carry `unresolved_hyphenation`. Manual review may accept retention without declaring the
word lexically correct. It never silently replaces the retained text with a guessed word.

## Evidence reuse and gates

Hash-bind the original corpus, run receipts, scan decisions/provenance, classifications,
prose review, historical gate and document-specific header approvals. Revalidate cached
ALTO and scan provenance offline. Reuse the completed scan/prose review after these
checks; do not redo ingestion or the 28-sheet scan review.

Recompute all historical nonhyphen v2 gates unchanged. Add separate v2.1 requirements:

1. Exact corpus, policy, dependency and decision-ledger binding.
2. All preserved and unresolved occurrences manually reviewed with context.
3. Twenty deterministic evenly spaced transformation decisions per document, or every
   decision if fewer than twenty exist, manually reviewed.
4. No false concatenation observed in that required scope; an observed false join fails.
5. All known historical false joins corrected, including the eleven Lanessan compounds
   and Viollis `dix-sept` and `salaire-record`.

Unreviewed unresolved cases fail the gate. Reviewed unresolved cases remain unresolved,
flagged and traceable; review is not an assertion of zero OCR errors. The review does not
establish that every unsampled automatic join is perfect. The resulting corpus is ready
for subsequent retrieval **evaluation**, subject to these explicit limitations.

## Export and lock

Index only the same 542 scan-classified usable prose pages; retain every physical page
in the archival export and record exclusions separately. Reuse the original conservative
header rules with current exact boundary frequencies. Record every removed line with its
index-normalized line number and approval ID. Preserve both version fields explicitly:
`archival_cleaning_version` and `index_normalization_version`.

Evaluate every document and prepare all exports in memory before publication. Stage the
versioned export directory with durable atomic file writes. Rename the completed bundle,
then exclusively publish the real official manifest as the atomic commit point. A reader
must require the official manifest; a pre-manifest directory is not a corpus lock. Handled
publication errors/interruption roll back the unpublished bundle. An abrupt process/host
failure between directory rename and manifest publication could leave an orphan directory,
which reruns refuse to overwrite; it is not an official lock.

Offline verification replays dependency policy, input/scan provenance, decisions, quality
gates, index partition, header removals and every output byte. It checks manifest content
and implementation hashes without rewriting evidence or outputs. No embeddings, search
engine, database, API service, LLM or frontend belongs to this phase.
