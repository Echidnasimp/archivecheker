# ALTO ingestion inspection

Generated 2026-12-03T20:45:47.575462+00:00.

Documents: bpt6k6209312q. Physical bounds: 1–last; global page cap: none.

| Run measurement | Count |
| --- | ---: |
| Pages considered/attempted (including resume checks) | 126 |
| Newly retrieved/converted this run | 66 |
| Valid checkpoints resumed | 60 |
| Page-level failures this run | 0 |
| Corrupt/stale checkpoints quarantined | 0 |
| Interrupted | False |

Newly retrieved means converted from a verified response, possibly already cached; it does not assert a new network download. The export contains all valid checkpoints in this output directory, including earlier runs.

| Export measurement | Count |
| --- | ---: |
| completed_pages | 126 |
| flagged_pages | 116 |
| raw_characters | 117280 |
| cleaned_characters | 117083 |
| raw_tokens | 19517 |
| cleaned_tokens | 19467 |
| changed_pages | 37 |

Tokens are Unicode word tokens (the same regex as the cleaning inspector), not model tokens. Counts include headers/footers because no repeated text is removed.

## Quality flags

| Flag | Pages |
| --- | ---: |
| blank | 20 |
| very_short | 14 |
| table_like | 1 |
| unusually_fragmented | 2 |
| replacement_character | 0 |
| potential_repeated_header | 80 |
| potential_repeated_footer | 0 |

Blank: whitespace only. Very short: nonblank and fewer than 100 stripped characters or 20 words. Table-like: at least four nonempty lines and either 25% numeric nonspace characters or 60% of lines with two numeric positions. Unusually fragmented: at least 20 words and fragment ratio >8%. These are review flags, not definitive OCR accuracy scores.

## Frequent candidate headers and footers

Candidates come from the first/last two nonempty lines with at least four letters and at most 100 characters. Exact case-folded matches on at least three distinct pages in the same document are flagged, never removed. Running OCR errors can obscure repeats; ordinary prose at page boundaries can be a false positive.

### Headers

- 'bpt6k6209312q: tunisie': 39 page(s)
- 'bpt6k6209312q: les arabes': 13 page(s)
- 'bpt6k6209312q: carthage': 6 page(s)
- 'bpt6k6209312q: les berbères': 6 page(s)
- 'bpt6k6209312q: rome': 5 page(s)
- 'bpt6k6209312q: conclusion': 4 page(s)
- 'bpt6k6209312q: une promenade dans le sud': 4 page(s)
- 'bpt6k6209312q: le djerid-les oasis de tozeur': 3 page(s)
- 'bpt6k6209312q: le djerid—les oasis de tozeur': 2 page(s)
- 'bpt6k6209312q: "les beaux voyages"': 1 page(s)

### Footers

- 'bpt6k6209312q: - mon petit oncle, fit-il, écoute, je te demande': 1 page(s)
- 'bpt6k6209312q: 1 dix francs.': 1 page(s)
- 'bpt6k6209312q: 1 voir plus loin.': 1 page(s)
- 'bpt6k6209312q: 3 rue diderot, vincennes': 1 page(s)
- 'bpt6k6209312q: accrochés pour ainsi dire, aux flancs des collines,': 1 page(s)
- 'bpt6k6209312q: afrique, une commission chargée de veiller à ce': 1 page(s)
- "bpt6k6209312q: ajoutez à cela le plaisir qu'on éprouve à goûter": 1 page(s)
- 'bpt6k6209312q: allons ! faisons encore un effort pour le croire.': 1 page(s)
- 'bpt6k6209312q: alors ibn-toumert fit appeler tous les gens de la': 1 page(s)
- 'bpt6k6209312q: amphitheatre romain de 60,000 places de el djem (238 av. j-c.).': 1 page(s)

## Cleaning and representative raw / cleaned examples

Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase line-end hyphen joining are applied. Known compound prefixes and ambiguous cases are preserved. No spelling correction or header/footer removal is performed. Raw text and physical page identity remain in every record.

Operation counts (number of pages with that exact operation):

- join_clear_line_end_hyphenation:1: 27
- join_clear_line_end_hyphenation:2: 7
- join_clear_line_end_hyphenation:3: 2
- preserve_grammatical_compound:1: 3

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

### bpt6k6209312q / physical page 20

Flags: potential_repeated_header. Operations: join_clear_line_end_hyphenation:1.

