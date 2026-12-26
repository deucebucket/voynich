#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 114: register every challenged theory in hypotheses/registry (new files) and append the round-114 result to
existing entries it bears on. Numbers are read from results114/challenges_*.json. Idempotent: an existing entry
gets the round-114 sentence once."""
import json

import lib114 as K

REG = K.BASE / "hypotheses" / "registry"
R = "scripts114/REPORT114_RESEARCHER_ALPHABETS.md"
J = lambda n: json.loads((K.OUT / f"challenges_{n}.json").read_text())
q = json.dumps


def gate(status, ev):
    return f'    status: {q(status)}\n    evidence: {q(ev)}\n'


def write(id_, title, family, predictions, pos, nulls, gates, verdict, issues=()):
    s = [f"id: {q(id_)}", f"title: {q(title)}", f"family: {q(family)}", "owner_words: null", "owner_sources: null",
         f"issues: {list(issues)}", "predictions:"] + [f"  - {q(p)}" for p in predictions] + \
        ["simulator: null", "positive_controls:"] + [f"  - {q(p)}" for p in pos] + ["nulls:"] + [f"  - {q(n)}" for n in nulls] + ["gates:"]
    body = "\n".join(s) + "\n"
    for g in ("G1", "G2", "G3", "G4", "G5"):
        st, ev = gates.get(g, ("untested", "Not run."))
        body += f"  {g}:\n    status: {q(st)}\n    evidence: {q(ev)}\n"
    body += f"verdict: {q(verdict)}\n"
    (REG / f"{id_}.yaml").write_text(body)


def append(id_, sentence):
    p = REG / f"{id_}.yaml"
    s = p.read_text()
    if "Round 114" in s:
        return
    lines = s.splitlines()
    for i, l in enumerate(lines):
        if l.startswith("verdict: "):
            v = json.loads(l[len("verdict: "):])
            lines[i] = "verdict: " + q(v.rstrip() + " " + sentence)
    p.write_text("\n".join(lines) + "\n")


def main():
    b1, b2, b3, b4, b5, h1, h3 = (J(n) for n in ("b1", "b2", "b3", "b4", "b5", "h1", "h3"))
    vw, vb = b1["voynich_word"], b1["voynich_bigram"]
    write("currier-two-languages-ab", "Currier's two 'languages' A and B are two populations of text (widely accepted)", "other",
          ["An A/B direction learned from hand 1 (A) vs hand 2 (B) classifies the B pages of other scribes as B",
           "A and B separate within one section (herbal)"],
          ["Bede vs Dante pages transfer to Caesar / Italian prose at 1.00 (round 114)"], ["Label permutation, 50 seeds"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md B1; ledger/claims/currier-languages-hands.md"),
           "G2": ("detectable", f"Round 114 B1 positive control: transfer 1.00 (Caesar as Latin, Italian prose as Italian); negative control (random labels) z {b1['controls_word']['negative_random_labels_caesar']['z']:.2f}."),
           "G4": ("consistent", f"{R} B1: within herbal pages A vs B LOPO balanced accuracy {vw['B1b_within_herbal']['real']:.2f} (z {vw['B1b_within_herbal']['z']:.1f}, words; bigrams z {vb['B1b_within_herbal']['z']:.1f}); trained on hand 1 vs hand 2, hands 3 and 5 B pages are called B {vw['B1a_transfer_h3h5_B']['real']:.2f} (words) / {vb['B1a_transfer_h3h5_B']['real']:.2f} (bigrams). The preregistered z >= 3 for transfer is not met (z {vw['B1a_transfer_h3h5_B']['z']:.2f}) because the permutation null is bimodal: the positive control also reaches only z 1.0, so B1a is inconclusive (instrument)."),
           "G5": ("partial", "Holds on word types and on glyph bigrams. Not separable from scribe: A is written by hand 1 only (plus 2 hand-3 pages, which the A/B direction calls B on words and split on bigrams), so 'A vs B' cannot be told from 'hand 1 vs the rest'.")},
          "Consistent as two populations: B is one population across scribes 2, 3 and 5 and A/B survives within the herbal section. What it cannot show: whether A is a language or simply hand 1's text, since no other scribe writes A in quantity. Nothing here says A or B is a language.")
    write("five-scribes-fagin-davis", "Five scribes wrote the manuscript (Fagin Davis 2020; widely accepted)", "scribe-transmission",
          ["Glyph shapes from different scribes' pages are told apart on held-out pages beyond a label-permuted null",
           "Text statistics also separate the scribes within one language and one section"],
          ["Planted shear on hand-1 pages detected (median 0.93)"], ["Hand labels permuted among pages, 30 seeds (round 95)"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md B2; ledger/claims/davis-five-scribes.md"),
           "G2": ("detectable", f"results95/font_v3/hand_test.json: planted-shear control median {b2['planted_median']:.2f}, same-hand split median {b2['same_hand_median']:.2f}."),
           "G4": ("partial", f"{R} B2 (re-scored, result known before the prereg): {len(b2['passing_glyphs'])} of 19 glyph types beat the null at Bonferroni z >= {b2['bonferroni_z']:.2f} ({', '.join(b2['passing_glyphs'])}); mean balanced accuracy {b2['all']['mean_balanced_acc']:.2f} vs null {b2['all']['mean_null']:.2f} (margin {b2['margin_all']:.2f} < 0.10). Text side (B1c): hands 2, 3, 5 within Currier B separate on word types, balanced accuracy {vw['B1c_hands_within_B']['real']:.2f} (z {vw['B1c_hands_within_B']['z']:.1f}), within herbal B {vw['B1c_hands_within_B_herbal']['real']:.2f} (z {vw['B1c_hands_within_B_herbal']['z']:.1f}, 6-20 pages per hand)."),
           "G5": ("untested", "Hand 4 has no aligned paragraph page; the ink classifier covers 19 glyph types.")},
          "Partial: the ink supports scribe differences for a few glyph types (p, sh) but most glyph shapes do not separate the five hands beyond chance; the text separates hands within B even inside one section. The exact count of five is not tested by either.")
    vv = b3["voynich"]
    write("eva-carving-glyph-units", "EVA's carving (one EVA letter or bench = one unit) is a sound inventory: findings do not depend on it (widely used)", "other",
          ["Voynich h2 stays below every language control whatever alphabet carves the ink"],
          ["Bede re-carved into minims moves h2 by 0.82 bits (method sees carving)"], ["Bede one-to-one relabelling (h2 unchanged)"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md B3"),
           "G2": ("detectable", f"Bede letters h2 {b3['controls']['bede_letters']['h2']:.2f}, written in minims {b3['controls']['bede_minims']['h2']:.2f}, with ligature units {b3['controls']['bede_ligatures']['h2']:.2f}; relabelled identical."),
           "G4": ("consistent", f"{R} B3: Voynich h2 {b3['voynich_h2_range'][0]:.2f}-{b3['voynich_h2_range'][1]:.2f} over nine carvings (EVA strokes 2.33, corpus-10b glyphs 2.61, Currier 2.66, FSG 2.59, Stolfi elements 2.73, v101 2.91), each below Bede's letters (3.47) and Dante's (3.38)."),
           "G5": ("fragile", f"The preregistered strict rule fails: Bede written in minims has h2 {b3['controls']['bede_minims']['h2']:.2f}, which v101 (2.91), Stolfi elements (2.73) and Currier (2.660) do not beat. Like-for-like it holds (EVA strokes 2.33 < Bede minims 2.66; merged alphabets 2.59-2.91 < Bede letters 3.47).")},
          "The low-h2 finding keeps its direction in every carving compared like with like, but its size depends on the carving: Latin written stroke by stroke, the way a scribe writes minims, reaches Voynich's EVA-glyph h2. Quote h2 with its carving.")
    write("word-spaces-real", "The written word spaces are real divisions (widely assumed)", "layout-markup",
          ["Independent transcribers put the spaces in the same places far beyond chance"],
          ["Bede with 2% boundary noise as a second transcriber: agreement 0.98"], ["ZL's spaces moved to random positions in the same line, 50 seeds"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md B4"),
           "G2": ("detectable", f"Positive control agreement {b4['positive_bede_2pct']['real']:.3f}; random respacing at the null (z {b4['negative_bede_random_respace']['z']:.1f})."),
           "G4": ("consistent", f"{R} B4: on lines with identical letters, Takahashi has a break at {b4['zl_vs_takahashi']['.']['real']:.3f} of ZL's {b4['zl_vs_takahashi']['.']['n_boundaries']} dot spaces (null {b4['zl_vs_takahashi']['.']['null_mean']:.2f}, z {b4['zl_vs_takahashi']['.']['z']:.0f}); ZL's uncertain commas {b4['zl_vs_takahashi'][',']['real']:.2f}. Rounds 74 and 81: boundary F1 0.853-0.864 in five transliterations; spaces are in the ink."),
           "G5": ("partial", "Two pairings (ZL-IT, ZL-RF1b); RF1b is not independent of ZL (agreement 1.000). Selection: only lines whose letters agree exactly.")},
          "Consistent: transcribers agree on the dot spaces almost perfectly and the spaces are in the ink (round 81). The uncertain spaces (commas) are shared about 60% of the time. This says the gaps are on the page, not what a space means.")
    write("sections-text-distinct", "The illustration sections (herbal, biological, stars, pharmaceutical) carry different text (widely accepted)", "content-structure",
          ["Pages are assigned to their section from word frequencies within one Currier language, beyond permuted labels"],
          ["Bede / Caesar / Dante pages separated at 0.93"], ["Section labels permuted within the language, 50 seeds"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md B5"),
           "G2": ("detectable", f"Positive {b5['positive_three_texts']['real']:.2f}; negative (Bede pages labelled by the Voynich section of their skeleton page) z {b5['negative_bede_skeleton_sections']['z']:.2f}."),
           "G4": ("consistent", f"{R} B5: within Currier B balanced accuracy {b5['voynich_B']['real']:.2f} (z {b5['voynich_B']['z']:.1f}; herbal 32, biological 19, stars 23 pages), within A (herbal vs pharmaceutical) {b5['voynich_A']['real']:.2f} (z {b5['voynich_A']['z']:.1f}). Exploratory: within hand 2 alone, herbal vs biological {b5['exploratory_within_hand2']['real']:.2f} (z {b5['exploratory_within_hand2']['z']:.1f})."),
           "G5": ("partial", "Within B, section and scribe are partly confounded (stars = hand 3, biological = hand 2); the within-hand-2 split is exploratory.")},
          "Consistent: the text differs by section within each language and, exploratorily, within one scribe. Vocabulary clustering is not diagnostic of meaning (page-level-vocabulary-clustering).")
    write("radiocarbon-vellum-1404-1438", "The vellum dates to 1404-1438 (radiocarbon, Arizona 2009; widely accepted)", "historical-context",
          ["Material evidence about the vellum only"], [], [],
          {"G1": ("stated", "ledger/claims/radiocarbon-dating.md (four samples, 489-550 BP, consistent with one age)"),
           "G2": ("untested", "Not a text statistic: no test in this project can check it."),
           "G4": ("untested", "Untestable statistically; supported for the vellum (ledger), never published in a peer-reviewed paper.")},
          "Untestable with text statistics. It dates the vellum, not the writing; it is the material constraint used by historical-context contenders (e.g. modern-forgery-voynich-1912).")
    h1a, h1c, h1d = h1["H1a_coverage"], h1["H1c_chance"], h1["H1d_held_out_exploratory"]
    sp = h1["H1b_specificity"]["words"]
    write("bax-2014-partial-sound-values", "Bax 2014: about 14 signs have sound values found from plant and star names (his proposal)", "language",
          ["Under his values, the first words of herbal pages yield his target names more often than random value assignments do"],
          ["A planted mapping scores 7 of 7 and ranks above the 99th percentile of 1,000 random mappings"], ["1,000 random reassignments of his consonant values"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md H1; Bax 2014 Appendix 1 (ledger/sources/bax_2014/paper.txt)"),
           "G2": ("detectable", f"Planted mapping score {h1['H1c_positive_control']['planted_mapping_score']} vs null p99 {h1['H1c_positive_control']['null_p99']:.1f}."),
           "G4": ("partial", f"{R} H1: preregistered chance test passes ({h1c['bax_score']} of 8 targets vs random mean {h1c['null_mean']:.2f}, p95 {h1c['null_p95']:.0f}) but only on the words his values were fitted to; with his own pages removed (exploratory) {h1d['bax_score']} vs random mean {h1d['null_mean']:.2f}, {h1d['share_random_ge_bax']:.0%} of random mappings do as well. Only {h1a['token_share_fully_readable']:.0%} of tokens are fully readable with his signs. 'shaiin' (his Chiron) is on {sp['shaiin']['pages']} pages, 'shor' (his CHAR) on {sp['shor']['pages']}."),
           "G5": ("untested", "His target language (Near Eastern / Caucasian, unspecified) is untestable here.")},
          "His readings are fitted to the words they explain: the values find his names on his pages by construction, not elsewhere beyond chance, and leave 70% of tokens unreadable. Shown as his proposal; no reading is endorsed.")
    write("cheshire-2019-proto-romance", "Cheshire 2019: the text is 'calligraphic proto-Romance' in a proto-Italic alphabet (his proposal)", "language",
          ["His sign table applied to running text yields Romance words"], [], [],
          {"G1": ("stated", "ledger/claims/cheshire-proto-romance.md; Cheshire, Romance Studies 37(1), 2019, doi:10.1080/02639904.2019.1599566"),
           "G2": ("untested", "Sign table not machine-readable: the publisher returned HTTP 403 and the 2018 preprint (lingbuzz/003808) gives the alphabet as an image; not bypassed, not transcribed by eye."),
           "G4": ("untested", "The specific mapping is not tested. The class (one fixed one-to-one sign-to-letter mapping into Latin or Italian) is bounded by constraint K23 (rounds 1 and 10).")},
          "Not tested as his mapping; the class of fixed one-to-one substitutions into Latin/Italian is already not supported (K23). Shown as his proposal.")
    v = h3
    write("hauer-kondrak-2016-hebrew-anagram", "Hauer & Kondrak 2016: Hebrew written with letters anagrammed inside words (their proposal)", "cipher",
          ["The minimum alphagram distance is exceptionally low (expected / minimum above 4) because letters were reordered"],
          ["Bede with every word sorted: minimum 0.00"], ["Glyphs shuffled inside words (ratio 1.03); Bede 1.35, Dante 1.49"],
          {"G1": ("stated", "scripts114/PREREG114_RESEARCHER_ALPHABETS.md H3; ledger/sources/hauer_kondrak_2016/paper.txt section 5.3"),
           "G2": ("detectable", f"Alphagrammed Bede minimum {v['bede_alphagrams']['min_mean']:.2f}; shuffled-in-word Voynich ratio {v['voy_currier_shuffled_in_word']['ratio_mean']:.2f}."),
           "G3": ("not-separable", f"{R} H3: two generators that never anagram give the same ratio as Voynich: Timm & Schinner {v['timm_schinner_generator']['ratio_mean']:.2f}, Naibbe ciphertext {v['naibbe_ciphertext']['ratio_mean']:.2f}, vs Voynich {v['voy_file_currier']['ratio_mean']:.2f} (Currier alphabet, their alphabet) and {min(x['ratio_mean'] for k, x in v.items() if k.startswith('voy_') and 'shuffled' not in k):.2f}-{max(x['ratio_mean'] for k, x in v.items() if k.startswith('voy_') and 'shuffled' not in k):.2f} over six carvings."),
           "G4": ("untested", f"Their ratio above 4 is not replicated: {v['voy_file_currier']['ratio_mean']:.2f} +- {v['voy_file_currier']['ratio_sd']:.2f} over 30 samples of 10,000 tokens (minimum {v['voy_file_currier']['min_mean']:.3f} vs their 0.996). Their Hebrew identification and reading are untestable here.")},
          "The measurement replicates in kind (very rigid within-word order, ratio about 3.4 against 1.35-1.49 for languages) but not their threshold, and non-anagram slot generators produce it too, so it is not evidence of anagramming. Shown as their proposal.")
    write("gibbs-2017-abbreviated-latin", "Gibbs 2017: idiosyncratically abbreviated Latin medical text (his proposal, TLS)", "shorthand-abbreviation",
          ["Each Voynich word abbreviates a Latin word"], [], [],
          {"G1": ("stated", "Times Literary Supplement, 5 September 2017 (not retrieved; page refused automated fetch). Secondary: Wikipedia, 'claimed to have decoded the manuscript as idiosyncratically abbreviated Latin'."),
           "G4": ("untested", "No mapping published to test. Class evidence: latin-scribal-abbreviation (round 74: 0 of 12 abbreviation simulators reach Voynich's boundary F1, best 0.78; fails C1, C2, C4, C5, C7 as summarised on the scoreboard).")},
          "Not testable as published (no sign table). The abbreviation-of-running-Latin class fails several certified constraints (see latin-scribal-abbreviation). Shown as his proposal.")
    write("friedman-synthetic-language", "Friedman: a synthetic (a priori philosophical) language (his hypothesis, reported by others)", "concept-notation",
          ["No measurable signature stated by its author"], [], [],
          {"G1": ("unstated", "ledger/claims/friedman-synthetic-language.md: untestable as stated; one testable prediction partly answered by rounds 7-8."),
           "G4": ("untested", "No test in round 114. Related: conceptual-feature-language.")},
          "Untestable as stated. Round 114 adds the FSG alphabet (his group's carving) to the Alphabet picker.")
    write("reddy-knight-2011-abjad", "Reddy & Knight 2011: the script may be an abjad (vowels not written) (their suggestion)", "language",
          ["Measurements: word length, letter predictability; abjad suggested by letter statistics"], [], [],
          {"G1": ("stated", "ledger/claims/reddy-knight-2011.md (measurements supported; abjad contested)"),
           "G4": ("untested", "No new test in round 114. H3 shows rigid within-word order also arises from non-language generators.")},
          "Measurements supported (ledger); the abjad reading is untested here.")
    write("stolfi-word-grammar", "Stolfi: words are built in layers (crust, mantle, core) by a grammar (his model)", "content-structure",
          ["Every word parses into the layered grammar with a fixed ordering of element classes"], [], [],
          {"G1": ("stated", "ledger/claims/stolfi-word-grammar.md (ordering constraint supported)"),
           "G4": ("untested", f"No direct test here. Round 114 B3: carved into our reading of his elements, Voynich h2 is {b3['voynich']['voy_stolfi_elements']['h2']:.2f} at {b3['voynich']['voy_stolfi_elements']['units_per_word']:.2f} elements per word; alphagram ratio {h3['voy_stolfi_elements']['ratio_mean']:.2f}.")},
          "Ordering constraint supported in the ledger; round 114 gives his elements as an Alphabet view (our approximation) and their statistics.")
    # appends to existing entries
    append("timm-schinner-generator", f"Round 114 ({R}, H3): its published sample has a Hauer-Kondrak alphagram ratio of {h3['timm_schinner_generator']['ratio_mean']:.2f}, in Voynich's range ({h3['voy_file_currier']['ratio_mean']:.2f} Currier alphabet), so rigid within-word order does not need anagramming.")
    append("verbose-cipher-naibbe", f"Round 114 ({R}, H3): the Naibbe ciphertext has a Hauer-Kondrak alphagram ratio of {h3['naibbe_ciphertext']['ratio_mean']:.2f}, in Voynich's range, without any anagramming.")
    append("scramble-sorted-alphagram", f"Round 114 ({R}, H3): Hauer & Kondrak's 'ratio above 4' is not replicated ({h3['voy_file_currier']['ratio_mean']:.2f} in their Currier alphabet, {min(x['ratio_mean'] for k, x in h3.items() if k.startswith('voy_') and 'shuffled' not in k):.2f}-{max(x['ratio_mean'] for k, x in h3.items() if k.startswith('voy_') and 'shuffled' not in k):.2f} over six carvings) and non-anagram generators match it (see hauer-kondrak-2016-hebrew-anagram).")
    append("carving-transcription-robustness", f"Round 114 ({R}, B3): h2 over nine carvings including Currier, FSG, v101, Takahashi, RF1b and Stolfi's elements is {b3['voynich_h2_range'][0]:.2f}-{b3['voynich_h2_range'][1]:.2f}; Latin written in minims reaches 2.66, so the low-h2 statement holds like-for-like but not against every carving of Latin (see eva-carving-glyph-units).")
    print("registry written")


if __name__ == "__main__":
    main()
