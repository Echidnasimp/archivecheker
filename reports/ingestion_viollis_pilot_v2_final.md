# ALTO ingestion inspection

Generated 2026-12-03T19:37:33.380507+00:00.

Documents: bpt6k4802281g. Physical bounds: 1–60; global page cap: 60.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 60 |
| Newly retrieved/converted this run | 60 |
| Valid checkpoints resumed | 0 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 60 |
| Interrupted | False |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 60 |
| flagged_pages | 49 |
| raw_characters | 62836 |
| cleaned_characters | 62197 |
| raw_tokens | 9836 |
| cleaned_tokens | 9671 |
| changed_pages | 42 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 13 |
| very_short | 2 |
| table_like | 0 |
| unusually_fragmented | 0 |
| replacement_character | 0 |
| potential_repeated_header | 35 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k4802281g: notre tunisie': 20 page(s)
- 'bpt6k4802281g: la ville aux trois visages': 5 page(s)
- "bpt6k4802281g: l'islam, patrie des tunisiens": 4 page(s)
- 'bpt6k4802281g: le traité du bardo': 3 page(s)
- 'bpt6k4802281g: les tunisiens dépossédés': 3 page(s)
- 'bpt6k4802281g: introduction': 2 page(s)
- 'bpt6k4802281g: le problème des fonctionnaires': 2 page(s)
- 'bpt6k4802281g: andrée viollis': 1 page(s)
- 'bpt6k4802281g: aux editions de la n. r. f.': 1 page(s)
- 'bpt6k4802281g: du même auteur': 1 page(s)

### Footers

- 'bpt6k4802281g: 1. la tunisie, jean despois.': 1 page(s)
- 'bpt6k4802281g: agate gravée.': 1 page(s)
- 'bpt6k4802281g: arabe à jérusalem. mais le parti du destour (consti- -': 1 page(s)
- 'bpt6k4802281g: arabe, fondée dix ans plus tôt à paris par djemal': 1 page(s)
- "bpt6k4802281g: au bicot ». c'est tout juste si, grâce à notre cos- -": 1 page(s)
- "bpt6k4802281g: avions le pouvoir d'y remédier. comprenez-vous?": 1 page(s)
- 'bpt6k4802281g: blèmes et de conclure.': 1 page(s)
- 'bpt6k4802281g: ce sont ces éléments qui formèrent plus tard le': 1 page(s)
- 'bpt6k4802281g: comme à tolède, sont flanquées de petites colon- -': 1 page(s)
- 'bpt6k4802281g: commente les versets du coran.': 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 5
- join_clear_line_end_hyphenation:11: 1
- join_clear_line_end_hyphenation:2: 8
- join_clear_line_end_hyphenation:3: 8
- join_clear_line_end_hyphenation:4: 7
- join_clear_line_end_hyphenation:5: 5
- join_clear_line_end_hyphenation:6: 6
- join_clear_line_end_hyphenation:7: 1
- join_clear_line_end_hyphenation:8: 1
- preserve_french_inversion:1: 3
- preserve_grammatical_compound:1: 2

### bpt6k4802281g / physical page 17

Flags: none. Operations: join_clear_line_end_hyphenation:2.

Raw:
```text
et
les injures de la presse italienne domestiquée et
déchaînée et, à la fin de décembre 38, la dénon- -
ciation unilatérale par M. Mussolini des accords
qu'il avait signés avec M. Laval, le 7 janvier 35.
Accords, d'ailleurs, qui ne furent jamais ratifiés
par aucun des deux pays.
Ces revendications et ces menaces contre la
Tunisie eurent un premier et foudroyant résultat :
elles firent l'unité entre les éléments divers de cette
Tunisie.
Unité d'ab
```
Cleaned:
```text
et
les injures de la presse italienne domestiquée et
déchaînée et, à la fin de décembre 38, la dénonciation unilatérale par M. Mussolini des accords
qu'il avait signés avec M. Laval, le 7 janvier 35.
Accords, d'ailleurs, qui ne furent jamais ratifiés
par aucun des deux pays.
Ces revendications et ces menaces contre la
Tunisie eurent un premier et foudroyant résultat :
elles firent l'unité entre les éléments divers de cette
Tunisie.
Unité d'abord 
```

### bpt6k4802281g / physical page 18

Flags: potential_repeated_header. Operations: join_clear_line_end_hyphenation:2.

Raw:
```text
—
italiens. Ils se souvinrent tout à coup que leur
cœur, et plus encore leurs intérêts, étaient fran- -
çais.
Unité ensuite entre Français et Tunisiens. Ces
derniers, malgré doléances et rancœurs, comprirent
ce qu'ils perdraient avec la France. Car ils n'igno- -
rent pas les méthodes coloniales de l'Italie et le
rôle qu'y jouent la terreur et l'extermination.
Et l'on vit M. Antoine Gaudiani, vice-président
de la section française du Grand Conseil
```
Cleaned:
```text
—
italiens. Ils se souvinrent tout à coup que leur
cœur, et plus encore leurs intérêts, étaient français.
Unité ensuite entre Français et Tunisiens. Ces
derniers, malgré doléances et rancœurs, comprirent
ce qu'ils perdraient avec la France. Car ils n'igno- -
rent pas les méthodes coloniales de l'Italie et le
rôle qu'y jouent la terreur et l'extermination.
Et l'on vit M. Antoine Gaudiani, vice-président
de la section française du Grand Conseil, en
```

