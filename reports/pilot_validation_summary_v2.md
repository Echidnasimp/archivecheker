# Corrective Phase 1B-R: final v2 pilot validation

Recorded 3 December 2026 (Europe/Paris). Historical v1 reports and pilots remain unchanged.

| Source | Physical records | Confirmed prose | Usable prose | Prose OCR fraction | API failures | v2 gate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Brieux | 60 | 40 | 40 | 100% | 0 | PASS |

## Brieux

All nine v2 gates: {"all_successful_pages_classified_from_scans": true, "at_least_30_usable_body_pages": true, "at_least_90_percent_confirmed_prose_usable": true, "content_bound_review": true, "corrected_cleaning_version": true, "no_systematic_false_hyphen_joining": true, "physical_pages_accounted": true, "ten_deterministic_prose_pages_readable_in_order": true, "zero_unrecovered_api_failures": true}.

Classification: {'front_matter': 13, 'illustration_or_caption': 7, 'body_prose': 40}. No physical page is omitted from the archive.

Deterministic prose sample: [11, 17, 22, 28, 32, 39, 43, 49, 54, 60]. Text and scan review found readable single-column prose and no systematic body reading-order failure in this sample.

Hyphen review: 24 contextual examples, no systematic false pattern observed with cleaning 1br.3.

Every physical-page classification, reason, source URL and reviewed scan hash is in [brieux_classification_v2_final.json](brieux_classification_v2_final.json). [brieux_review_v2_final.json](brieux_review_v2_final.json) contains the prose and hyphen review; [brieux_gate_v2_final.json](brieux_gate_v2_final.json) records every explicit gate.

Index preview: 40 body-prose pages; 20 exclusions with recorded reasons. Approved-boundary removal counts: {'brieux-folio-top': 33, 'brieux-title-0': 21, 'brieux-title-1': 6, 'brieux-title-2': 13}; rules not meeting conservative frequency requirements: ['brieux-folio-bottom'].

Raw and existing cleaned archival strings are unchanged by this preview. Each removed line is recorded with its boundary, line number and approval ID. Ordinary repeated body sentences are retained.

### Blank/short scan evidence after body begins

| Physical page | Class / subtype | Scan URL | Justification |
| --- | --- | --- | --- |
| 15 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f15/full/256,/0/native.jpg) | Visibly blank leaf after the body begins; confirmed from scan |
| 16 | illustration_or_caption / plate_and_caption | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f16/full/256,/0/native.jpg) | Colour cavalier plate; no continuous body-prose block in scan |
| 25 | illustration_or_caption / plate_and_caption | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f25/full/256,/0/native.jpg) | Landscape plate of townscape; no continuous body-prose block in scan |
| 26 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f26/full/256,/0/native.jpg) | Visibly blank leaf after the body begins; confirmed from scan |
| 35 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f35/full/256,/0/native.jpg) | Visibly blank leaf after the body begins; confirmed from scan |
| 36 | illustration_or_caption / plate_and_caption | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f36/full/256,/0/native.jpg) | Colour street scene plate; no continuous body-prose block in scan |
| 45 | illustration_or_caption / plate_and_caption | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f45/full/256,/0/native.jpg) | Colour street/building scene plate; no continuous body-prose block in scan |
| 46 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f46/full/256,/0/native.jpg) | Visibly blank leaf after the body begins; confirmed from scan |
| 55 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f55/full/256,/0/native.jpg) | Visibly blank leaf after the body begins; confirmed from scan |
| 56 | illustration_or_caption / plate_and_caption | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k6209312q/f56/full/256,/0/native.jpg) | Landscape plate of ruins; no continuous body-prose block in scan |

