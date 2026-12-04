# ALTO ingestion inspection

Generated 2026-12-03T20:27:12.819711+00:00.

Documents: bpt6k112791m. Physical bounds: 1–last; global page cap: none.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 273 |
| Newly retrieved/converted this run | 128 |
| Valid checkpoints resumed | 145 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 0 |
| Interrupted | False |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 273 |
| flagged_pages | 211 |
| raw_characters | 499024 |
| cleaned_characters | 495620 |
| raw_tokens | 81032 |
| cleaned_tokens | 80164 |
| changed_pages | 241 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 7 |
| very_short | 3 |
| table_like | 3 |
| unusually_fragmented | 2 |
| replacement_character | 0 |
| potential_repeated_header | 198 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k112791m: la tunisie': 102 page(s)
- "bpt6k112791m: la situation de l'agriculture indigène": 25 page(s)
- 'bpt6k112791m: agriculture et industrie européennes': 16 page(s)
- 'bpt6k112791m: la situation commerciale': 16 page(s)
- 'bpt6k112791m: les impots et les douanes': 13 page(s)
- 'bpt6k112791m: les voies de communication et les ports': 9 page(s)
- "bpt6k112791m: des réformes a opérer dans l'intérêt du pays, etc.": 6 page(s)
- 'bpt6k112791m: le sol, le climat et la population': 5 page(s)
- "bpt6k112791m: les procédés d'exécution des travaux publics": 3 page(s)
- "bpt6k112791m: situation de l'industrie indigène": 3 page(s)

### Footers

