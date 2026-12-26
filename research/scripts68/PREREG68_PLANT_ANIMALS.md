> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 68 preregistration: plant-animal pairings as name puns (issues #122, #105)

Written and merged before any matching statistic, null or control comparison is computed. No identification is made or claimed. "Holds" means only that a count differs from the stated nulls. Candidates stay "not certified".

Disclosure: before writing this the author had (a) looked at every herbal page image (inventory below, frozen in `data68/inventory68.json`), (b) read `data26/prior_research_by_page.json` and the voynich.nu table of tentative herb identifications (`docs/history/sources/voynich_nu/extra_herb_oldid.txt`), (c) grepped the OCR of Alphita and Sinonoma Bartholomei for dragon/snake words near the proposed names, which fixed the lexicon below, and (d) viewed 17 Pseudo-Apuleius pages on Wikimedia Commons (frozen in `data68/control_psa68.json`). The lexicon was therefore built knowing which pages carry animals; the circularity handling below is meant to answer that. No test statistic has been computed.

## Owner's words (verbatim)

Issue #122, the project owner: [project hypothesis, see Research Questions in the ledger] plus follow-ups proposing Arisaema dracontium (green dragon), Dracunculus vulgaris, and [project hypothesis, see Research Questions in the ledger]. Registry note `hypotheses/registry/americas-origin-maker.yaml`, the project owner: [project hypothesis, see Research Questions in the ledger] and [project hypothesis, see Research Questions in the ledger]

Issue test text: list every herbal page with an animal; compare plant + animal pairings with known herbal name-puns (dragon to dragonwort / dragon arum, dog to hound's-tongue / mandrake, snake to snakeroot, scorpion to scorpion-grass); score the three dragon candidates for f25v on leaflet count and layout, stalk mottling, root or tuber, flower presence, red parts. This round does the first two and the name-pun test. The f25v botanical scoring is NOT part of round 68 and #122 stays open for it.

## Material

- Images: `library/manuscripts/voynich/source/*.jpg`, 110 herbal-section pages present (f1r-f57v except those absent from the set, f87r-f100r present).
- Inventory (frozen): `data68/inventory68.json`. Tier A = a separately drawn creature or figure beside or under the plant: f25v dragon (1), f43v snake (1), f49r snakes (2), f33r two profile heads, f2v about thirty tiny faces. That is 5 page-level pairs. Tier B (roots drawn in animal-like outline: f34v, f1v, f14r, f52r, f17r) is listed and never tested, because "looks like an animal" is a reading of the drawing, not an object.
- Proposed plant IDs: `data26/prior_research_by_page.json`, kind `plant_id` (ELV = Ethel Voynich's notebook list, ThP = Theodore Petersen's list quoting O'Neill and Holm, other named proposers as recorded, Zandbergen's page notes). Pool = pages in the inspected set that have at least one plant_id row (about 105 pages). The project owner's own proposals for f25v (Arisaema dracontium, Dracunculus vulgaris) are logged separately and added only where stated.
- Lexicon (frozen): `data68/lexicon68.json`. A proposed ID matches an animal class if its text matches the entry regex. T1 = attested in Alphita (Mowat 1887) or Sinonoma Bartholomei (archive.org full text, read here). T2 = post-medieval vernacular or iconographic/folk name. Only the classes drawn in tier A matter: dragon, snake, human. T1: asclepias (Alphita: Asclepias = Draguncea = serpentaria = colubrina); T2: bistorta ("Bistorta sive serpentaria", snakeweed, adderwort, dragonwort), mandragora/mandrake (human).
- Control: `data68/control_psa68.json`, 17 Pseudo-Apuleius pages from Wikimedia Commons (Leiden Voss. Q9, Vienna Cod. 93, Kassel, 1484 print), a convenience sample, by-eye record of which animals are drawn and which animal/man words the plant name carries. Hortus sanitatis: Commons holds page scans (categories 1485, 1491, 1497, 1547) with no plant-level labels; a page-level animal inventory would be a second hand-made dataset. It is not used here and is reported as a gap. The Toronto Kinney thesis and Saxl (Heidelberg) were blocked by bot checks and were not fetched; nothing was bypassed.

## Circularity flags (fixed now)

An ID is flagged if its proposer cited the drawn animal/figure as the reason, or if it is the project owner's. Recorded reasons in the table are mostly absent, so three levels:
- explicit: the project owner's f25v proposals (his question started from the dragon).
- possible: f33r "Mandragora?" (ELV, bare ID on a page whose only drawn item is a pair of heads at a root) and f43v "Bistorta?" (ThP, a snake-named plant on the snake page; the reason is not recorded).
- none recorded: everything else.

## Tests (Holm over A1, A2, A3, B)

- **A (name matches among tier-A pairs vs the same animals on other pages).** K = number of the 5 pairs whose drawn class is in the class set of any matching ID on its own page. Null: each pair is moved to a page drawn uniformly from the pool minus its own page (exact Poisson-binomial and 100,000 seeded Monte Carlo; report mean, sd, z, ratio, one-sided p for K >= observed).
  - A1 strict lexicon (T1 only). A2 liberal (T1+T2). A3 liberal, own-page IDs flagged explicit or possible removed (pool unchanged; this biases against a match and is the conservative direction).
  - The project owner's f25v IDs are added to A2 as sensitivity S1 (not in the Holm family). S2: collapse dragon/lion into "beast" (f25v Leontopodium, lion's foot) as a sensitivity, not in the family.
- **B (control herbal).** Per animal item, match = the item's class is in the plant name's class set (control: `name_classes`; Voynich: lexicon). Compare Voynich tier-A items (5 pages) with control items (6 items on 4 pages) with Fisher exact, two-sided, liberal lexicon. B-reverse (exploratory): among pages whose name carries dragon/snake/human, the share drawn with the animal, Voynich vs control (Fisher).
- Power note, computed in the script: the smallest attainable p with 5 pairs and the per-class base rate.

## Verdict rule

"Supported" only if A3 Holm-adjusted p < 0.05 with at least 2 matches and B does not show the control name-match rate far above Voynich's. Otherwise "not supported" if A2/A3 are null or driven by flagged IDs, "underpowered" if the smallest attainable p exceeds 0.05. Dragonwort-type puns are named in the report as lexicon facts, not as identifications.
