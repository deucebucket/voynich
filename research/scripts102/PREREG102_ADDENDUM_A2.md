> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 102 addendum A2 (exploratory, dated 2026-11-22): grouping glyphs by behaviour in the text

Written after gate A (shape grouping) failed and **before any A2 number is computed**. It is exploratory: it is an addendum to the merged preregistration (PR #393), not part of it, and is reported as such.

The project owner, after hearing gate A failed: [project hypothesis, see Research Questions in the ledger] His point: group glyphs by how they behave in the text, not by ink shape.

## Units and profiles

- Text: corpus 10b running text, carving C1 (B1: dch tch sch pch fch de-carved), units with fewer than 20 occurrences mapped to RARE and left out of the grouping. Also C6 (e-runs ee, eee as units) for the e / ee / c question.
- Behaviour profile of a unit u (each block a probability distribution, then the blocks concatenated with equal weight): left neighbour (incl. word start #), right neighbour (incl. word end #), position in word (initial / medial / final / sole), word length (1-3, 4-5, 6+ units), word line-initial / line-final / paragraph-first-line / paragraph-initial-word rates (4 Bernoulli rates), hand (1-5), section.
- Distance: Jensen-Shannon divergence per block, averaged over blocks (rates: JS of the Bernoulli pair).

## Methods (type level, >= 2)

1. Average-linkage agglomerative clustering on the JS distance matrix.
2. Spectral-style: k-means on the classical-MDS embedding of the JS matrix (10 dimensions).
Number of groups k from 4 to 12, chosen by mean silhouette on the JS matrix (same k for both methods).
3. Reported, not gated: Sukhotin's vowel/consonant algorithm (adjacency within words) and HMMs with 2-6 states (Baum-Welch, 50 iterations, 5 restarts, seed 102; a unit's class = argmax over states of its emission probability weighted by the state occupancy).

## Gate A2 (before any Voynich grouping is read)

On Voynich 10b (C1) and on Latin (Bede):

- Planted splits (free allographs): the occurrences of a letter are relabelled at random into X and X' (Voynich a, o, e, y, d; Latin a, o, e, i, u). Success for a letter: X' is X's nearest neighbour by JS distance and X, X' are in the same group under both methods. Pass: >= 4 of 5 in each text.
- Planted merges: two distinct letters are relabelled as one (Voynich o+y, r+s, a+e, d+l, k+t, the gate-A pairs; Latin o+e, r+s, a+i, d+l, c+t). Token-level behaviour split of the merged unit's occurrences into 2 groups by (1) a two-class mixture of multinomials over (left neighbour, right neighbour, position) by EM and (2) k-means (k = 2) on the one-hot (left, right, position) vectors; success if ARI against the true letters >= 0.5 for both methods (the gate-A threshold). Pass: >= 4 of 5 in each text.
- If the gate fails, A2 groupings are reported as not interpretable and no behaviour-merge goes to part B.

## Readouts

- Groups of both methods with their members; agreement (ARI) between the methods and with the failed shape clusters (by majority EVA letter of each k-means shape cluster, as a reference only).
- Named comparisons (JS distances and nearest neighbours): p vs t vs k, f vs k vs t (the project owner's pairing), o / a / y, r / s (the tall 2-shape G4 @243/@206 has fewer than 20 occurrences in 10b and is not analysable here), e / ee / c (on C6).
- **Behaviour-merge set M16 for part B** (only if gate A2 passes): every pair of units that are mutual nearest neighbours, in the same group under both methods, and closer than the largest JS distance of a planted free-allograph pair (X, X') on Voynich, taken greedily by distance, disjoint, at most 4 pairs. Scored in part B with I1, a frequency-matched random-merge null (30 seeds) and Holm over the part-B family extended by M16 (the published family without M16 is reported too).
- Dashboard: behaviour groups as set `r102-behaviour` in the Groups tab, beside the shape groups (members = the units, with example word crops where a font-v3 crop exists).
