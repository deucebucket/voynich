# Rerun 75r: is there a context-preserving rewrite mapping Currier A to B? Rule 10 (C8)

- Preregistration: `PREREG75R_AB_MAPPING_RERUN.md` (PR #696, merged before any Voynich number).
- Scripts: `rounds_rerun/R75r/`. Results: `results75r/` (validated).
- Built on `lib_r10`: 1,000 label permutations (original: 100); ≥30 seeds per planted control; the original 8-edge-rule family plus richer families (16 edge rules, internal substitutions); ZL (all families) and IT, RF, v101 (8-edge-rule family).
- No meanings.

## Verdict: BLIND

Two power gates fail: the herbal power control detects the planted rewrite in 21/30 seeds and the internal-substitution plant in 19/30 (both needed ≥ 90%).

## Controls

- Passing: Voynich cipher plant 27/30; Latin and Italian plants 30/30; the two negative controls 0-3% false positives.
- Diffuse plants: rewrites applied to only a share of word types are not detectable below 50% (detection 0.40 at 50%).

## Voynich

- Original family (8 edge rules) on ZL reproduces round 75: coverage gain G +0.095 (z 6.3); rank gain z 0.9; the neighbour-preservation and line-position tests fail, pooled and in herbal.
- Richer families: the 16-edge-rule family on ZL passes the line-position test in pooled text (shuffle z 4.16, Holm 0.012), and so does the original family on RF (shuffle z 3.51, Holm 0.008); on IT and v101 both context tests fail. Neighbour preservation never passes its shuffle condition.
- Hand 3 stars cell: 3-5 mapped pairs, descriptive only.

## Grade and constraint impact

Partial Support, null strength WEAK. Supported claim: no rewrite of 8 or fewer edge rules that preserves neighbours was found in pooled text. Because the power gates fail, this does not exclude a context-preserving rewrite in general; C8's "no context-preserving rule bridges A and B" stays at risk.
