# Lanessan hyphenation review

Reviewed 1 December 2026 (Europe/Paris), **before any Phase 1B ingestion**. Source: Jean-Louis de Lanessan, *La Tunisie* (1887), BnF/Gallica bpt6k112791m, physical pages 1–60. Cleaning pipeline: `1a.1`.

## Selection and method

The pilot has 53 pages with changed text. Twenty pages were selected at evenly spaced rounded indices across those 53 pages, including the first and last. On each selected page, the first join actually applied in its original character context was reviewed. This gives 20 examples from 20 different physical pages, spanning both `-` and ALTO `- -` line endings. This is a reproducible spot check, not a random accuracy estimate.

Classification assesses the join in its local French context, without silently fixing any OCR token or changing the saved raw/cleaned pilot. `⏎` in the table denotes the original line break; all other token characters shown are preserved.

| Physical page | Raw fragments | Existing joined text | Classification | Reason |
| --- | --- | --- | --- | --- |
| [3](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f3) | `édi- -⏎tion` | `édition` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [7](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f7) | `pro- -⏎vince` | `province` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [9](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f9) | `fondè- -⏎rent` | `fondèrent` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [12](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f12) | `habi- -⏎tudes` | `habitudes` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [15](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f15) | `effon- -⏎drées` | `effondrées` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [20](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f20) | `hecto- -⏎litres` | `hectolitres` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [22](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f22) | `déplo-⏎rable` | `déplorable` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [26](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f26) | `indi-⏎quer` | `indiquer` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [29](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f29) | `no- -⏎vembre` | `novembre` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [32](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f32) | `tou- -⏎jours` | `toujours` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [35](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f35) | `circon- -⏎férence` | `circonférence` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [38](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f38) | `pal- -⏎miers` | `palmiers` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [41](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f41) | `destruc- -⏎teur` | `destructeur` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [44](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f44) | `com- -⏎mencent` | `commencent` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [46](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f46) | `voyons- -⏎nous` | `voyonsnous` | apparently incorrect | French subject–verb inversion needs the lexical hyphen in `voyons-nous`; the saved cleaner produced `voyonsnous`. |
| [49](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f49) | `habi- -⏎tants` | `habitants` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [52](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f52) | `catégo- -⏎rie` | `catégorie` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [55](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f55) | `quan- -⏎tités` | `quantités` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [57](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f57) | `prédi- -⏎lection` | `prédilection` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |
| [60](https://gallica.bnf.fr/ark:/12148/bpt6k112791m/f60) | `mono- -⏎pole` | `monopole` | clearly correct | The contextual French word is split at the line boundary; joining restores that word. |

## Result and gate

**19 clearly correct; 0 uncertain; 1 apparently incorrect (5%).** Counting the apparent error conservatively as clearly incorrect still gives 5%, below the instruction to stop and revise when incorrect joins exceed 10% (at least 3 of 20). Thus this spot check permits the two bounded pilots. It does not certify the cleaner or establish a corpus-wide error rate.

The inversion error is a real limitation, not corrected away for this review. Brieux dialogue in particular must be checked for repeated subject–verb-inversion false joins at the pilot gate. If that pattern is systematic, the pilot fails even though this Lanessan sample is below 10%. Existing raw and cleaned evidence remains unchanged. No complete-document ingestion is authorized by this spot check alone.

## Local contexts

### Physical page 3

```text
blio- -
thèque scientifique internationale, avec figures dans le texte, 26 édi- -
tion, caïtonné à l'anglaise.ù* 6 fr.
Les Colonies françaises, par P. Gaffarel,i
```

### Physical page 7

```text
A POPULATION
massif de la Kroumirie fait suite à celui de Beni-Saiah de la pro- -
vince de Constantine il est traversé par la Medjerdah, qui va pren- -
dre sa sou
```

### Physical page 9

```text
rtie incultes,
mais couvertes des t-aces des établissements agricoles qu'y fondè- -
rent les Romains. C'est aussi dans cette région que se trouvent les
magnifiques
```

### Physical page 12

```text
r les caractères
physiques, ne se distinguent que par la religion, par les habi- -
tudes sociales qui en découlent et par le genre d'occupations
auxquelles ils se 
```

### Physical page 15

```text
jouir d'une réelle
prospérité. Cependant les industries nationales se sont effon- -
drées, à mesuré que les mœurs s'amollissaient et que la civilisa- -
tion répandu
```

### Physical page 20

```text
LA TUNJSIE
méchia de dix hectares et l'impôt au dixième (1), soit sîx hecto- -
litres, la semence à un hectolitre par hectare, soit dixhecto-; -
titres pour la 
```

### Physical page 22

```text
'absence absolue
de fumure et de sarclages; de là. en un mot, la situation déplo-
rable de l'agricultnre dans un pays où sont réunies la plupart
des meilleures co
```

### Physical page 26

```text
le et où l'eau
est abondante à une légère profondeur, tout, dis-jc, semble indi-
quer une prospérité en décadence. Les dattiers ont dû autrefois
couvrir l'île i
```

### Physical page 29

```text
ion des oliviers. Un
décret de Mohamed Es-Sadok-Bey du 1er chaaban 1286 (5 no- -
vembre 1869) dispense de l'impôt les oliviers? et les dattiers plan- -
tés dans l
```

### Physical page 32

```text
rres; à l'abri
des brises rafraîchissantes de la mer, au milieu des sables tou- -
jours brûlants, que le dattier trouve les, conditions nécessaires
à la productio
```

### Physical page 35

```text
as, des dunes de
huit à dix mètres de haut se dressent dans un point de la circon- -
férence correspondant à la direction des vent»| les plus
habituels. Afin d'éviter 
```

### Physical page 38

```text
LA TUSISIE
des oasis que le sable se dépose, arrêté qu'il est par les pal- -
miers et les autres arbres et par les talus des canaux d'irrigation.
Il s'est fo
```

### Physical page 41

```text
celle de Nefta,
et il sera plus facile de la protéger contre ce redoutable destruc- -
teur des cultures du désert. t
L'oasis d'El-Oudian, qui vient au troisième rang
```

### Physical page 44

```text
 par piastre.̃<̃̃'
Les dattiers payent le khanoun à partir de l'âge où ils com- -
mencent à porter des fruits. Les pieds mâles en sont exempts.
Au Djerid, l'âge de 
```

### Physical page 46

```text
sant et sont pour
leurs habitants dp précieuses sources de bien-être aussi voyons- -
nous toutes les oaisis entourées de villages stables. Il est donc du
devoir de 
```

### Physical page 49

```text
AGRICULTURE INDIGÈNE
Nous avons vu au marché du Dar-el*Bey de l'Enfida dés habi- -
tants de Soliman et de Nebeul qui avaient fait soixante ou soixante-
dix kilomèt
```

### Physical page 52

```text
s qu'il est assez
aisé de deviner, tels que classement des tabacs dans une catégo- -
rie inférieure à celle qui leur revient réellement, évaluation
exagérée de la 
```

### Physical page 55

```text
a prévient dans
une certaine mesure en faisant entrer en Tunisie d'énormes quan- -
tités de tabacs très inférieurs qu'elle petit vendre à des'prix insi»
gnifiants 
```

### Physical page 57

```text
ns incultes et
arides de l'est et du sud de la Tunisie mais son terrain de prédi- -
lection, celui où il existe en assez grande abondance pour que
sa récolte soit rap
```

### Physical page 60

```text
 qui viendraient
s'y établir. Dans le but de protéger encore davantage son mono- -
pole, elle a tenté-d'empêcher les indigènes d'apporter de l'alfa
```

