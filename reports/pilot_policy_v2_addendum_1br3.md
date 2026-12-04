# Policy v2 processing addendum — 3 December 2026

The acceptance gates in `pilot_policy_v2.md` are unchanged. The final processing
versions are now `1br.3` (cleaning) and `1br.index3` (index view).

The extended contextual review found that lexical French spatial compounds also
need their grammatical hyphen: `au- -` + newline + `dessous` must be `au-dessous`,
not `audessous`. A general spatial-compound rule now preserves these hyphens,
alongside the inversion, demonstrative and reflexive rules. It does not repair OCR
spelling. A control test preserves normal joining in `au-` + `teur` → `auteur`.

New final pilot directories are used for regeneration from cache. Historical v1
reports, raw/cleaned pilot evidence, and intermediate v2 artifacts remain available.
No old result is reinterpreted as a v2 pass. Only reviewed, content-bound final
artifacts can pass v2 and authorize complete ingestion.