- "bpt6k112791m: 'articles admis en franchise 192": 1 page(s)
- "bpt6k112791m: (1) les tableaux suivants, empruntés au mémoire de la société d'agi-ical- -": 1 page(s)
- "bpt6k112791m: (1) on verra plus 4oin que l'impôt dépasse souvent de beaucoup le dixième": 1 page(s)
- 'bpt6k112791m: (2) la méchia renferme environ 10 à 12 hectares.': 1 page(s)
- 'bpt6k112791m: (i) la ouiba vaut environ 40 litres.': 1 page(s)
- 'bpt6k112791m: (~olis 1)0$t~tux italiens if).000 – -': 1 page(s)
- "bpt6k112791m: .s'accumule et reste-enfermée jusqu'à ce qu'elle ait été absorbée": 1 page(s)
- "bpt6k112791m: 6° les kodous 7° les droits de douane à l'exportation et à l'im^": 1 page(s)
- 'bpt6k112791m: 85, le chiffre de dix-huit millions six cent mille francs.': 1 page(s)
- 'bpt6k112791m: a dunes \\de bizerte et autres 3,001) $': 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 28
- join_clear_line_end_hyphenation:2: 47
- join_clear_line_end_hyphenation:3: 58
- join_clear_line_end_hyphenation:4: 40
- join_clear_line_end_hyphenation:5: 31
- join_clear_line_end_hyphenation:6: 19
- join_clear_line_end_hyphenation:7: 13
- join_clear_line_end_hyphenation:8: 3
- join_clear_line_end_hyphenation:9: 2
- preserve_french_inversion:1: 3
- preserve_grammatical_compound:1: 7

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
- bpt6k112791m / 62 (printed '58'): potential_repeated_header
- bpt6k112791m / 63 (printed '59'): potential_repeated_header
- bpt6k112791m / 65 (printed '61'): potential_repeated_header
- bpt6k112791m / 66 (printed '62'): potential_repeated_header
- bpt6k112791m / 67 (printed '63'): potential_repeated_header
- bpt6k112791m / 68 (printed '64'): potential_repeated_header
- bpt6k112791m / 69 (printed '65'): potential_repeated_header
- bpt6k112791m / 71 (printed '67'): potential_repeated_header
- bpt6k112791m / 72 (printed '68'): potential_repeated_header
- bpt6k112791m / 73 (printed '69'): potential_repeated_header
- bpt6k112791m / 74 (printed '70'): potential_repeated_header
- bpt6k112791m / 75 (printed '71'): potential_repeated_header
- bpt6k112791m / 77 (printed '73'): potential_repeated_header
- bpt6k112791m / 78 (printed '74'): potential_repeated_header
- bpt6k112791m / 79 (printed '75'): potential_repeated_header
- bpt6k112791m / 80 (printed '76'): potential_repeated_header
- bpt6k112791m / 81 (printed '77'): potential_repeated_header
- bpt6k112791m / 82 (printed '78'): potential_repeated_header
- bpt6k112791m / 83 (printed '79'): potential_repeated_header
- bpt6k112791m / 84 (printed '80'): blank
- bpt6k112791m / 86 (printed '82'): potential_repeated_header
- bpt6k112791m / 87 (printed '83'): potential_repeated_header
- bpt6k112791m / 88 (printed '84'): potential_repeated_header
- bpt6k112791m / 89 (printed '85'): potential_repeated_header
- bpt6k112791m / 90 (printed '86'): potential_repeated_header
- bpt6k112791m / 91 (printed '87'): potential_repeated_header
- bpt6k112791m / 92 (printed '88'): potential_repeated_header
- bpt6k112791m / 93 (printed '89'): potential_repeated_header
- bpt6k112791m / 94 (printed '90'): potential_repeated_header
- bpt6k112791m / 95 (printed '91'): potential_repeated_header
- bpt6k112791m / 96 (printed '92'): potential_repeated_header
- bpt6k112791m / 98 (printed '94'): potential_repeated_header
- bpt6k112791m / 99 (printed '95'): potential_repeated_header
- bpt6k112791m / 100 (printed '96'): potential_repeated_header
- bpt6k112791m / 101 (printed '97'): potential_repeated_header
- bpt6k112791m / 102 (printed '98'): potential_repeated_header
- bpt6k112791m / 103 (printed '99'): potential_repeated_header
- bpt6k112791m / 104 (printed '100'): potential_repeated_header
- bpt6k112791m / 105 (printed '101'): potential_repeated_header
- bpt6k112791m / 106 (printed '102'): potential_repeated_header
- bpt6k112791m / 107 (printed '103'): potential_repeated_header
- bpt6k112791m / 108 (printed '104'): potential_repeated_header
- bpt6k112791m / 109 (printed '105'): potential_repeated_header
- bpt6k112791m / 110 (printed '106'): potential_repeated_header
- bpt6k112791m / 111 (printed '107'): potential_repeated_header
- bpt6k112791m / 112 (printed '108'): potential_repeated_header
- bpt6k112791m / 113 (printed '109'): potential_repeated_header
- bpt6k112791m / 114 (printed '110'): potential_repeated_header
- bpt6k112791m / 115 (printed '111'): potential_repeated_header
- bpt6k112791m / 116 (printed '112'): potential_repeated_header
- bpt6k112791m / 117 (printed '113'): potential_repeated_header
- bpt6k112791m / 118 (printed '114'): potential_repeated_header
- bpt6k112791m / 119 (printed '115'): potential_repeated_header
- bpt6k112791m / 120 (printed '116'): potential_repeated_header
- bpt6k112791m / 121 (printed '117'): potential_repeated_header
- bpt6k112791m / 123 (printed '119'): potential_repeated_header
- bpt6k112791m / 124 (printed '120'): potential_repeated_header
- bpt6k112791m / 125 (printed '121'): potential_repeated_header
- bpt6k112791m / 126 (printed '122'): potential_repeated_header
- bpt6k112791m / 128 (printed '124'): potential_repeated_header
- bpt6k112791m / 132 (printed '128'): potential_repeated_header
- bpt6k112791m / 134 (printed '130'): blank
- bpt6k112791m / 135 (printed '131'): potential_repeated_header
- bpt6k112791m / 136 (printed '132'): potential_repeated_header
- bpt6k112791m / 137 (printed '133'): potential_repeated_header
- bpt6k112791m / 138 (printed '134'): potential_repeated_header
- bpt6k112791m / 139 (printed '135'): potential_repeated_header
- bpt6k112791m / 140 (printed '136'): potential_repeated_header
- bpt6k112791m / 141 (printed '137'): potential_repeated_header
- bpt6k112791m / 142 (printed '138'): potential_repeated_header
- bpt6k112791m / 143 (printed '139'): potential_repeated_header
- bpt6k112791m / 144 (printed '140'): potential_repeated_header
- bpt6k112791m / 145 (printed '141'): potential_repeated_header
- bpt6k112791m / 146 (printed '142'): potential_repeated_header
- bpt6k112791m / 147 (printed '143'): potential_repeated_header
- bpt6k112791m / 148 (printed '144'): potential_repeated_header
- bpt6k112791m / 149 (printed '145'): potential_repeated_header
- bpt6k112791m / 151 (printed '147'): potential_repeated_header
- bpt6k112791m / 152 (printed '148'): potential_repeated_header
- bpt6k112791m / 153 (printed '149'): potential_repeated_header
- bpt6k112791m / 154 (printed '150'): potential_repeated_header
- bpt6k112791m / 155 (printed '151'): potential_repeated_header
- bpt6k112791m / 156 (printed '152'): potential_repeated_header
- bpt6k112791m / 157 (printed '153'): potential_repeated_header
- bpt6k112791m / 158 (printed '154'): potential_repeated_header
- bpt6k112791m / 159 (printed '155'): potential_repeated_header
- bpt6k112791m / 160 (printed '156'): potential_repeated_header
- bpt6k112791m / 161 (printed '157'): potential_repeated_header
- bpt6k112791m / 163 (printed '159'): potential_repeated_header
- bpt6k112791m / 164 (printed '160'): potential_repeated_header
- bpt6k112791m / 165 (printed '161'): potential_repeated_header
- bpt6k112791m / 166 (printed '162'): blank
- bpt6k112791m / 168 (printed '164'): potential_repeated_header
- bpt6k112791m / 169 (printed '165'): potential_repeated_header
- bpt6k112791m / 170 (printed '166'): potential_repeated_header
- bpt6k112791m / 171 (printed '167'): potential_repeated_header
- bpt6k112791m / 172 (printed '168'): potential_repeated_header
- bpt6k112791m / 173 (printed '169'): potential_repeated_header
- bpt6k112791m / 174 (printed '170'): potential_repeated_header
- bpt6k112791m / 175 (printed '171'): potential_repeated_header
- bpt6k112791m / 181 (printed '177'): potential_repeated_header
- bpt6k112791m / 182 (printed '178'): potential_repeated_header
- bpt6k112791m / 183 (printed '179'): potential_repeated_header
- bpt6k112791m / 184 (printed '180'): potential_repeated_header
- bpt6k112791m / 185 (printed '181'): potential_repeated_header
- bpt6k112791m / 186 (printed '182'): potential_repeated_header
- bpt6k112791m / 187 (printed '183'): potential_repeated_header
- bpt6k112791m / 188 (printed '184'): potential_repeated_header
- bpt6k112791m / 189 (printed '185'): potential_repeated_header
- bpt6k112791m / 190 (printed '186'): potential_repeated_header
- bpt6k112791m / 191 (printed '187'): potential_repeated_header
- bpt6k112791m / 192 (printed '188'): potential_repeated_header
- bpt6k112791m / 193 (printed '189'): potential_repeated_header
- bpt6k112791m / 194 (printed '190'): potential_repeated_header
- bpt6k112791m / 195 (printed '191'): table_like, unusually_fragmented, potential_repeated_header
- bpt6k112791m / 196 (printed '192'): potential_repeated_header
- bpt6k112791m / 197 (printed '193'): potential_repeated_header
- bpt6k112791m / 198 (printed '194'): blank
- bpt6k112791m / 199 (printed '195'): potential_repeated_header
- bpt6k112791m / 202 (printed '198'): potential_repeated_header
- bpt6k112791m / 203 (printed '199'): potential_repeated_header
- bpt6k112791m / 204 (printed '200'): potential_repeated_header
- bpt6k112791m / 205 (printed '201'): potential_repeated_header
- bpt6k112791m / 206 (printed '202'): potential_repeated_header
- bpt6k112791m / 208 (printed '204'): potential_repeated_header
- bpt6k112791m / 209 (printed '205'): potential_repeated_header
- bpt6k112791m / 210 (printed '206'): potential_repeated_header
- bpt6k112791m / 212 (printed '208'): potential_repeated_header
- bpt6k112791m / 213 (printed '209'): potential_repeated_header
- bpt6k112791m / 214 (printed '210'): potential_repeated_header
- bpt6k112791m / 215 (printed '211'): potential_repeated_header
- bpt6k112791m / 216 (printed '212'): potential_repeated_header
- bpt6k112791m / 217 (printed '213'): potential_repeated_header
- bpt6k112791m / 218 (printed '214'): potential_repeated_header
- bpt6k112791m / 221 (printed '217'): potential_repeated_header
- bpt6k112791m / 222 (printed '218'): potential_repeated_header
- bpt6k112791m / 223 (printed '219'): potential_repeated_header
- bpt6k112791m / 224 (printed '220'): blank
- bpt6k112791m / 225 (printed '221'): potential_repeated_header
- bpt6k112791m / 226 (printed '222'): potential_repeated_header
- bpt6k112791m / 227 (printed '223'): potential_repeated_header
- bpt6k112791m / 228 (printed '224'): potential_repeated_header
- bpt6k112791m / 229 (printed '225'): potential_repeated_header
- bpt6k112791m / 230 (printed '226'): potential_repeated_header
- bpt6k112791m / 232 (printed '228'): potential_repeated_header
- bpt6k112791m / 234 (printed '230'): potential_repeated_header
- bpt6k112791m / 236 (printed '232'): potential_repeated_header
- bpt6k112791m / 238 (printed '234'): potential_repeated_header
- bpt6k112791m / 244 (printed '240'): potential_repeated_header
- bpt6k112791m / 245 (printed '241'): potential_repeated_header
- bpt6k112791m / 246 (printed '242'): potential_repeated_header
- bpt6k112791m / 248 (printed '244'): potential_repeated_header
- bpt6k112791m / 250 (printed '246'): potential_repeated_header
- bpt6k112791m / 252 (printed '248'): potential_repeated_header
- bpt6k112791m / 253 (printed '249'): potential_repeated_header
- bpt6k112791m / 254 (printed '250'): potential_repeated_header
- bpt6k112791m / 255 (printed '251'): potential_repeated_header
- bpt6k112791m / 256 (printed '252'): potential_repeated_header
- bpt6k112791m / 257 (printed '253'): potential_repeated_header
- bpt6k112791m / 258 (printed '254'): potential_repeated_header
- bpt6k112791m / 260 (printed '256'): potential_repeated_header
- bpt6k112791m / 261 (printed None): very_short
- bpt6k112791m / 262 (printed None): blank
- bpt6k112791m / 264 (printed '258'): potential_repeated_header
- bpt6k112791m / 265 (printed '259'): potential_repeated_header
- bpt6k112791m / 268 (printed '262'): potential_repeated_header
- bpt6k112791m / 269 (printed '263'): potential_repeated_header
- bpt6k112791m / 270 (printed '264'): potential_repeated_header
- bpt6k112791m / 272 (printed None): table_like
- bpt6k112791m / 273 (printed None): table_like

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.
