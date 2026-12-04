# ALTO ingestion inspection

Generated 2026-12-03T21:24:14.212675+00:00.

Documents: bpt6k4802281g. Physical bounds: 1–last; global page cap: none.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 226 |
| Newly retrieved/converted this run | 166 |
| Valid checkpoints resumed | 60 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 0 |
| Interrupted | False |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 226 |
| flagged_pages | 195 |
| raw_characters | 280285 |
| cleaned_characters | 277203 |
| raw_tokens | 44270 |
| cleaned_tokens | 43461 |
| changed_pages | 191 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 22 |
| very_short | 3 |
| table_like | 2 |
| unusually_fragmented | 0 |
| replacement_character | 0 |
| potential_repeated_header | 170 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k4802281g: notre tunisie': 86 page(s)
- 'bpt6k4802281g: deux oasis et une mine': 6 page(s)
- 'bpt6k4802281g: les italiens en tunisie': 6 page(s)
- "bpt6k4802281g: l'eau et la défense contre l'italie": 5 page(s)
- 'bpt6k4802281g: la ville aux trois visages': 5 page(s)
- 'bpt6k4802281g: union des races opposée au racisme': 5 page(s)
- 'bpt6k4802281g: au tribunal militaire de tunis': 4 page(s)
- 'bpt6k4802281g: béja, fief des prépondérants': 4 page(s)
- 'bpt6k4802281g: ce qui est fait. ce qui reste a faire': 4 page(s)
- 'bpt6k4802281g: conclusions': 4 page(s)

### Footers

