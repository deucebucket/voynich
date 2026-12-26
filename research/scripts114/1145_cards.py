#!/usr/bin/env python3
"""Round 114: the 'what this researcher thought' card for every alphabet (shown in the workshop's Alphabet picker),
with the carving census from 1141 (results114/alphabets.json). Out: results114/alphabet_cards.json"""
import json

import lib114 as K

VN = "voynich.nu transliteration page (archived: ledger/sources/voynich_nu_transliterations/index.html)"


def top(al, alpha, eva, k=8):
    d = al[alpha]["eva_to_codes"].get(eva, {})
    cs = [(c, n) for c, n in d.get("codes", {}).items() if n >= 5][:k]
    return ", ".join(f"{c} {n}" for c, n in cs)


def main():
    A = json.loads((K.OUT / "alphabets.json").read_text())
    al = A["alphabets"]
    chk = A["table1_checks"]
    cards = {
        "eva": {
            "name": "EVA (Landini-Zandbergen), as written in ZL3b",
            "who": "Gabriel Landini and René Zandbergen, with Jacques Guy (1990s); ZL transliteration version 3b, 2025.",
            "thought": "EVA does not decide what a sign is: it writes the strokes it sees and leaves units to the analyst. "
                       "The bench is c + h, the i-strokes are separate (in, iin, iiin are written as strings), gallows are "
                       "single letters, rare shapes are @NNN; codes.",
            "carving": "Strokes, not units. ch and sh are two letters each; benched gallows (cth, ckh, cph, cfh) are three. "
                       "This font draws the bench as one shape because that is how the ink looks.",
            "cite": [VN + ", Table 3 (Basic EVA)", "ZL3b-n.txt (IVTFF, 13/05/2025)"],
        },
        "takahashi": {
            "name": "Takahashi (IT), EVA",
            "who": "Takeshi Takahashi, the first essentially complete transliteration (1990s), from the Yale copyflo; the 1999 copy in the Landini-Stolfi interlinear file.",
            "thought": "Same EVA letters; Takahashi used capitalised EVA for benched or pedestalled signs (Sh), converted to lower case in this copy. "
                       "Differences from ZL are readings, not inventory.",
            "carving": "EVA strokes. Inventory in this file: 21 letters (no @ codes).",
            "cite": [VN + ", section 'Takeshi Takahashi'", "IT2a-n.txt (IVTFF 2a, 02/02/2023, modified 25/06/2025)"],
        },
        "rf1b": {
            "name": "Reference transliteration RF1b (extended EVA)",
            "who": "René Zandbergen, reference file RF1b (with the STA definitions).",
            "thought": "Extended EVA with rare-sign codes kept in place; a reference reading of every locus.",
            "carving": "EVA strokes plus @NNN; rare signs (65 distinct codes in paragraph text).",
            "cite": ["RF1b-e.txt (IVTFF)", VN],
        },
        "currier": {
            "name": "Currier (with D'Imperio), 1976",
            "who": "Prescott Currier, cryptanalyst; transliteration merged with Mary D'Imperio's (1976 seminar).",
            "thought": "Currier saw two 'languages' (A and B) and several hands. His alphabet treats what he took to be single "
                       "signs as one character: the benches (S = ch, Z = sh), the benched gallows (Q, X, W, Y), and every "
                       "i-run with its final (N = in, M = iin, 3 = iiin, T = ir, U = iir, G = il, ...). He did not merge e-runs (ee = CC).",
            "carving": f"Merges i-strokes and benches into units. Table 1 conversion of ZL reproduces Currier's own file at "
                       f"{chk['currier']['code_error_rate']:.1%} code errors ({chk['currier']['exact_word_match']:.1%} of aligned words identical). "
                       f"EVA iin -> {top(al, 'currier', 'iin')}; sh -> {top(al, 'currier', 'sh')}. A bar under a glyph = one Currier sign covering several of our glyphs.",
            "cite": [VN + ", Table 1 (Currier column)", "CD2a-n.txt (IVTFF 2a, 02/02/2023)", "ledger/claims/currier-languages-hands.md"],
        },
        "fsg": {
            "name": "First Study Group (Friedman), 1940s",
            "who": "William Friedman's First Study Group; printout found by Jim Reeds, entered with Jacques Guy (Reeds 1995).",
            "thought": "Friedman's group concentrated on paragraph text and thought the script might be a synthetic (philosophical) language. "
                       "Their alphabet uses one sign for ch (T) and sh (S), and a separate sign Z for the pedestal under a gallows, so "
                       "cth is written HZ: gallows plus pedestal, two signs.",
            "carving": f"Benched gallows split into gallows + pedestal; in = N, iin = M as units. Table 1 conversion of ZL "
                       f"reproduces the FSG file at {chk['fsg']['code_error_rate']:.1%} code errors. EVA iin -> {top(al, 'fsg', 'iin')}; "
                       f"EVA in -> {top(al, 'fsg', 'in')}.",
            "cite": [VN + ", Table 1 (FSG column)", "FG2a-n.txt (Reeds, 18 June 1994; IVTFF 2a)", "ledger/claims/friedman-synthetic-language.md"],
        },
        "bennett": {
            "name": "Bennett, 1976",
            "who": "William R. Bennett (Yale), Scientific and Engineering Problem-Solving with the Computer (1976), with Jonina Duker.",
            "thought": "Bennett first reported the text's low second-order (conditional) entropy (ledger: bowern-lindemann-character-entropy). His alphabet "
                       "writes the bench as two strokes (ch = CT, sh = ET, cth = CHT) and gives the left stroke of every bench the same "
                       "letter as EVA e (C).",
            "carving": "His own transcription is not available; this layer is ZL converted by voynich.nu Table 1's Bennett column "
                       f"({al['bennett']['words_with_unmapped_letter']} of {al['bennett']['words']} words have a letter his column lacks, shown as a box).",
            "cite": [VN + ", Table 1 (Bennett column)"],
        },
        "v101": {
            "name": "Voynich 101 (Glen Claston)",
            "who": "Glen Claston (GC), complete transliteration in his v101 alphabet (late 1990s / 2000s).",
            "thought": "Claston kept stroke combinations he took to be single signs as one character and distinguished variants that "
                       "every earlier alphabet merged. Where EVA writes sh he writes "
                       f"{sum(1 for c, n in al['v101']['eva_to_codes']['sh']['codes'].items() if n >= 20)} different codes "
                       f"({top(al, 'v101', 'sh')}); ch is 1; ee is one code (C), eee another (d); in = n, iin = m, iiin = M, ir = z.",
            "carving": f"Finest split of shapes, coarsest of strokes: {len([c for c, v in al['v101']['inventory'].items() if v['n'] >= 5])} codes "
                       "with 5 or more aligned uses. Dots under a glyph mark a code he distinguishes from a more frequent code with the same EVA reading "
                       "(drawn marks, not traced shapes). EVA d -> " + top(al, 'v101', 'd') + "; EVA y -> " + top(al, 'v101', 'y') + ".",
            "cite": [VN + ", Tables 6-7 (v101 basic and extended sets; v101a.jpg, v101b.jpg)", "GC2a-n.txt (IVTFF 2a, modified 25/06/2025)"],
        },
        "stolfi": {
            "name": "Stolfi's word-grammar elements (our reading)",
            "who": "Jorge Stolfi, 'A Grammar for Voynichese Words' (2000) and the crust-mantle-core model.",
            "thought": "Stolfi did not make a transliteration alphabet: his grammar takes EVA letters and builds words in layers (crust "
                       "q o a y d l r s, mantle benches and e-runs, core gallows). He read the structure as evidence of real content, "
                       "compatible with a codebook, an invented language or a largely monosyllabic language.",
            "carving": "Our approximation of his units, shown with a dot between elements: benches, benched gallows, e-runs (ee, eee) "
                       "and i-runs with their final (in, iin, ir, il, im) are one element each. Not Stolfi's own file.",
            "cite": ["ledger/sources/stolfi_pages/word-grammar.html", "ledger/claims/stolfi-word-grammar.md"],
        },
    }
    for k, c in cards.items():
        c["layer"] = f"alpha_{k}"
        c["font_file"] = f"results114/fonts/VoynichWorkshopAlphabet-{k}.ttf"
        c["note"] = (f"{c['who']} What they thought: {c['thought']} Carving: {c['carving']} "
                     f"Sources: {'; '.join(c['cite'])}. Drawn with our font v3 outlines (Beinecke MS 408), never the researcher's font.")
    K.dump(K.OUT / "alphabet_cards.json", cards)
    for k, c in cards.items():
        print(k, len(c["note"]))


if __name__ == "__main__":
    main()