Raw:
```text
a langue uniquement parlée par les indigènes et ils
éprouvèrent une certaine surprise lorsqu'ils con- -
statèrent qu'en Kabylie, le langage était tout différent.
Leur surprise se fit plus grande encore lorsqu'ils
retrouvèrent le même idiome dans des villages très
éloignés, et cette surprise devint la stupeur lorsqu'ils
entendirent les Touaregs du désert s'exprimer avec les
mêmes mots.
Ils apprirent bien vite que la langue arabe n'est pas
le langa
```
Cleaned:
```text
a langue uniquement parlée par les indigènes et ils
éprouvèrent une certaine surprise lorsqu'ils constatèrent qu'en Kabylie, le langage était tout différent.
Leur surprise se fit plus grande encore lorsqu'ils
retrouvèrent le même idiome dans des villages très
éloignés, et cette surprise devint la stupeur lorsqu'ils
entendirent les Touaregs du désert s'exprimer avec les
mêmes mots.
Ils apprirent bien vite que la langue arabe n'est pas
le langage u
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
- bpt6k6209312q / 20 (printed '16'): potential_repeated_header
- bpt6k6209312q / 21 (printed '17'): potential_repeated_header
- bpt6k6209312q / 22 (printed '18'): potential_repeated_header
- bpt6k6209312q / 23 (printed '19'): potential_repeated_header
- bpt6k6209312q / 24 (printed '20'): potential_repeated_header
- bpt6k6209312q / 25 (printed '21'): very_short
- bpt6k6209312q / 26 (printed '22'): blank
- bpt6k6209312q / 27 (printed '23'): potential_repeated_header
- bpt6k6209312q / 28 (printed '24'): potential_repeated_header
- bpt6k6209312q / 30 (printed '26'): potential_repeated_header
- bpt6k6209312q / 31 (printed '27'): potential_repeated_header
- bpt6k6209312q / 32 (printed '28'): potential_repeated_header
- bpt6k6209312q / 33 (printed '29'): potential_repeated_header
- bpt6k6209312q / 34 (printed '30'): potential_repeated_header
- bpt6k6209312q / 35 (printed '31'): blank
- bpt6k6209312q / 36 (printed '32'): very_short
- bpt6k6209312q / 37 (printed '33'): potential_repeated_header
- bpt6k6209312q / 38 (printed '34'): potential_repeated_header
- bpt6k6209312q / 39 (printed '35'): potential_repeated_header
- bpt6k6209312q / 40 (printed '36'): potential_repeated_header
- bpt6k6209312q / 41 (printed '37'): potential_repeated_header
- bpt6k6209312q / 42 (printed '38'): potential_repeated_header
- bpt6k6209312q / 43 (printed '39'): potential_repeated_header
- bpt6k6209312q / 44 (printed '40'): potential_repeated_header
- bpt6k6209312q / 45 (printed '41'): very_short
- bpt6k6209312q / 46 (printed '42'): blank
- bpt6k6209312q / 47 (printed '43'): potential_repeated_header
- bpt6k6209312q / 48 (printed '44'): potential_repeated_header
- bpt6k6209312q / 49 (printed '45'): potential_repeated_header
- bpt6k6209312q / 50 (printed '46'): potential_repeated_header
- bpt6k6209312q / 51 (printed '47'): potential_repeated_header
- bpt6k6209312q / 52 (printed '48'): potential_repeated_header
- bpt6k6209312q / 53 (printed '49'): potential_repeated_header
- bpt6k6209312q / 54 (printed '50'): potential_repeated_header
- bpt6k6209312q / 55 (printed '51'): blank
- bpt6k6209312q / 56 (printed '52'): very_short
- bpt6k6209312q / 57 (printed '53'): potential_repeated_header
- bpt6k6209312q / 58 (printed '54'): potential_repeated_header
- bpt6k6209312q / 59 (printed '55'): potential_repeated_header
- bpt6k6209312q / 60 (printed '56'): potential_repeated_header
- bpt6k6209312q / 61 (printed '57'): potential_repeated_header
- bpt6k6209312q / 63 (printed '59'): potential_repeated_header
- bpt6k6209312q / 64 (printed '60'): potential_repeated_header
- bpt6k6209312q / 65 (printed '61'): very_short
- bpt6k6209312q / 66 (printed '62'): blank
- bpt6k6209312q / 67 (printed '63'): potential_repeated_header
- bpt6k6209312q / 68 (printed '64'): potential_repeated_header
- bpt6k6209312q / 69 (printed '65'): potential_repeated_header
- bpt6k6209312q / 70 (printed '66'): potential_repeated_header
- bpt6k6209312q / 71 (printed '67'): potential_repeated_header
- bpt6k6209312q / 72 (printed '68'): potential_repeated_header
- bpt6k6209312q / 73 (printed '69'): potential_repeated_header
- bpt6k6209312q / 74 (printed '70'): potential_repeated_header
- bpt6k6209312q / 75 (printed '71'): blank
- bpt6k6209312q / 76 (printed '72'): very_short
- bpt6k6209312q / 77 (printed '73'): potential_repeated_header
- bpt6k6209312q / 79 (printed '75'): potential_repeated_header
- bpt6k6209312q / 80 (printed '76'): potential_repeated_header
- bpt6k6209312q / 81 (printed '77'): potential_repeated_header
- bpt6k6209312q / 82 (printed '78'): potential_repeated_header
- bpt6k6209312q / 83 (printed '79'): potential_repeated_header
- bpt6k6209312q / 84 (printed '80'): potential_repeated_header
- bpt6k6209312q / 85 (printed '81'): very_short
- bpt6k6209312q / 86 (printed '82'): blank
- bpt6k6209312q / 87 (printed '83'): potential_repeated_header
- bpt6k6209312q / 88 (printed '84'): potential_repeated_header
- bpt6k6209312q / 89 (printed '85'): potential_repeated_header
- bpt6k6209312q / 91 (printed '87'): potential_repeated_header
- bpt6k6209312q / 92 (printed '88'): potential_repeated_header
- bpt6k6209312q / 93 (printed '89'): potential_repeated_header
- bpt6k6209312q / 94 (printed '90'): potential_repeated_header
- bpt6k6209312q / 95 (printed '91'): blank
- bpt6k6209312q / 96 (printed '92'): very_short
- bpt6k6209312q / 97 (printed '93'): potential_repeated_header
- bpt6k6209312q / 98 (printed '94'): potential_repeated_header
- bpt6k6209312q / 99 (printed '95'): potential_repeated_header
- bpt6k6209312q / 101 (printed '97'): potential_repeated_header
- bpt6k6209312q / 102 (printed '98'): potential_repeated_header
- bpt6k6209312q / 103 (printed '99'): potential_repeated_header
- bpt6k6209312q / 104 (printed '100'): potential_repeated_header
- bpt6k6209312q / 105 (printed '101'): very_short
- bpt6k6209312q / 106 (printed '102'): blank
- bpt6k6209312q / 108 (printed '104'): potential_repeated_header
- bpt6k6209312q / 109 (printed '105'): potential_repeated_header
- bpt6k6209312q / 110 (printed '106'): potential_repeated_header
- bpt6k6209312q / 112 (printed '108'): potential_repeated_header
- bpt6k6209312q / 113 (printed '109'): potential_repeated_header
- bpt6k6209312q / 114 (printed '110'): potential_repeated_header
- bpt6k6209312q / 115 (printed '111'): potential_repeated_header
- bpt6k6209312q / 116 (printed '112'): potential_repeated_header
- bpt6k6209312q / 117 (printed '113'): potential_repeated_header
- bpt6k6209312q / 118 (printed '114'): blank
- bpt6k6209312q / 119 (printed '115'): unusually_fragmented
- bpt6k6209312q / 120 (printed '116'): blank
- bpt6k6209312q / 121 (printed '117'): table_like, unusually_fragmented
- bpt6k6209312q / 122 (printed None): very_short
- bpt6k6209312q / 123 (printed None): blank
- bpt6k6209312q / 124 (printed None): blank
- bpt6k6209312q / 125 (printed 'contreplat inf'): blank
- bpt6k6209312q / 126 (printed 'plat inférieur'): blank

## Provenance and rights

Each page retains its source URL, title/authors/year, physical number, printed label (null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning version, and record integrity hash. Raw API bodies live only in the ignored cache. Existing valid pages are never replaced with an error response. Missing/unavailable ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.

Per-record rights are API statements, not independent licensing clearance. Verify Gallica reuse terms and attribution before redistribution. These colonial sources require contextual interpretation; a pilot cannot establish whole-volume accuracy or eliminate errors in names, numbers, and reading order.
