# Corpus feasibility — inspected results

Inspected **1 December 2026 (Europe/Paris)**. Fifteen API search records were screened; four works were audited on twelve ALTO pages; three are recommended for a small pilot. **Plain-text endpoint access remains blocked (HTTP 403)**, so live integration is only partially verified. No complete-volume OCR was downloaded.

## Evidence and scope

The supplied [BnF subject authority](https://data.bnf.fr/fr/ark:/12148/cb119381449) anchors discovery of Tunisia/protectorate history. Source data came from Gallica SRU and Document APIs, not HTML scraping. The [Document API documentation](https://api.bnf.fr/fr/api-document-de-gallica) was read before implementation. The query and original records are preserved in `data/discovered.yaml`; reviewed decisions and refreshed metadata for audited sources are in `data/candidates.yaml`.

**Catalogued by BnF is distinct from digitized with usable OCR.** A title/subject or SRU record alone is insufficient: this report calls OCR verified only where actual physical pages were retrieved and read. The eleven records screened out without page retrieval have unverified OCR, not failed OCR. The inspected samples establish feasibility for those pages, not an entire volume.

Initial restricted-shell requests failed DNS; external curl probes reached Gallica but received Cloudflare blocks. The implemented Python/httpx client subsequently retrieved SRU, OAIRecord, Pagination, and ALTO successfully. All twelve page-scoped `.texteBrut` attempts still returned HTTP 403. [Access observations and response hashes](access_checks.json) preserve both the failed probes and the successful calls. No block was bypassed; documented APIs were called with an explicit user agent.

## Three recommended sources

Ranked editorially for relevance and readable sampled prose, not by an invented quality score:

1. **[La Tunisie / par J.-L. de Lanessan,...](https://gallica.bnf.fr/ark:/12148/bpt6k112791m)** (1887); Lanessan, Jean-Louis de (1843-1919). Auteur du texte. all three samples contain extended prose on Tunisian agriculture, post-occupation commerce, and taxation. Strong administrative/political relevance to early protectorate; readable despite corrupted running heads and occasional OCR word errors.
2. **[Notre Tunisie / Andrée Viollis](https://gallica.bnf.fr/ark:/12148/bpt6k4802281g)** (1939); Viollis, Andrée (1870-1950). Auteur du texte. readable political reportage across all samples, including international tensions, Italian schools, and social/labour reforms; directly relevant to the 1939 endpoint. Preserve line-end hyphenation caveat.
3. **[Tunisie / par Brieux,...](https://gallica.bnf.fr/ark:/12148/bpt6k6209312q)** (1912); Brieux, Eugène (1858-1932). Auteur du texte. readable dialogue/travel prose with contemporary migration and land speculation in the end sample; broadens 1887/1939 coverage with a 1912 voice. Middle sample is ancient Carthage, so use date-aware passages; fewer visible corruptions than Riviere.

Brieux is deliberately third: the middle sample concerns ancient Carthage, while the conclusion discusses contemporary immigration and land speculation. Retain date-aware passage selection in future work. Rivière remains a reserve because its end sample is a dated legal list and its middle sample contains more visibly corrupted names. None is a statistical yearbook; the selected samples are prose, although numerals and historical statistics occur within that prose.

## All records examined

Publication years below come from API metadata. “Screened out” means outside this bounded shortlist, not proof of unusable OCR. Full metadata, including source institution and reuse statements, is preserved for every record in the YAML manifest; unknown page counts remain null.

| ARK / source | Author as supplied by API | Year | Title | Decision and evidence |
| --- | --- | --- | --- | --- |
| [bpt6k6209312q](https://gallica.bnf.fr/ark:/12148/bpt6k6209312q) | Brieux, Eugène (1858-1932). Auteur du texte | 1912 | Tunisie / par Brieux,... | Recommended; 3 ALTO pages read |
| [bpt6k103865f](https://gallica.bnf.fr/ark:/12148/bpt6k103865f) | Duveyrier, Henri (1840-1892). Auteur du texte | 1881 | La Tunisie / par H. Duveyrier | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k112791m](https://gallica.bnf.fr/ark:/12148/bpt6k112791m) | Lanessan, Jean-Louis de (1843-1919). Auteur du texte | 1887 | La Tunisie / par J.-L. de Lanessan,... | Recommended; 3 ALTO pages read |
| [bpt6k103413q](https://gallica.bnf.fr/ark:/12148/bpt6k103413q) | La Berge, Albert de (1845-1894). Auteur du texte | 1881 | En Tunisie / par Albert de La Berge | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k4802281g](https://gallica.bnf.fr/ark:/12148/bpt6k4802281g) | Viollis, Andrée (1870-1950). Auteur du texte | 1939 | Notre Tunisie / Andrée Viollis | Recommended; 3 ALTO pages read |
| [bpt6k116607k](https://gallica.bnf.fr/ark:/12148/bpt6k116607k) | Not supplied (title names Charles Simond) | 1898 | En Tunisie / Charles Simond | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k5806020j](https://gallica.bnf.fr/ark:/12148/bpt6k5806020j) | Cohn, Paul (1872-1944). Auteur du texte | 1914 | En Tunisie / par le docteur Paul Cohn,... | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k58125899](https://gallica.bnf.fr/ark:/12148/bpt6k58125899) | Delattre, Alfred-Louis (1850-1932). Auteur du texte | 1892 | Tunisie : photographies exposées par le directeur du musée de Saint-Louis-de-Carthage | Screened out; OCR unverified; title describes exhibited photographs |
| [bpt6k6529425z](https://gallica.bnf.fr/ark:/12148/bpt6k6529425z) | Guérard, Henri. Auteur du texte; Boutineau, Émile-Auguste. Auteur du texte | 1892 | La Khroumirie et sa colonisation, par le Dr Henri Guérard,... et Émile Boutineau,... / Tunisie | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k1045398](https://gallica.bnf.fr/ark:/12148/bpt6k1045398) | Lonlay, Dick de (1846-1893). Auteur du texte | 1882 | En Tunisie, souvenirs de sept mois de campagne (3e édition) / par Dick de Lonlay,... | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k27978g](https://gallica.bnf.fr/ark:/12148/bpt6k27978g) | Rivière, Amédée. Auteur du texte | 1887 | La Tunisie : géographie, évènements de 1881, organisation politique et administrative, organisation judiciaire, instruction publique, finances, armée, commerce, industrie, travaux publics, système monétaire / par Amédée Rivière,... ; préface par M. Albert Mailhe,... | Reserve; 3 ALTO pages read |
| [bpt6k58039852](https://gallica.bnf.fr/ark:/12148/bpt6k58039852) | Baudouin, A. (02). Auteur du texte | 1900 | En Tunisie : notes de voyage / A. Baudouin | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k5657673z](https://gallica.bnf.fr/ark:/12148/bpt6k5657673z) | Antichan, P. H.. Auteur du texte | 1884 | La Tunisie, son passé et son avenir / par P.-H. Antichan | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k5818775t](https://gallica.bnf.fr/ark:/12148/bpt6k5818775t) | Fournel, Marc. Auteur du texte | 1886 | La Tunisie : le christianisme & l'Islam dans l'Afrique septentrionale / Marc Fournel | Screened out; OCR unverified; four political/prose works prioritized |
| [bpt6k106534x](https://gallica.bnf.fr/ark:/12148/bpt6k106534x) | Vuillier, Gaston (1845-1915). Auteur du texte | 1896 | La Tunisie, illustrée par l'auteur / Gaston Vuillier | Screened out; OCR unverified; four political/prose works prioritized |

No author was silently inferred into the creator field when the API omitted it. No statistical/table-heavy work was admitted merely to fill a three-source quota.

## Audited metadata and rights

All four audited records have language **fre**, and both `domaine public` and `public domain` in `dc:rights`. These are **reported catalogue statements**, not an independent legal conclusion or a blanket license for redistribution. The holding institution and publisher are distinct fields.

| Source | Physical views | Publisher | Holding institution / API source |
| --- | ---: | --- | --- |
| bpt6k6209312q | 126 | les Arts graphiques (Vincennes) | Bibliothèque nationale de France, département Philosophie, histoire, sciences de l'homme, 8-O3I-882 |
| bpt6k112791m | 273 | F. Alcan (Paris) | Bibliothèque nationale de France, département Philosophie, histoire, sciences de l'homme, O3i-243 |
| bpt6k4802281g | 226 | Gallimard (Paris) | Bibliothèque nationale de France, département Philosophie, histoire, sciences de l'homme, 8-O3I-1166 |
| bpt6k27978g | 160 | Challamel aîné (Paris) | Bibliothèque nationale de France |

## OCR indicators: actual sampled pages

Physical orders near 10%, 50%, and 90% were selected, rather than printed page labels. These are aggregate measurements of the **complete retrieved pages** after ALTO extraction, not just the saved excerpts. Raw line boundaries and hyphen fragments are retained. The XML-declaration encoding mismatch described below was corrected before the final measurements.

| Source | Physical pages | Characters | Words | Alphabetic ratio | Invalid ratio | Fragment ratio | Empty pages |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| bpt6k6209312q | 13, 63, 113 | 4137 | 679 | 76.84% | 0.00% | 0.15% | 0/3 |
| bpt6k112791m | 28, 137, 246 | 6113 | 1015 | 79.22% | 0.00% | 1.87% | 0/3 |
| bpt6k4802281g | 23, 113, 203 | 4722 | 747 | 77.93% | 0.00% | 2.95% | 0/3 |
| bpt6k27978g | 17, 81, 144 | 3569 | 558 | 73.55% | 0.00% | 3.05% | 0/3 |

Zero invalid characters does **not** mean error-free OCR: plausible wrong words, garbled running heads and italic names survive this measure. Fragment flags include single-letter tokens and line-end hyphen splits; valid French typography can trigger them. Viollis has more line-end breaks, but its prose remains readable and especially relevant to 1939. Rivière’s lower alphabetic ratio reflects a legal/date list rather than automatically proving poor transcription. No definitive OCR-quality score or character-accuracy claim is made.

## Representative OCR and manual inspection

All twelve 1,200-character excerpts were read. Samples below are literal excerpts from the retrieved ALTO after correct decoding, including remaining OCR errors. Full page metrics, excerpts, and representation labels are in [live_audit.json](live_audit.json); the generated detailed report is [live_audit.md](live_audit.md).

### bpt6k112791m

Beginning: olive cultivation and land arrangements; middle: commercial effects of occupation; end: agricultural taxation. These are extended administrative/economic prose. Errors include the running head `1A TCMSIE`, `effoirts`, and `protitable`; ordinary French accents mostly survive. This is usable for exploration with citation verification, not a clean critical transcription.

Physical page **28**:

```text
1A TCMSIE
fait depuis quelques années des effoirts importants dans le but de
remédier à cette condition défectueuse, mais inévitable, de la cul- -
ture de l'olivier. Dans les environs de Sfax (j'ignore exactement
si cela se fait ailleurs), les propriétaires du sol/ont imaginé une
manière de procéder qui leur permet de 
```

Physical page **137**:

```text
LA SITUATION COMMERCIALE
année de l'occupation a été comme un coup de fouet donné au
commerce de ce pays. On doit très probablement l'attribuer à ce
que les commerçants et les fournisseurs d'armée arrivés en
Tunisie avec nos troupes se sont^ en quelque sorte, jetés sur le
stock de produits tunisiens qui restait des ann
```

Physical page **246**:

```text
LA TUNISIE
serait exclusivement protitable au cùltivateur, qui ne manquerait
pas de la provoquer, afin de diminuer la charge de l'impôt.
Il y a une autre considération que je veux faire valoir en faveur
de l'impôt sur la surface ensemencée,. Actuellement, le blé et
l'orge sont les seules céréales payant l'impôt. Qu'un 
```

### bpt6k4802281g

Beginning: political and international tensions; middle: Italian schools; end: labour/social reforms. All are readable political reportage. Repeated `com- -` and other line-end splits need later normalization. A higher fragmentation ratio here does not outweigh the direct late-period relevance.

Physical page **23**:

```text
LA VILLE AUX TROIS VISAGES
— 13 —
— Ce sera difficile, me répond un de mes com- -
pagnons de voyage, Français d'esprit libéral, qui,
ayant longtemps habité la Tunisie, y revient pério- -
diquement pour ses affaires. Il faut compter avec
la pudeur, pour ne pas dire la dissimulation, de
l'Islam. Mais il y a bien d'autres
```

Physical page **113**:

```text
LES ITALIENS EN TUNISIE
— 103 —
de l'enfant dès ses premiers pas et ne le lâche
plus, même lorsqu'il est parvenu à l'âge adulte.
Ces écoles sont toujours vingt-trois, comme en
1896, ce que M. Lanza constate avec amertume.
Mais par quel miracle sont-elles parvenues à
abriter plus de 15.000 enfants, dont 1.300 pour
l'ens
```

Physical page **203**:

```text
CE QUI EST FAIT. CE QUI RESTE A FAIRE
— 193 —
13
Ces réalisations ne seront pas les premières.
On ignore trop l'importance de l'œuvre, accom- -
plie en deux ans par le résident général. Il suffit
de rappeler brièvement les principales mesures
qu'il fut amené à prendre.
Au point de vue social : adaptation à la Tunisie
d
```

### bpt6k6209312q

Beginning: dialogue introducing travel; middle: ancient Carthage; end: contemporary migration and land speculation. The prose is unusually readable in this comparison. Running-page numerals are damaged (`1°9`), and the work has mixed historical coverage; keep it third and filter passages by period later.

Physical page **13**:

```text
Les Berbères
-9- -
suis penché sur des bouquins. Tu m'avais promis une
partie de plaisir ; ce n'en sera plus une s'il me faut
encore étudier avant de partir.
— Mais, mon petit enfant, si tu ne prépares pas
ce voyage, tu voyageras comme une malle. Tu ne
veux pas voyager comme une malle ?
René sourit et répondit :
— Non,
```

Physical page **63**:

```text
Carthage
-59- -
Qu'il y a 2500 ans, elle était déjà une grande ville,
qu'elle fut puissante, si puissante ensuite, qu'elle
faillit éclipser Rome et même la supplanter ; qu'elle
possédait la Sicile, la Corse, les Baléares ; que ses
navigateurs connaissaient non seulement toute la
Méditerranée mais encore l'Atlantique de
```

Physical page **113**:

```text
Conclusion
- 1°9 - -
été concédées ou qu'ils ont acquises à bon compte, et
qu'ils attendent pour les revendre par parcelles qu'une
grande plus-value leur assure de plus gros bénéfices.
Pour certains, ces bénéfices ont. été énormes. La
plupart ont été réalisés par les Siciliens. L'opération
qui a donné le branle à l'émi
```

### bpt6k27978g

Beginning: geographical prose; middle: education; end: a dated legal/administrative list, including 1870–1873. The middle has visibly garbled italic names (`~r~s Af<rs`), and the end mixes columns/dates. Useful as a reserve reference, but less suitable for the initial prose corpus.

Physical page **17**:

```text
LA. TUNISIE
6
sondages, Burle, ingénieur des arts et manu- -
factures, Depêtre, dessinateur qui sera charge
de la partie descriptive.
Dans ces dernières années, la découverte d'un
nouveau bassin hydrographique, le lac Triton,
a fait grand bruit. Une grande rivière inconnue
jusqu'ici descend de Tebessa, se réunit dans l
```

Physical page **81**:

```text
LA TUNISIE
70
les mêmes conditions, et qui compte 250 élèves
environ.
L'Italie a aussi à Tunis une Ecole nationale
des ~r~s Af<rs, subventionnée par le minis- -
tère du Commerce et de l'Industrie. L'enseigne- -
ment est pratique et gratuit. Les professeurs
sont exclusivement italiens.
L'Italie a enfin une école laïque 
```

Physical page **144**:

```text
XI. ANNEXES
133
LATOKfStE g
19 mai 1870 Décret organisant le service de la Ghaba.
19 mai 1870 sur la rémunération du personnel
de la Ghaba.
13 août 1870 sur les frais de perception des
dîmes.
t 13janv.l870et
21 mars 1871 réglant les perceptions du marché
aux huiles de Tunis.
16 janv. 1871 annexant les Poids Publics à l
```

## API and licensing uncertainty

- **Plain-text retrieval remains blocked:** all twelve scoped `.texteBrut` requests returned HTTP 403. The client implements it, but a successful live plain-text response was not verified. ALTO independently confirms accessible OCR; there is no claimed complete integration success.
- Some live ALTO responses contain UTF-8 bytes but declare ISO-8859-1. Following the declaration produced mojibake. The final parser prefers valid UTF-8 and otherwise uses the declared encoding; a unit test covers both cases. Cached bytes are unchanged. This is a transport/serialization problem, distinct from OCR errors.
- Rights metadata says public domain for these editions. Verify applicable Gallica reuse conditions and attribution requirements before redistribution; age or a catalogue label alone is insufficient. No additional reuse license was established in this audit.
- Four documents and three pages each form a bounded feasibility sample. This cannot rule out tables, missing pages, bad OCR or reading-order problems elsewhere. French-oriented indicators are not calibrated for Arabic text. Colonial accounts also require contextual interpretation and future source diversity.
- Exact search filters and response shapes worked in this run, but API access is variable. Limits can change; retries and pacing reduce load but cannot guarantee access. Metadata for nonshortlisted records is discovery evidence only.

## Recommendation and reproduction

**Proceed cautiously with a three-source ALTO-based research pilot.** Defer whole-corpus ingestion and any RAG/database/frontend/deployment work. The core corpus feasibility finding is positive for sampled ALTO pages, while plain-text API validation remains unresolved. Before expanding, inspect additional prose/table boundaries and verify reuse terms. Brieux needs particular attention to passage dates; none of the indicators proves transcription accuracy.

From the project directory:

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy
# Reaudit the reviewed four-work manifest via working ALTO only:
uv run tunisian-archives audit --manifest data/candidates.yaml --alto-only \
  --samples data/samples --report reports/live_audit.md
# Explicitly retry plain text as well (prior attempts returned 403):
uv run tunisian-archives audit --manifest data/candidates.yaml \
  --samples data/samples --report reports/plaintext-recheck.md
# Independent fresh discovery, with a new output path:
uv run tunisian-archives discover --limit 15 --output data/reproduced.yaml
```

If the original response cache is present, add `--offline` before `audit` and use `--alto-only` to regenerate the final audit without live access. Local caches are ignored by git; checked-in excerpts, hashes, YAML and reports preserve the inspected result. The first audit used both OCR endpoints; the final report was regenerated from cached ALTO after fixing decoding and recording editorial choices. No commits or pushes were made.
