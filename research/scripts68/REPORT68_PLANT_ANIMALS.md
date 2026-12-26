> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 68: plant-animal pairings as name puns (issues #122, #105)

Preregistered and merged first (`scripts68/PREREG68_PLANT_ANIMALS.md`, PR #284). Script `scripts68/680_name_match.py`, sheet `scripts68/681_sheet.py`, numbers `results68/name_match.json`, crops `results68/animals.png`, control pages `results68/control_psa.jpg`. No identification is made or claimed. Candidates stay "not certified".

## Verdict

**Not supported, and it cannot be tested well.** Five herbal pages carry a separately drawn creature or figure (inventory below). On the strict lexicon (a name attested in the two medieval glossaries read here) none of the five pages has a proposed plant whose period name carries the drawn animal (K = 0, null mean 0.06). On the liberal lexicon two pages match, f43v (snake; "Bistorta?", snakeweed / serpentaria) and f33r (two heads; "Mandragora?"), 16 times the base rate (null mean 0.12, exact p 0.0059, Holm-adjusted 0.024). Both matches are the two IDs flagged in advance as possibly circular (the ID names the thing drawn on the page; the proposer's reason is not recorded). With those IDs removed from the own pages the match count is 0 (p 1). The control herbal does not help the pun reading either: in the Pseudo-Apuleius pages the plants whose names contain an animal are almost never drawn with it (0 of 9), and the name-match rate of drawn animals is the same as Voynich's (2/6 vs 2/5, Fisher p 1.0). The one case that matches a documented medieval pun by name, Asclepias = Draguncea = serpentaria (Alphita), sits on f6r and f46r, which have no creature.

What can be said: a dragon-name pun is a lexicon fact for Dracunculus ("Draguncea ... serpentaria, colubrina") and for the medieval Asclepias, but none of the proposers' f25v candidates (Plantago, Leontopodium) has a dragon name, and the only dragon-named candidates for f25v are the project owner's own, proposed because of the dragon (explicit circularity, sensitivity S1 below).

## The project owner's words (verbatim)

Issue #122: [project hypothesis, see Research Questions in the ledger] plus follow-ups proposing *Arisaema dracontium* (green dragon), *Dracunculus vulgaris*, and [project hypothesis, see Research Questions in the ledger]. Registry (`americas-origin-maker.yaml`): [project hypothesis, see Research Questions in the ledger] and [project hypothesis, see Research Questions in the ledger]

The f25v crop (`results68/animals.png`) agrees with the last observation as a drawing fact: the leaf tip runs into the open mouth of the creature, and the creature is in brown ink with no paint. Whether it is original or added is not tested here (needs ink or stroke-overlap work). The issue's three-candidate botanical scoring of f25v (leaflet count and layout, stalk mottling, root, flower, red parts) is not part of this round; #122 stays open for it.

## Inventory (frozen in `data68/inventory68.json`)

By eye over every herbal-section image present: 125 page images (112 for f1-f57, 13 for f87-f100). The preregistration said 110; the count is 125 and nothing else depends on it. Screening at about 0.26 scale on two-up sheets, then full-resolution crops of each candidate. Shape descriptions only.

| Page | Drawn item (shape only) | Class | Items |
|---|---|---|---|
| f25v | small outline figure, long neck, ears or crest, scaly body, lower right of the root; mouth meets the leaf tip; brown ink, unpainted | dragon | 1 |
| f43v | coiled brown-washed serpentine body with small hairs on its edge, its head at the base of the left-hand small plant | snake | 1 |
| f49r | two pale dotted serpentine bodies with heads, one at each end of the root band, partly under the brown root wash | snake | 2 |
| f33r | two profile heads (faces, hair strokes) at the left and right ends of the horizontal root | human | 2 |
| f2v | band of about thirty tiny round faces with small bodies along the ground line | human | ~30 |

Five pages of 125 (4%). Tier B (roots drawn in an animal-like outline, no separate creature: f34v back-to-back four-legged bodies, f1v scale hatching, f14r banded coil, f52r figure with limbs, f17r red eye-shaped mark) is listed and never tested. Checked and rejected: f15r blotch, f31v dark flower blobs, root fragments on the pharmaceutical jar pages.

## Proposed IDs on those pages

Source: `data26/prior_research_by_page.json` (voynich.nu table of tentative herb identifications: ELV = Ethel Voynich's notebook list, ThP = Theodore Petersen's list quoting O'Neill and Holm; Zandbergen's page notes).

| Page | Proposals (proposer) | Period or vernacular name carrying the drawn animal? |
|---|---|---|
| f25v | Plantago (ELV, ThP); Leontopodium / edelweiss (ThP); the project owner: Arisaema dracontium, Dracunculus vulgaris | No dragon in Plantago or Leontopodium (arnoglossa = lamb's tongue; leontopodion = lion's foot, a lion, not a dragon). Dracunculus: yes, Alphita "Draguncea, asclepias, uiperina, ..., serpentilla, colubrina" (the project owner's, explicit circularity). |
| f43v | Polygonum (ELV); polygonum? bistorta? (ThP); right-hand plant "lunaria" (Zandbergen) | Bistorta: T2 only ("Bistorta sive serpentaria", snakeweed, adderwort, dragonwort); not in Alphita or Sinonoma ("Bistorta herba est"). Possibly circular. |
| f49r | Convolvulus? (ELV); Tamus communis (Holm), Scammonia (ThP) | None found. |
| f33r | Mandragora? (ELV) | T2: man-shaped root tradition (see control). Possibly circular. |
| f2v | Colocasia / Egyptian lotus (ThP); Colosia?, Villarsia, Limnanthemum (ELV) | None. |

## Lexicon (frozen in `data68/lexicon68.json`)

- T1, read in hand: Alphita (Mowat 1887, archive.org `alphitaamedicob00mowagoog`) "Draguncea, asclepias, uiperina, pentaria, serpentilla, colubrina, basilica, cocodrilla, idem" and "Asclepias, respice in draguncia", "Serpentaria, draguncea, vel dragancia, colubrina idem, stipitem habet quasi serpentem, folia ut lilium sed maculata"; Sinonoma Bartholomei (archive.org `sinonomabartholo01mirfuoft`) "Herba colubrina, serpentaria idem", the same Draguncea line; Mowat's note quoting Apuleius, de Virt. Herb. c.14 "Dracontea, aliis Asclepias". Pool matches: f6r ("Asclepiades", ThP) and f46r ("asclepias?", ELV), both of which also match the dragon and snake classes. No creature on either page. (Asclepiades vs asclepias: both count by a rule fixed beforehand; counting only f46r changes nothing.)
- T2, weak: bistort (Royal College of Physicians garden page for Pharmacopoeia Londinensis "Bistorta sive serpentaria"; RHS common-name list: snakeweed, adderwort, dragonwort; 16th-17th century and later, not medieval glossary); mandragora/mandrake as "human" (iconography and folk etymology only; no man-word among the glossary synonyms of Mandragora; the Greek "anthropomorphos" synonym was not verified in hand and is not used). Pool matches: bistort f43v; mandrake f33r, f37v (Zandbergen, root), f51r (Manley).
- Other classes (lion, dog, bird, centaur) are not drawn in tier A and are not scored, except sensitivity S2.

## Tests

A: K = pairs whose drawn class is in the class set of an ID on their own page; null = each pair moved to a uniformly drawn other page of the 105-page pool (pages with at least one proposed ID), exact Poisson-binomial and 100,000 seeded draws.

| Variant | K | Matches | Null mean (sd) | z | Exact p | Holm |
|---|---|---|---|---|---|---|
| A1 strict (T1) | 0 | none | 0.057 (0.24) | -0.2 | 1.0 | 1.0 |
| A2 liberal (T1+T2) | 2 | f43v, f33r | 0.124 (0.35) | 5.4 | 0.0059 | 0.024 |
| A3 liberal, flagged own-page IDs removed | 0 | none | 0.124 (0.35) | -0.4 | 1.0 | 1.0 |
| B control, liberal (Fisher) | 2/5 vs 2/6 | | | | 1.0 | 1.0 |
| S1 (not in Holm): A2 plus the project owner's f25v IDs | 3 | f25v, f43v, f33r | 0.124 | 8.3 | 0.00015 | |
| S2 (not in Holm): dragon and lion collapsed to "beast" | 3 | f25v (Leontopodium), f43v, f33r | 0.124 | 8.3 | 0.00015 | |

The per-pair null rates are 0.0 to 0.03: only 2 to 3 pool pages carry each class (strict: 2). With 5 pairs the test is not underpowered: two matches give p 0.0059 (liberal), five give 9e-9. The significant rows are the ones that depend on the possibly circular IDs (A2, S1) or on the lion-for-dragon collapse (S2), and they vanish when those are removed (A3). The A3 removal is the conservative direction (own-page IDs only; the pool is left intact), so the true circularity-free answer lies between A2 and A3; but the two A2 matches are exactly the two IDs that name the thing drawn on the page, and nothing in the table says why ELV and ThP chose them. The preregistered verdict rule required A3 Holm p below 0.05 with at least two matches: not met.

Control (`data68/control_psa68.json`, `results68/control_psa.jpg`): 17 Pseudo-Apuleius pages from Wikimedia Commons (Leiden Voss. Q9, Vienna Cod. 93, Kassel, 1484 print), a convenience sample.
- Plants whose names carry a creature (Dragontea at Leiden and Vienna, Leontopodium, Buglossa, Arnoglossa, Plantago, Caelidonia, Centaurea at Leiden and Vienna): none of the 9 is drawn with that creature.
- Pages with an animal or figure: Mandragora at Vienna and Kassel (human figure on a dog's lead), Kassel millefolium (snake), the 1484 Plantago (scorpion). Items: 6; name match under the same liberal rule: 2 (the mandrake figures), strict 0. Voynich 2/5 liberal, 0/5 strict. Fisher p 1.0 both ways.
- Animal pages: 4 of 17 in the control sample (biased, Commons shows figures) vs 5 of 125 Voynich herbal pages.
- Reading from the literature that came back: in Pseudo-Apuleius a drawn snake or scorpion is usually about the remedy (bites), and the dog belongs to the mandrake-gathering legend, not to a name (search result summaries of the Old English herbal and the 1481 and 1484 prints; not primary).
- Reverse (exploratory): among pages whose name carries dragon, snake or human, the share drawn with it: Voynich 2/6 (f43v, f33r of f6r, f46r, f33r, f37v, f43v, f51r), control 2/4; Fisher p 1.0.

So the documented tradition does not show the pun being drawn as an animal, and the Voynich rate is not above it.

## Circularity

Flags fixed beforehand: explicit (the project owner's f25v IDs), possible (f33r Mandragora?, f43v Bistorta?), none recorded (the rest). "With and without" is A2 vs A3 above and S1: the result flips between them, which is the finding.

## Limits

- Five pairs; the lexicon was assembled knowing which pages carry animals (disclosed in the prereg); it is small (3 entries) because only the dragon, snake and human classes are drawn.
- The ID table is Ethel Voynich and Petersen (with O'Neill and Holm), Zandbergen's notes and Manley: proposals with no consensus. Proposer reasons are mostly not recorded. voynich.nu pages were read through a summarising fetch in round 26; the old-identifications table was re-read from the saved text.
- T2 matches (bistort, mandrake) are weak: post-medieval or iconographic. No medieval man-word for mandrake was found in the two glossaries; the classical synonym was not verified.
- The OCR of Alphita and Sinonoma is a Google scan with noise; entries were read around the grep hits, not exhaustively.
- Control: 17 pages from one image host, chosen by what the host shows. Hortus sanitatis not used (Commons has page scans only, no plant labels). The Toronto thesis and the Saxl (Heidelberg) text were blocked by bot checks and not fetched; nothing was bypassed. Pseudo-Apuleius is itself a name-pun tradition only for the name labels, not for drawn animals.
- Tier B not tested; f2v's faces and f33r's heads are called "human" by shape; the f2v band could equally be a plant-organ drawing.
- A "dragon" at f25v is a reading of a small, damaged outline; the class assignment is by eye.
- Nothing here bears on whether the drawn creatures are original, on the f25v candidate scoring, or on any plant identity.

## Sources

Local: `data26/prior_research_by_page.json`; `docs/history/sources/voynich_nu/extra_herb_oldid.txt` (Zandbergen, "Pre-1960's tentative herb identifications"); `hypotheses/registry/americas-origin-maker.yaml`. Alphita: J. L. G. Mowat, *Alphita* (Oxford, 1887), archive.org `alphitaamedicob00mowagoog`. *Sinonoma Bartholomei* (Mowat, 1882), archive.org `sinonomabartholo01mirfuoft`. Wikimedia Commons (public domain files named in `data68/control_psa68.json`; categories Pseudo-Apuleian Herbarius, Medicina antiqua Cod. Vind. 93). RCP London garden page for Bistorta (Pharmacopoeia Londinensis name); RHS common names for Persicaria bistorta; English Wikipedia, Pseudo-Apuleius.

Reproduce: `python3 scripts68/680_name_match.py; python3 scripts68/681_sheet.py` (page images are not in git; the script falls back to the main checkout).