- 'bpt6k4802281g: 1. cet état de siège fut, en effet, levé quelques jours plus tard,': 1 page(s)
- 'bpt6k4802281g: 1. la tunisie, jean despois.': 1 page(s)
- 'bpt6k4802281g: a tozeur même, la plupart des habitants pos- -': 1 page(s)
- 'bpt6k4802281g: adopter les moyens agressifs et grossiers dont usent,': 1 page(s)
- "bpt6k4802281g: affaires étrangères qui a l'habitude de la capitulation.": 1 page(s)
- 'bpt6k4802281g: agate gravée.': 1 page(s)
- "bpt6k4802281g: agents provocateurs et son but était-il d'obtenir la": 1 page(s)
- 'bpt6k4802281g: aggravée par la chaleur, la broncho-pneumonie, la': 1 page(s)
- 'bpt6k4802281g: agite une barbe vindicative.': 1 page(s)
- 'bpt6k4802281g: agresseurs ? mystère.': 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 19
- join_clear_line_end_hyphenation:11: 1
- join_clear_line_end_hyphenation:2: 31
- join_clear_line_end_hyphenation:3: 29
- join_clear_line_end_hyphenation:4: 25
- join_clear_line_end_hyphenation:5: 35
- join_clear_line_end_hyphenation:6: 27
- join_clear_line_end_hyphenation:7: 12
- join_clear_line_end_hyphenation:8: 9
- join_clear_line_end_hyphenation:9: 3
- preserve_french_inversion:1: 5
- preserve_grammatical_compound:1: 5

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
- bpt6k4802281g / 57 (printed '47'): potential_repeated_header
- bpt6k4802281g / 58 (printed '48'): potential_repeated_header
- bpt6k4802281g / 59 (printed '49'): potential_repeated_header
- bpt6k4802281g / 60 (printed '50'): potential_repeated_header
- bpt6k4802281g / 61 (printed '51'): potential_repeated_header
- bpt6k4802281g / 62 (printed '52'): potential_repeated_header
- bpt6k4802281g / 63 (printed '53'): potential_repeated_header
- bpt6k4802281g / 65 (printed '55'): potential_repeated_header
- bpt6k4802281g / 66 (printed '56'): potential_repeated_header
- bpt6k4802281g / 67 (printed '57'): potential_repeated_header
- bpt6k4802281g / 68 (printed '58'): potential_repeated_header
- bpt6k4802281g / 69 (printed '59'): potential_repeated_header
- bpt6k4802281g / 70 (printed '60'): potential_repeated_header
- bpt6k4802281g / 71 (printed '61'): potential_repeated_header
- bpt6k4802281g / 73 (printed '63'): potential_repeated_header
- bpt6k4802281g / 74 (printed '64'): potential_repeated_header
- bpt6k4802281g / 75 (printed '65'): potential_repeated_header
- bpt6k4802281g / 76 (printed '66'): potential_repeated_header
- bpt6k4802281g / 78 (printed '68'): potential_repeated_header
- bpt6k4802281g / 79 (printed '69'): potential_repeated_header
- bpt6k4802281g / 80 (printed '70'): potential_repeated_header
- bpt6k4802281g / 81 (printed '71'): potential_repeated_header
- bpt6k4802281g / 82 (printed '72'): potential_repeated_header
- bpt6k4802281g / 84 (printed '74'): potential_repeated_header
- bpt6k4802281g / 85 (printed '75'): potential_repeated_header
- bpt6k4802281g / 86 (printed '76'): potential_repeated_header
- bpt6k4802281g / 87 (printed '77'): potential_repeated_header
- bpt6k4802281g / 88 (printed '78'): potential_repeated_header
- bpt6k4802281g / 89 (printed '79'): potential_repeated_header
- bpt6k4802281g / 90 (printed '80'): potential_repeated_header
- bpt6k4802281g / 91 (printed '81'): potential_repeated_header
- bpt6k4802281g / 93 (printed '83'): potential_repeated_header
- bpt6k4802281g / 94 (printed '84'): potential_repeated_header
- bpt6k4802281g / 95 (printed '85'): potential_repeated_header
- bpt6k4802281g / 96 (printed '86'): potential_repeated_header
- bpt6k4802281g / 97 (printed '87'): potential_repeated_header
- bpt6k4802281g / 98 (printed '88'): potential_repeated_header
- bpt6k4802281g / 99 (printed '89'): potential_repeated_header
- bpt6k4802281g / 100 (printed '90'): potential_repeated_header
- bpt6k4802281g / 102 (printed '92'): potential_repeated_header
- bpt6k4802281g / 103 (printed '93'): potential_repeated_header
- bpt6k4802281g / 104 (printed '94'): potential_repeated_header
- bpt6k4802281g / 105 (printed '95'): potential_repeated_header
- bpt6k4802281g / 106 (printed '96'): potential_repeated_header
- bpt6k4802281g / 107 (printed '97'): potential_repeated_header
- bpt6k4802281g / 109 (printed '99'): potential_repeated_header
- bpt6k4802281g / 110 (printed '100'): potential_repeated_header
- bpt6k4802281g / 111 (printed '101'): potential_repeated_header
- bpt6k4802281g / 112 (printed '102'): potential_repeated_header
- bpt6k4802281g / 113 (printed '103'): potential_repeated_header
- bpt6k4802281g / 114 (printed '104'): potential_repeated_header
- bpt6k4802281g / 116 (printed '106'): potential_repeated_header
- bpt6k4802281g / 117 (printed '107'): potential_repeated_header
- bpt6k4802281g / 118 (printed '108'): potential_repeated_header
- bpt6k4802281g / 119 (printed '109'): potential_repeated_header
- bpt6k4802281g / 120 (printed '110'): potential_repeated_header
- bpt6k4802281g / 121 (printed '111'): potential_repeated_header
- bpt6k4802281g / 122 (printed '112'): potential_repeated_header
- bpt6k4802281g / 123 (printed '113'): potential_repeated_header
- bpt6k4802281g / 124 (printed '114'): potential_repeated_header
- bpt6k4802281g / 126 (printed '116'): potential_repeated_header
- bpt6k4802281g / 127 (printed '117'): potential_repeated_header
- bpt6k4802281g / 128 (printed '118'): potential_repeated_header
- bpt6k4802281g / 129 (printed '119'): potential_repeated_header
- bpt6k4802281g / 130 (printed '120'): potential_repeated_header
- bpt6k4802281g / 131 (printed '121'): potential_repeated_header
- bpt6k4802281g / 133 (printed '123'): potential_repeated_header
- bpt6k4802281g / 134 (printed '124'): potential_repeated_header
- bpt6k4802281g / 135 (printed '125'): potential_repeated_header
- bpt6k4802281g / 136 (printed '126'): potential_repeated_header
- bpt6k4802281g / 137 (printed '127'): potential_repeated_header
- bpt6k4802281g / 138 (printed '128'): potential_repeated_header
- bpt6k4802281g / 139 (printed '129'): potential_repeated_header
- bpt6k4802281g / 141 (printed '131'): potential_repeated_header
- bpt6k4802281g / 142 (printed '132'): potential_repeated_header
- bpt6k4802281g / 143 (printed '133'): potential_repeated_header
- bpt6k4802281g / 144 (printed '134'): potential_repeated_header
- bpt6k4802281g / 145 (printed '135'): potential_repeated_header
- bpt6k4802281g / 146 (printed '136'): potential_repeated_header
- bpt6k4802281g / 147 (printed '137'): potential_repeated_header
- bpt6k4802281g / 149 (printed '139'): potential_repeated_header
- bpt6k4802281g / 150 (printed '140'): potential_repeated_header
- bpt6k4802281g / 151 (printed '141'): potential_repeated_header
- bpt6k4802281g / 152 (printed '142'): potential_repeated_header
- bpt6k4802281g / 153 (printed '143'): potential_repeated_header
- bpt6k4802281g / 154 (printed '144'): potential_repeated_header
- bpt6k4802281g / 155 (printed '145'): potential_repeated_header
- bpt6k4802281g / 158 (printed '148'): potential_repeated_header
- bpt6k4802281g / 160 (printed '150'): potential_repeated_header
- bpt6k4802281g / 162 (printed '152'): potential_repeated_header
- bpt6k4802281g / 165 (printed '155'): potential_repeated_header
- bpt6k4802281g / 166 (printed '156'): potential_repeated_header
- bpt6k4802281g / 167 (printed '157'): potential_repeated_header
- bpt6k4802281g / 168 (printed '158'): potential_repeated_header
- bpt6k4802281g / 169 (printed '159'): potential_repeated_header
- bpt6k4802281g / 170 (printed '160'): potential_repeated_header
- bpt6k4802281g / 171 (printed '161'): potential_repeated_header
- bpt6k4802281g / 172 (printed '162'): potential_repeated_header
- bpt6k4802281g / 173 (printed '163'): potential_repeated_header
- bpt6k4802281g / 175 (printed '165'): potential_repeated_header
- bpt6k4802281g / 176 (printed '166'): potential_repeated_header
- bpt6k4802281g / 177 (printed '167'): potential_repeated_header
- bpt6k4802281g / 178 (printed '168'): potential_repeated_header
- bpt6k4802281g / 179 (printed '169'): potential_repeated_header
- bpt6k4802281g / 180 (printed '170'): potential_repeated_header
- bpt6k4802281g / 181 (printed '171'): potential_repeated_header
- bpt6k4802281g / 182 (printed '172'): potential_repeated_header
- bpt6k4802281g / 183 (printed '173'): potential_repeated_header
- bpt6k4802281g / 185 (printed '175'): potential_repeated_header
- bpt6k4802281g / 186 (printed '176'): potential_repeated_header
- bpt6k4802281g / 187 (printed '177'): potential_repeated_header
- bpt6k4802281g / 188 (printed '178'): potential_repeated_header
- bpt6k4802281g / 189 (printed '179'): potential_repeated_header
- bpt6k4802281g / 190 (printed '180'): potential_repeated_header
- bpt6k4802281g / 191 (printed '181'): potential_repeated_header
- bpt6k4802281g / 192 (printed '182'): potential_repeated_header
- bpt6k4802281g / 193 (printed '183'): potential_repeated_header
- bpt6k4802281g / 194 (printed '184'): potential_repeated_header
- bpt6k4802281g / 195 (printed '185'): potential_repeated_header
- bpt6k4802281g / 197 (printed '187'): potential_repeated_header
- bpt6k4802281g / 198 (printed '188'): potential_repeated_header
- bpt6k4802281g / 199 (printed '189'): potential_repeated_header
- bpt6k4802281g / 200 (printed '190'): potential_repeated_header
- bpt6k4802281g / 201 (printed '191'): potential_repeated_header
- bpt6k4802281g / 202 (printed '192'): potential_repeated_header
- bpt6k4802281g / 203 (printed '193'): potential_repeated_header
- bpt6k4802281g / 204 (printed '194'): potential_repeated_header
- bpt6k4802281g / 206 (printed '196'): potential_repeated_header
- bpt6k4802281g / 207 (printed '197'): potential_repeated_header
- bpt6k4802281g / 208 (printed '198'): potential_repeated_header
- bpt6k4802281g / 209 (printed '199'): potential_repeated_header
- bpt6k4802281g / 210 (printed '200'): potential_repeated_header
- bpt6k4802281g / 211 (printed '201'): potential_repeated_header
- bpt6k4802281g / 212 (printed '202'): potential_repeated_header
- bpt6k4802281g / 213 (printed '203'): potential_repeated_header
- bpt6k4802281g / 214 (printed '204'): potential_repeated_header
- bpt6k4802281g / 215 (printed '205'): table_like
- bpt6k4802281g / 216 (printed '206'): table_like, potential_repeated_header
- bpt6k4802281g / 217 (printed None): very_short
- bpt6k4802281g / 218 (printed None): blank
- bpt6k4802281g / 219 (printed None): blank
- bpt6k4802281g / 220 (printed None): blank
- bpt6k4802281g / 221 (printed None): blank
- bpt6k4802281g / 222 (printed None): blank
- bpt6k4802281g / 223 (printed None): blank
- bpt6k4802281g / 224 (printed None): blank
- bpt6k4802281g / 225 (printed 'contreplat inf'): blank
- bpt6k4802281g / 226 (printed 'plat inférieur'): blank

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.