### Comparison: physical page 11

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
ans, tu as bien travaillé à l'école, on est content de toi,
je suis content de toi, et tu as ton diplôme. Alors ?
— Alors, dit René gentiment, j'espère, mon oncle,
que tu n'as pas oublié ta promes
```
New versioned cleaned text:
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
ans, tu as bien travaillé à l'école, on est content de toi,
je suis content de toi, et tu as ton diplôme. Alors ?
— Alors, dit René gentiment, j'espère, mon oncle,
que tu n'as pas oublié ta promes
```
Separate index text:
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
ans, tu as bien travaillé à l'école, on est content de toi,
je suis content de toi, et tu as ton diplôme. Alors ?
— Alors, dit René gentiment, j'espère, mon oncle,
que tu n'as pas oublié ta promesse et que nous
```

| Viollis | 60 | 43 | 43 | 100% | 0 | PASS |

## Viollis

All nine v2 gates: {"all_successful_pages_classified_from_scans": true, "at_least_30_usable_body_pages": true, "at_least_90_percent_confirmed_prose_usable": true, "content_bound_review": true, "corrected_cleaning_version": true, "no_systematic_false_hyphen_joining": true, "physical_pages_accounted": true, "ten_deterministic_prose_pages_readable_in_order": true, "zero_unrecovered_api_failures": true}.

Classification: {'front_matter': 16, 'illustration_or_caption': 1, 'body_prose': 43}. No physical page is omitted from the archive.

Deterministic prose sample: [17, 23, 27, 32, 37, 41, 46, 51, 55, 60]. Text and scan review found readable single-column prose and no systematic body reading-order failure in this sample.

Hyphen review: 20 contextual examples, no systematic false pattern observed with cleaning 1br.3.

Every physical-page classification, reason, source URL and reviewed scan hash is in [viollis_classification_v2_final.json](viollis_classification_v2_final.json). [viollis_review_v2_final.json](viollis_review_v2_final.json) contains the prose and hyphen review; [viollis_gate_v2_final.json](viollis_gate_v2_final.json) records every explicit gate.

Index preview: 43 body-prose pages; 17 exclusions with recorded reasons. Approved-boundary removal counts: {'viollis-folio-top': 43, 'viollis-title-0': 19, 'viollis-title-1': 6, 'viollis-title-2': 5}; rules not meeting conservative frequency requirements: ['viollis-folio-bottom'].

Raw and existing cleaned archival strings are unchanged by this preview. Each removed line is recorded with its boundary, line number and approval ID. Ordinary repeated body sentences are retained.

### Blank/short scan evidence after body begins

| Physical page | Class / subtype | Scan URL | Justification |
| --- | --- | --- | --- |
| 20 | front_matter / blank_leaf | [IIIF scan](https://gallica.bnf.fr/iiif/ark:/12148/bpt6k4802281g/f20/full/256,/0/native.jpg) | Visibly blank leaf; no prose visible in reviewed scan |

### Comparison: physical page 23

Raw:
```text
LA VILLE AUX TROIS VISAGES
— 13 —
— Ce sera difficile, me répond un de mes com- -
pagnons de voyage, Français d'esprit libéral, qui,
ayant longtemps habité la Tunisie, y revient pério- -
diquement pour ses affaires. Il faut compter avec
la pudeur, pour ne pas dire la dissimulation, de
l'Islam. Mais il y a bien d'autres choses encore.
Dans ce pays, grand à peine comme le quart de
la France, se posent, s'opposent et s'enchevêtrent
tous les problèmes internationaux, qui, en ce mo- -
ment, boulevers
```
New versioned cleaned text:
```text
LA VILLE AUX TROIS VISAGES
— 13 —
— Ce sera difficile, me répond un de mes compagnons de voyage, Français d'esprit libéral, qui,
ayant longtemps habité la Tunisie, y revient périodiquement pour ses affaires. Il faut compter avec
la pudeur, pour ne pas dire la dissimulation, de
l'Islam. Mais il y a bien d'autres choses encore.
Dans ce pays, grand à peine comme le quart de
la France, se posent, s'opposent et s'enchevêtrent
tous les problèmes internationaux, qui, en ce moment, bouleversent le monde
```
Separate index text:
```text
— Ce sera difficile, me répond un de mes compagnons de voyage, Français d'esprit libéral, qui,
ayant longtemps habité la Tunisie, y revient périodiquement pour ses affaires. Il faut compter avec
la pudeur, pour ne pas dire la dissimulation, de
l'Islam. Mais il y a bien d'autres choses encore.
Dans ce pays, grand à peine comme le quart de
la France, se posent, s'opposent et s'enchevêtrent
tous les problèmes internationaux, qui, en ce moment, bouleversent le monde : problèmes de races,
de national
```

## Interpretation and next gate

Only the pilots have passed. Full ingestion and full-document validation are separate, and no lock can be written until they succeed. The 100% figures above mean nonblank/non-short OCR among scan-confirmed prose pages, not 100% transcription accuracy.

These sources are bounded French published perspectives on colonial-period Tunisia, not balanced historical coverage. Catalogue public-domain statements do not settle all Gallica reuse conditions. Verify names, numbers and quotations against scans.