### bpt6k4802281g / physical page 19

Flags: none. Operations: join_clear_line_end_hyphenation:3.

Raw:
```text
INTRODUCTION
— 9 —
Toutefois, en dépit de cette touchante commu- -
nion, née du danger commun, mais peut-être pro- -
visoire entre Français et indigènes, les problèmes
tunisiens dont traite cette enquête n'en exigent pas
moins une solution qui doit être prompte.
Au lecteur d'apprécier l'importance de ces pro- -
blèmes et de conclure.
Février 1939. ANDRÉE VIOLLIS.
```
Cleaned:
```text
INTRODUCTION
— 9 —
Toutefois, en dépit de cette touchante communion, née du danger commun, mais peut-être provisoire entre Français et indigènes, les problèmes
tunisiens dont traite cette enquête n'en exigent pas
moins une solution qui doit être prompte.
Au lecteur d'apprécier l'importance de ces problèmes et de conclure.
Février 1939. ANDRÉE VIOLLIS.
```

### bpt6k4802281g / physical page 1

Flags: blank. Operations: none.

Raw:
```text
[empty]
```
Cleaned:
```text
[empty]
```

### bpt6k4802281g / physical page 2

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

- bpt6k4802281g / 1 (printed 'plat supérieur'): blank
- bpt6k4802281g / 2 (printed 'contreplat sup'): blank
- bpt6k4802281g / 3 (printed None): blank
- bpt6k4802281g / 4 (printed None): blank
- bpt6k4802281g / 5 (printed None): blank
- bpt6k4802281g / 6 (printed None): blank
- bpt6k4802281g / 7 (printed None): blank
- bpt6k4802281g / 8 (printed None): blank
- bpt6k4802281g / 9 (printed None): blank
- bpt6k4802281g / 10 (printed None): blank
- bpt6k4802281g / 11 (printed None): very_short, potential_repeated_header
- bpt6k4802281g / 13 (printed None): blank
- bpt6k4802281g / 14 (printed None): blank
- bpt6k4802281g / 15 (printed None): very_short
- bpt6k4802281g / 18 (printed '8'): potential_repeated_header
- bpt6k4802281g / 20 (printed '10'): blank
- bpt6k4802281g / 22 (printed '12'): potential_repeated_header
- bpt6k4802281g / 23 (printed '13'): potential_repeated_header
- bpt6k4802281g / 24 (printed '14'): potential_repeated_header
- bpt6k4802281g / 25 (printed '15'): potential_repeated_header
- bpt6k4802281g / 26 (printed '16'): potential_repeated_header
- bpt6k4802281g / 27 (printed '17'): potential_repeated_header
- bpt6k4802281g / 28 (printed '18'): potential_repeated_header
- bpt6k4802281g / 29 (printed '19'): potential_repeated_header
- bpt6k4802281g / 30 (printed '20'): potential_repeated_header
- bpt6k4802281g / 31 (printed '21'): potential_repeated_header
- bpt6k4802281g / 32 (printed '22'): potential_repeated_header
- bpt6k4802281g / 34 (printed '24'): potential_repeated_header
- bpt6k4802281g / 35 (printed '25'): potential_repeated_header
- bpt6k4802281g / 36 (printed '26'): potential_repeated_header
- bpt6k4802281g / 37 (printed '27'): potential_repeated_header
- bpt6k4802281g / 38 (printed '28'): potential_repeated_header
- bpt6k4802281g / 39 (printed '29'): potential_repeated_header
- bpt6k4802281g / 40 (printed '30'): potential_repeated_header
- bpt6k4802281g / 41 (printed '31'): potential_repeated_header
- bpt6k4802281g / 43 (printed '33'): potential_repeated_header
- bpt6k4802281g / 44 (printed '34'): potential_repeated_header
- bpt6k4802281g / 45 (printed '35'): potential_repeated_header
- bpt6k4802281g / 46 (printed '36'): potential_repeated_header
- bpt6k4802281g / 47 (printed '37'): potential_repeated_header
- bpt6k4802281g / 48 (printed '38'): potential_repeated_header
- bpt6k4802281g / 50 (printed '40'): potential_repeated_header
- bpt6k4802281g / 51 (printed '41'): potential_repeated_header
- bpt6k4802281g / 52 (printed '42'): potential_repeated_header
- bpt6k4802281g / 53 (printed '43'): potential_repeated_header
- bpt6k4802281g / 54 (printed '44'): potential_repeated_header
- bpt6k4802281g / 55 (printed '45'): potential_repeated_header
- bpt6k4802281g / 58 (printed '48'): potential_repeated_header
- bpt6k4802281g / 60 (printed '50'): potential_repeated_header

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.
